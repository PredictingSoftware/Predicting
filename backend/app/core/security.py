from datetime import datetime, timedelta, timezone
from jose import jwt
from passlib.context import CryptContext
from app.core.config import get_settings

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
ALGO = 'HS256'


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_token(sub: str, org_id: int, role: str, token_type: str = 'access') -> str:
    settings = get_settings()
    ttl = settings.jwt_access_ttl_min if token_type == 'access' else settings.jwt_refresh_ttl_days * 24 * 60
    payload = {
        'sub': sub,
        'org_id': org_id,
        'role': role,
        'type': token_type,
        'exp': datetime.now(timezone.utc) + timedelta(minutes=ttl),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGO)


def decode_token(token: str) -> dict:
    settings = get_settings()
    return jwt.decode(token, settings.jwt_secret, algorithms=[ALGO])
