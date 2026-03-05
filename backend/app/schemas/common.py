from pydantic import BaseModel, EmailStr
from datetime import datetime


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = 'bearer'


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class RegisterIn(BaseModel):
    org_name: str
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
    org_id: int

    class Config:
        from_attributes = True


class SourceIn(BaseModel):
    name: str
    type: str = 'rss'
    url: str
    enabled: bool = True
    fetch_interval_min: int = 30
    credibility_tier: int = 2


class SourceOut(SourceIn):
    id: int
    org_id: int
    created_at: datetime

    class Config:
        from_attributes = True
