from app.services.classification import WEIGHTS


def test_scoring_weights_defined():
    assert WEIGHTS['military_escalation'] > WEIGHTS['diplomacy']
