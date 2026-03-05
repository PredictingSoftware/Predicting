import time
from app.core.config import get_settings

settings = get_settings()
if settings.queue_enabled and settings.redis_url:
    from redis import Redis
    from rq import Queue
    from worker.jobs.tasks import fetch_source_job, compute_risk_scores_job, evaluate_alerts_job, _db

    redis = Redis.from_url(settings.redis_url)
    q = Queue('gcip', connection=redis, default_timeout=300)

    while True:
        db = _db()
        for s in db.execute('SELECT id FROM sources WHERE enabled = true').fetchall():
            q.enqueue(fetch_source_job, s[0], retry=3)
        for o in db.execute('SELECT id FROM orgs').fetchall():
            q.enqueue(compute_risk_scores_job, o[0], retry=2)
            q.enqueue(evaluate_alerts_job, o[0], retry=2)
        time.sleep(300)
else:
    from worker.jobs.tasks import enqueue_all_inline
    while True:
        enqueue_all_inline()
        time.sleep(300)
