from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.models import AlertRule, AlertDelivery, RiskScore


def evaluate_alerts(db: Session, org_id: int):
    rules = db.query(AlertRule).filter(AlertRule.org_id == org_id, AlertRule.enabled.is_(True)).all()
    for rule in rules:
        threshold = rule.thresholds_json.get('risk_over')
        scope_key = rule.thresholds_json.get('scope_key', 'global')
        latest = db.query(RiskScore).filter(RiskScore.org_id == org_id, RiskScore.scope_key == scope_key).order_by(RiskScore.computed_at.desc()).first()
        if not latest or not threshold or latest.score <= threshold:
            continue
        recent = db.query(AlertDelivery).filter(
            AlertDelivery.alert_rule_id == rule.id,
            AlertDelivery.triggered_at >= datetime.utcnow() - timedelta(minutes=rule.cooldown_min),
        ).first()
        if recent:
            continue
        db.add(AlertDelivery(org_id=org_id, alert_rule_id=rule.id, payload_json={'score': latest.score, 'scope_key': scope_key}, status='sent'))
    db.commit()
