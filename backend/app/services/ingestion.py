import hashlib
from urllib.parse import urlparse
from datetime import datetime
import feedparser
import requests
import trafilatura
from langdetect import detect
from sqlalchemy.orm import Session
from app.models.models import Source, Article


def dedupe_key(title: str, url: str, text: str) -> tuple[str, str]:
    domain = urlparse(url).netloc.lower()
    key = f"{domain}:{title.strip().lower()[:120]}"
    content_hash = hashlib.sha256((text or title).encode()).hexdigest()
    return key, content_hash


def ingest_source(db: Session, source: Source) -> int:
    feed = feedparser.parse(source.url)
    created = 0
    for entry in feed.entries[:25]:
        url = entry.get('link')
        title = entry.get('title', 'untitled')
        html = requests.get(url, timeout=15).text if url else ''
        text = trafilatura.extract(html) if html else title
        lang = detect(text[:2000]) if text else 'unknown'
        dkey, hsh = dedupe_key(title, url, text or '')
        exists = db.query(Article).filter(Article.org_id == source.org_id, Article.dedupe_key == dkey).first()
        if exists:
            continue
        art = Article(org_id=source.org_id, source_id=source.id, url=url, title=title, raw_html=html, raw_text=text,
                      language=lang, hash=hsh, dedupe_key=dkey, fetched_at=datetime.utcnow())
        db.add(art)
        created += 1
    db.commit()
    return created
