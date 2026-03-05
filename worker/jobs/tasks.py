from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings
from app.models.models import Org, Source
from app.services.alerts import evaluate_alerts
from app.services.ingestion import ingest_source
from app.services.scoring import compute_scores


def _db():
    settings = get_settings()
    engine = create_engine(settings.database_url)
    return sessionmaker(bind=engine)()


def fetch_source_job(source_id: int):
    db = _db()
    source = db.query(Source).filter(Source.id == source_id).first()
    if source and source.enabled:
        ingest_source(db, source)


def compute_risk_scores_job(org_id: int):
    db = _db()
    compute_scores(db, org_id)


def evaluate_alerts_job(org_id: int):
    db = _db()
    evaluate_alerts(db, org_id)


def enqueue_all_inline():
    db = _db()
    for s in db.query(Source).filter(Source.enabled.is_(True)).all():
        ingest_source(db, s)
    for org in db.query(Org).all():
        compute_scores(db, org.id)
        evaluate_alerts(db, org.id)
