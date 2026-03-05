from datetime import datetime, timedelta
import hashlib
import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.rbac import require_roles
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.db.session import get_db
from app.models.models import AlertDelivery, AlertRule, APIKey, Article, AuditLog, Event, Org, RiskScore, Source, User, Watchlist
from app.schemas.common import LoginIn, RegisterIn, SourceIn, SourceOut, TokenPair, UserOut
from app.services.alerts import evaluate_alerts
from app.services.classification import classify_text
from app.services.ingestion import ingest_source
from app.services.scoring import compute_scores

router = APIRouter(prefix='/api/v1', tags=['v1'])


def log_admin_action(db: Session, org_id: int, actor_user_id: int, action: str, target_type: str, target_id: str):
    db.add(AuditLog(org_id=org_id, actor_user_id=actor_user_id, action=action, target_type=target_type, target_id=target_id, metadata_json={}))


@router.post('/auth/register', response_model=TokenPair)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    org = Org(name=payload.org_name)
    db.add(org)
    db.flush()
    user = User(org_id=org.id, email=payload.email, password_hash=hash_password(payload.password), role='OrgAdmin')
    db.add(user)
    db.commit()
    return TokenPair(access_token=create_token(str(user.id), org.id, user.role), refresh_token=create_token(str(user.id), org.id, user.role, 'refresh'))


@router.post('/auth/login', response_model=TokenPair)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    return TokenPair(access_token=create_token(str(user.id), user.org_id, user.role), refresh_token=create_token(str(user.id), user.org_id, user.role, 'refresh'))


@router.post('/auth/refresh', response_model=TokenPair)
def refresh(token: str, db: Session = Depends(get_db)):
    payload = decode_token(token)
    if payload.get('type') != 'refresh':
        raise HTTPException(status_code=401, detail='Invalid refresh token')
    user = db.query(User).filter(User.id == int(payload['sub'])).first()
    return TokenPair(access_token=create_token(str(user.id), user.org_id, user.role), refresh_token=create_token(str(user.id), user.org_id, user.role, 'refresh'))


@router.post('/auth/logout')
def logout():
    return {'ok': True}


@router.get('/me', response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.get('/org')
def get_org(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Org).filter(Org.id == user.org_id).first()


@router.post('/org/users')
def create_user(data: LoginIn, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    u = User(org_id=user.org_id, email=data.email, password_hash=hash_password(data.password), role='Viewer')
    db.add(u)
    log_admin_action(db, user.org_id, user.id, 'create_user', 'user', str(data.email))
    db.commit()
    return {'id': u.id}


@router.get('/sources', response_model=list[SourceOut])
def list_sources(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Source).filter(Source.org_id == user.org_id).all()


@router.post('/sources', response_model=SourceOut)
def create_source(payload: SourceIn, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    s = Source(org_id=user.org_id, **payload.model_dump())
    db.add(s)
    log_admin_action(db, user.org_id, user.id, 'create_source', 'source', payload.url)
    db.commit()
    db.refresh(s)
    return s


@router.patch('/sources/{id}')
def patch_source(id: int, payload: SourceIn, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    s = db.query(Source).filter(Source.id == id, Source.org_id == user.org_id).first()
    if not s:
        raise HTTPException(404)
    for k, v in payload.model_dump().items():
        setattr(s, k, v)
    log_admin_action(db, user.org_id, user.id, 'update_source', 'source', str(id))
    db.commit()
    return {'ok': True}


@router.delete('/sources/{id}')
def delete_source(id: int, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    s = db.query(Source).filter(Source.id == id, Source.org_id == user.org_id).first()
    if not s:
        raise HTTPException(404)
    db.delete(s)
    log_admin_action(db, user.org_id, user.id, 'delete_source', 'source', str(id))
    db.commit()
    return {'ok': True}


@router.post('/ingest/run')
def ingest_run(user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    sources = db.query(Source).filter(Source.org_id == user.org_id, Source.enabled.is_(True)).all()
    created = 0
    for s in sources:
        created += ingest_source(db, s)
    articles = db.query(Article).filter(Article.org_id == user.org_id).all()
    for a in articles:
        if db.query(Event).filter(Event.article_id == a.id).first():
            continue
        source = db.query(Source).filter(Source.id == a.source_id).first()
        evt = classify_text(a.raw_text or '', a.title, source.credibility_tier if source else 2)
        if evt:
            db.add(Event(org_id=user.org_id, article_id=a.id, event_type=evt.event_type, severity=evt.severity, confidence=evt.confidence, countries=evt.countries, region='global', summary=evt.summary, happened_at=a.published_at or datetime.utcnow()))
    db.commit()
    return {'created_articles': created}


@router.post('/score/run')
def score_run(user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    compute_scores(db, user.org_id)
    evaluate_alerts(db, user.org_id)
    return {'ok': True}


@router.get('/ingest/status')
def ingest_status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {'articles': db.query(Article).filter(Article.org_id == user.org_id).count(), 'events': db.query(Event).filter(Event.org_id == user.org_id).count()}


@router.get('/jobs/status')
def jobs_status(user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin'))):
    return {'queue_mode': 'enabled_or_external', 'note': 'Use worker metrics in prod; manual endpoints remain available when queue disabled.'}


@router.get('/events')
def get_events(event_type: str | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(Event).filter(Event.org_id == user.org_id)
    if event_type:
        q = q.filter(Event.event_type == event_type)
    return q.order_by(Event.happened_at.desc()).limit(200).all()


@router.get('/events/{id}')
def get_event(id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Event).filter(Event.id == id, Event.org_id == user.org_id).first()


@router.get('/articles/{id}')
def get_article(id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Article).filter(Article.id == id, Article.org_id == user.org_id).first()


@router.get('/risk/latest')
def risk_latest(scope_type: str, scope_key: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(RiskScore).filter(RiskScore.org_id == user.org_id, RiskScore.scope_type == scope_type, RiskScore.scope_key == scope_key).order_by(RiskScore.computed_at.desc()).first()


@router.get('/risk/timeseries')
def risk_timeseries(scope_type: str, scope_key: str, window: int = 24, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    start = datetime.utcnow() - timedelta(hours=window)
    return db.query(RiskScore).filter(RiskScore.org_id == user.org_id, RiskScore.scope_type == scope_type, RiskScore.scope_key == scope_key, RiskScore.computed_at >= start).all()


@router.get('/watchlists')
def wl_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Watchlist).filter(Watchlist.org_id == user.org_id).all()


@router.post('/watchlists')
def wl_create(payload: dict, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    w = Watchlist(org_id=user.org_id, **payload)
    db.add(w)
    db.commit()
    return w


@router.patch('/watchlists/{id}')
def wl_patch(id: int, payload: dict, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    w = db.query(Watchlist).filter(Watchlist.id == id, Watchlist.org_id == user.org_id).first()
    for k, v in payload.items():
        setattr(w, k, v)
    db.commit()
    return w


@router.delete('/watchlists/{id}')
def wl_del(id: int, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    w = db.query(Watchlist).filter(Watchlist.id == id, Watchlist.org_id == user.org_id).first()
    db.delete(w)
    db.commit()
    return {'ok': True}


@router.get('/alerts/rules')
def ar_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AlertRule).filter(AlertRule.org_id == user.org_id).all()


@router.post('/alerts/rules')
def ar_create(payload: dict, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    r = AlertRule(org_id=user.org_id, **payload)
    db.add(r)
    db.commit()
    return r


@router.patch('/alerts/rules/{id}')
def ar_patch(id: int, payload: dict, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    r = db.query(AlertRule).filter(AlertRule.id == id, AlertRule.org_id == user.org_id).first()
    for k, v in payload.items():
        setattr(r, k, v)
    db.commit()
    return r


@router.delete('/alerts/rules/{id}')
def ar_del(id: int, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    r = db.query(AlertRule).filter(AlertRule.id == id, AlertRule.org_id == user.org_id).first()
    db.delete(r)
    db.commit()
    return {'ok': True}


@router.get('/alerts/deliveries')
def ad_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AlertDelivery).filter(AlertDelivery.org_id == user.org_id).all()


@router.post('/alerts/rules/{id}/test')
def ar_test(id: int, user: User = Depends(require_roles('Analyst', 'OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    db.add(AlertDelivery(org_id=user.org_id, alert_rule_id=id, payload_json={'test': True}, status='sent'))
    db.commit()
    return {'ok': True}


@router.get('/health')
def health(db: Session = Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status': 'ok'}


@router.get('/metrics')
def metrics(db: Session = Depends(get_db)):
    return f'gcip_events_total {db.query(Event).count()}\n'


@router.post('/api-keys')
def key_create(payload: dict, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    plain = secrets.token_urlsafe(32)
    hashed = hashlib.sha256(plain.encode()).hexdigest()
    key = APIKey(org_id=user.org_id, name=payload.get('name', 'default'), key_hash=hashed, scopes=payload.get('scopes', []))
    db.add(key)
    db.commit()
    return {'id': key.id, 'api_key': plain}


@router.get('/api-keys')
def key_list(user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    return db.query(APIKey).filter(APIKey.org_id == user.org_id).all()


@router.delete('/api-keys/{id}')
def key_del(id: int, user: User = Depends(require_roles('OrgAdmin', 'PlatformAdmin')), db: Session = Depends(get_db)):
    k = db.query(APIKey).filter(APIKey.id == id, APIKey.org_id == user.org_id).first()
    db.delete(k)
    db.commit()
    return {'ok': True}
