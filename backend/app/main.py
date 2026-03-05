import logging
from fastapi import FastAPI
from app.api.routes import router
from app.core.config import get_settings
from app.core.cors import configure_cors
from app.db.session import Base, engine
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_context import RequestContextMiddleware
import app.models.models  # noqa

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('gcip')

settings = get_settings()
settings.validate_runtime()
logger.info('GCIP config summary: %s', settings.summary())

Base.metadata.create_all(bind=engine)
app = FastAPI(title='GCIP', version='1.0.0')
configure_cors(app)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(RateLimitMiddleware)
app.include_router(router)


@app.get('/')
def root():
    return {'name': 'GCIP'}
