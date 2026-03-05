import hashlib
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from sqlalchemy.orm import Session
from app.core.security import decode_token
from app.db.session import get_db
from app.models.models import APIKey, User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login')
api_key_header = APIKeyHeader(name='X-API-Key', auto_error=False)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        payload = decode_token(token)
    except Exception as ex:
        raise HTTPException(status_code=401, detail='Invalid token') from ex

    user = db.query(User).filter(User.id == int(payload['sub']), User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=401, detail='Inactive or missing user')
    return user


def get_api_key_identity(api_key: str = Depends(api_key_header), db: Session = Depends(get_db)):
    if not api_key:
        return None
    hashed = hashlib.sha256(api_key.encode()).hexdigest()
    key = db.query(APIKey).filter(APIKey.key_hash == hashed).first()
    if not key:
        raise HTTPException(status_code=401, detail='Invalid API key')
    return {'org_id': key.org_id, 'scopes': key.scopes}
