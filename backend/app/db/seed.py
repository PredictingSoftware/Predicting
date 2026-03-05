from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.models import Org, Source, User

DEFAULT_SOURCES = [
    ('Reuters World', 'https://feeds.reuters.com/Reuters/worldNews'),
    ('AllAfrica South Africa', 'https://allafrica.com/tools/headlines/rdf/southafrica/headlines.rdf'),
    ('US State Dept', 'https://www.state.gov/feeds/press-releases.xml'),
    ('EIA News', 'https://www.eia.gov/rss/todayinenergy.xml'),
]


def run_seed():
    settings = get_settings()
    db = SessionLocal()
    org = db.query(Org).filter(Org.name == 'DemoOrg').first()
    if not org:
        org = Org(name='DemoOrg', plan='enterprise')
        db.add(org)
        db.flush()

    admin = db.query(User).filter(User.email == settings.first_admin_email).first()
    if not admin:
        admin = User(org_id=org.id, email=settings.first_admin_email, password_hash=hash_password(settings.first_admin_password), role='PlatformAdmin')
        db.add(admin)

    for name, url in DEFAULT_SOURCES:
        existing = db.query(Source).filter(Source.org_id == org.id, Source.url == url).first()
        if not existing:
            db.add(Source(org_id=org.id, name=name, url=url, type='rss', enabled=True, fetch_interval_min=30, credibility_tier=2))

    db.commit()


if __name__ == '__main__':
    run_seed()
