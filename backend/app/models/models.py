from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, ForeignKey, Float, Text, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class Org(Base):
    __tablename__ = 'orgs'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    plan: Mapped[str] = mapped_column(String(50), default='free')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), default='Viewer')
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class APIKey(Base):
    __tablename__ = 'api_keys'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    name: Mapped[str] = mapped_column(String(255))
    key_hash: Mapped[str] = mapped_column(String(255), unique=True)
    scopes: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Source(Base):
    __tablename__ = 'sources'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[str] = mapped_column(String(10), default='rss')
    url: Mapped[str] = mapped_column(String(1024))
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    fetch_interval_min: Mapped[int] = mapped_column(Integer, default=30)
    credibility_tier: Mapped[int] = mapped_column(Integer, default=2)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Ingestion(Base):
    __tablename__ = 'ingestions'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    source_id: Mapped[int] = mapped_column(ForeignKey('sources.id'))
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default='started')
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class Article(Base):
    __tablename__ = 'articles'
    __table_args__ = (UniqueConstraint('org_id', 'dedupe_key', name='uq_article_org_dedupe'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    source_id: Mapped[int] = mapped_column(ForeignKey('sources.id'))
    url: Mapped[str] = mapped_column(String(2048))
    title: Mapped[str] = mapped_column(String(1024))
    author: Mapped[str | None] = mapped_column(String(255), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    raw_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    language: Mapped[str | None] = mapped_column(String(16), nullable=True)
    hash: Mapped[str] = mapped_column(String(64), index=True)
    dedupe_key: Mapped[str] = mapped_column(String(255), index=True)


class Entity(Base):
    __tablename__ = 'entities'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    kind: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(255))
    normalized_name: Mapped[str] = mapped_column(String(255), index=True)


class ArticleEntity(Base):
    __tablename__ = 'article_entities'
    article_id: Mapped[int] = mapped_column(ForeignKey('articles.id'), primary_key=True)
    entity_id: Mapped[int] = mapped_column(ForeignKey('entities.id'), primary_key=True)


class Event(Base):
    __tablename__ = 'events'
    __table_args__ = (Index('ix_events_event_type_happened_at', 'event_type', 'happened_at'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    article_id: Mapped[int] = mapped_column(ForeignKey('articles.id'), unique=True)
    event_type: Mapped[str] = mapped_column(String(64), index=True)
    severity: Mapped[int] = mapped_column(Integer)
    confidence: Mapped[float] = mapped_column(Float)
    region: Mapped[str | None] = mapped_column(String(120), nullable=True)
    countries: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    summary: Mapped[str] = mapped_column(Text)
    happened_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RiskScore(Base):
    __tablename__ = 'risk_scores'
    __table_args__ = (Index('ix_risk_scope_time', 'scope_type', 'scope_key', 'computed_at'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    scope_type: Mapped[str] = mapped_column(String(20))
    scope_key: Mapped[str] = mapped_column(String(120))
    score: Mapped[float] = mapped_column(Float)
    computed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    window_hours: Mapped[int] = mapped_column(Integer, default=24)
    components_json: Mapped[dict] = mapped_column(JSONB)


class SectorImpact(Base):
    __tablename__ = 'sector_impacts'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey('events.id'))
    sector: Mapped[str] = mapped_column(String(100))
    impact_score: Mapped[float] = mapped_column(Float)
    rationale: Mapped[str] = mapped_column(Text)


class Watchlist(Base):
    __tablename__ = 'watchlists'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    name: Mapped[str] = mapped_column(String(255))
    countries: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    regions: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    keywords: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])


class AlertRule(Base):
    __tablename__ = 'alert_rules'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    name: Mapped[str] = mapped_column(String(255))
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    thresholds_json: Mapped[dict] = mapped_column(JSONB)
    watchlist_id: Mapped[int | None] = mapped_column(ForeignKey('watchlists.id'), nullable=True)
    channels_json: Mapped[dict] = mapped_column(JSONB)
    cooldown_min: Mapped[int] = mapped_column(Integer, default=60)


class AlertDelivery(Base):
    __tablename__ = 'alert_deliveries'
    __table_args__ = (Index('ix_alert_deliveries_triggered_at', 'triggered_at'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    alert_rule_id: Mapped[int] = mapped_column(ForeignKey('alert_rules.id'))
    triggered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    payload_json: Mapped[dict] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(50), default='sent')
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey('orgs.id'), index=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True)
    action: Mapped[str] = mapped_column(String(120))
    target_type: Mapped[str] = mapped_column(String(120))
    target_id: Mapped[str] = mapped_column(String(120))
    metadata_json: Mapped[dict] = mapped_column(JSONB, default={})
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
