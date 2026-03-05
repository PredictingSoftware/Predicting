from functools import lru_cache
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    env: str = Field(default='dev', alias='ENV')
    database_url: str = Field(alias='DATABASE_URL')
    jwt_secret: str = Field(alias='JWT_SECRET')
    jwt_access_ttl_min: int = Field(default=30, alias='JWT_ACCESS_TTL_MIN')
    jwt_refresh_ttl_days: int = Field(default=7, alias='JWT_REFRESH_TTL_DAYS')
    cors_origins: str = Field(default='http://localhost:5173', alias='CORS_ORIGINS')
    app_base_url: str = Field(default='http://localhost:8000', alias='APP_BASE_URL')
    first_admin_email: str = Field(default='admin@gcip.local', alias='FIRST_ADMIN_EMAIL')
    first_admin_password: str = Field(default='ChangeMe123!', alias='FIRST_ADMIN_PASSWORD')

    redis_url: str | None = Field(default=None, alias='REDIS_URL')
    queue_enabled: bool = Field(default=False, alias='QUEUE_ENABLED')
    smtp_host: str | None = Field(default=None, alias='SMTP_HOST')
    smtp_port: int = Field(default=587, alias='SMTP_PORT')
    smtp_user: str | None = Field(default=None, alias='SMTP_USER')
    smtp_pass: str | None = Field(default=None, alias='SMTP_PASS')
    smtp_from: str | None = Field(default=None, alias='SMTP_FROM')
    sentry_dsn: str | None = Field(default=None, alias='SENTRY_DSN')
    rate_limit_rps: int = Field(default=5, alias='RATE_LIMIT_RPS')
    rate_limit_burst: int = Field(default=20, alias='RATE_LIMIT_BURST')
    max_body_bytes: int = Field(default=1_000_000, alias='MAX_BODY_BYTES')

    @field_validator('env')
    @classmethod
    def valid_env(cls, v: str) -> str:
        if v not in {'dev', 'prod'}:
            raise ValueError('ENV must be dev or prod')
        return v

    @property
    def cors_origin_list(self) -> list[str]:
        return [s.strip() for s in self.cors_origins.split(',') if s.strip()]

    def validate_runtime(self) -> None:
        if self.env == 'prod':
            weak = {'change-me', 'secret', 'supersecret', 'dev-secret'}
            if len(self.jwt_secret) < 32 or self.jwt_secret.lower() in weak:
                raise RuntimeError('Refusing startup: JWT_SECRET is weak in prod.')
            if self.first_admin_password == 'ChangeMe123!':
                raise RuntimeError('Refusing startup: FIRST_ADMIN_PASSWORD must be changed in prod.')
            if '*' in self.cors_origin_list:
                raise RuntimeError('Refusing startup: CORS_ORIGINS cannot contain * in prod.')

    def summary(self) -> dict:
        return {
            'env': self.env,
            'database_configured': bool(self.database_url),
            'queue_enabled': self.queue_enabled,
            'redis_configured': bool(self.redis_url),
            'cors_origins': self.cors_origin_list,
            'smtp_configured': bool(self.smtp_host),
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
