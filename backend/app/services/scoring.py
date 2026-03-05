from datetime import datetime, timedelta
from math import exp
from collections import defaultdict
from sqlalchemy.orm import Session
from app.models.models import Event, RiskScore

TAU = {
    'military_escalation': 12,
    'sanctions': 18,
    'energy_supply_risk': 14,
}


def compute_scores(db: Session, org_id: int, window_hours: int = 24):
    now = datetime.utcnow()
    start = now - timedelta(hours=window_hours)
    events = db.query(Event).filter(Event.org_id == org_id, Event.happened_at >= start).all()
    country_scores = defaultdict(float)
    by_type = defaultdict(float)
    contributors = []
    for e in events:
        hours = max(0.1, (now - e.happened_at).total_seconds() / 3600)
        tau = TAU.get(e.event_type, 16)
        decay = exp(-hours / tau)
        value = e.severity * e.confidence * decay
        by_type[e.event_type] += value
        keys = e.countries or ['global']
        for k in keys:
            country_scores[k] += value
        contributors.append({'event_id': e.id, 'event_type': e.event_type, 'value': round(value, 2)})

    for key, total in country_scores.items():
        normalized = min(100.0, total / 3)
        row = RiskScore(
            org_id=org_id,
            scope_type='country' if key != 'global' else 'global',
            scope_key=key,
            score=round(normalized, 2),
            window_hours=window_hours,
            components_json={
                'top_contributing_events': sorted(contributors, key=lambda x: x['value'], reverse=True)[:5],
                'breakdown_by_event_type': {k: round(v, 2) for k, v in by_type.items()},
                'last_updated': now.isoformat(),
            },
        )
        db.add(row)
    db.commit()
