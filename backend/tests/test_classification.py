from app.services.classification import classify_text


def test_rules_classifier_detects_event():
    evt = classify_text('Government announced new sanctions on trade and embargo measures', 'Sanctions update')
    assert evt is not None
    assert evt.event_type == 'sanctions'
