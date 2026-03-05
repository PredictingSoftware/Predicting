from app.core.security import hash_password, verify_password, create_token, decode_token


def test_auth_flow_primitives():
    h = hash_password('abc123')
    assert verify_password('abc123', h)
    token = create_token('1', 1, 'OrgAdmin')
    payload = decode_token(token)
    assert payload['sub'] == '1'
