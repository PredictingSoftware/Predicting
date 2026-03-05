from app.services.ingestion import dedupe_key


def test_dedupe_key_stable():
    a = dedupe_key('Title', 'https://example.com/x', 'abc')
    b = dedupe_key('Title', 'https://example.com/y', 'abc')
    assert a[0] == b[0]
