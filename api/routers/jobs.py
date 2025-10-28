from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from uuid import uuid4
from typing import Optional
from common.db import SessionLocal
from common.models import Job, Video
from common.s3 import put_bytes
from common.config import settings
from worker.tasks import process_video_job

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("")
async def create_job(
    source: str = Form(..., pattern="^(local|youtube)$"),
    video_path_or_url: Optional[str] = Form(None),
    owner_email: str = Form(...),
    permissions_proof: Optional[str] = Form(None),
    title: Optional[str] = Form(None),
    dry_run: bool = Form(False),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    if source not in {"local", "youtube"}:
        raise HTTPException(status_code=422, detail="Invalid source")

    if source == "local" and not settings.allow_local_files:
        raise HTTPException(status_code=403, detail="Local files not allowed")

    if source == "youtube" and not permissions_proof:
        raise HTTPException(status_code=400, detail="permissions_proof required for YouTube source")

    job_id = str(uuid4())

    vpu = video_path_or_url

    if file is not None:
        data = await file.read()
        key = f"uploads/{job_id}/{file.filename}"
        put_bytes(key, data, content_type=file.content_type or "application/octet-stream")
        vpu = f"s3://{settings.s3_bucket}/{key}"

    if not vpu and not dry_run:
        raise HTTPException(status_code=400, detail="video_path_or_url or file must be provided")

    job = Job(
        id=job_id,
        status="queued" if not dry_run else "completed",
        source=source,
        video_path_or_url=vpu or "",
        owner_email=owner_email,
        permissions_proof=permissions_proof,
    )
    db.add(job)
    db.commit()

    if dry_run:
        return {"id": job_id, "status": job.status}

    # Dispatch async worker
    process_video_job.delay(job_id, title=title)

    return {"id": job_id, "status": "queued"}


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
        "id": job.id,
        "status": job.status,
        "source": job.source,
        "video_path_or_url": job.video_path_or_url,
        "owner_email": job.owner_email,
        "video_id": job.video_id,
        "error": job.error_message,
    }
