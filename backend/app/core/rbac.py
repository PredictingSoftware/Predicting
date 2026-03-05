from fastapi import Depends, HTTPException, status
from app.api.deps import get_current_user
from app.models.models import User


def require_roles(*roles: str):
    def _dep(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Forbidden')
        return user
    return _dep
