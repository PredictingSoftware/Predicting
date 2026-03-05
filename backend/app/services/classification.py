from dataclasses import dataclass

EVENT_PATTERNS = {
    'sanctions': ['sanction', 'embargo'],
    'airspace_disruption': ['airspace closed', 'flight suspended'],
    'shipping_disruption': ['shipping lane', 'port disruption', 'strait'],
    'energy_supply_risk': ['oil supply', 'gas supply', 'pipeline'],
    'cyber_incident': ['cyber attack', 'ransomware', 'data breach'],
    'diplomacy': ['talks', 'summit', 'diplomatic'],
    'military_escalation': ['military', 'troops', 'missile', 'strike'],
    'civil_unrest': ['protest', 'riot', 'unrest'],
    'trade_restriction': ['tariff', 'export control', 'trade restriction'],
}

WEIGHTS = {k: v for k, v in zip(EVENT_PATTERNS.keys(), [45, 60, 65, 70, 55, 35, 85, 50, 58])}

COUNTRIES = ['South Africa', 'United States', 'China', 'Russia', 'Ukraine', 'Israel', 'Iran', 'India']


@dataclass
class ClassifiedEvent:
    event_type: str
    confidence: float
    severity: int
    countries: list[str]
    summary: str


def classify_text(text: str, title: str = '', source_tier: int = 2) -> ClassifiedEvent | None:
    blob = f'{title} {text}'.lower()
    for event_type, patterns in EVENT_PATTERNS.items():
        hit = sum(1 for p in patterns if p in blob)
        if hit:
            confidence = min(1.0, 0.35 + hit * 0.25)
            base = WEIGHTS[event_type] + hit * 5 + (3 - source_tier) * 5
            severity = max(0, min(100, base))
            countries = [c for c in COUNTRIES if c.lower() in blob]
            return ClassifiedEvent(event_type, confidence, severity, countries, title[:300] or text[:300])
    return None
