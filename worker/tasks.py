from celery import shared_task
from sqlalchemy.orm import Session
from common.celery_app import celery_app
from common.db import SessionLocal
from common.models import Job, EventLog
from .pipeline.pipeline import run_pipeline


def log_event(db: Session, job_id: str, level: str, message: str):
    ev = EventLog(job_id=job_id, level=level, message=message)
    db.add(ev)
    db.commit()


@celery_app.task(name="process_video_job")
def process_video_job(job_id: str, title: str | None = None):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            return
        job.status = "processing"
        db.commit()

        def _log(level: str, msg: str):
            log_event(db, job_id, level, msg)

        video_id = run_pipeline(db, job, title=title, log=_log)
        job.status = "completed"
        job.video_id = video_id
        db.commit()
    except Exception as e:
        job = db.get(Job, job_id)
        if job:
            job.status = "failed"
            job.error_message = str(e)
            db.commit()
        raise
    finally:
        db.close()
