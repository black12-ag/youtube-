from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from common.db import SessionLocal
from common.models import Video

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{video_id}")
def get_video(video_id: int, db: Session = Depends(get_db)):
    video = db.get(Video, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return {
        "id": video.id,
        "title": video.title,
        "duration": video.duration,
        "fps": video.fps,
        "width": video.width,
        "height": video.height,
        "s3_key": video.s3_key,
        "summary": video.summary,
        "tags": video.tags_json,
        "chapters": video.chapters_json,
        "thumbnails": video.thumbnails_json,
        "clips": video.clips_json,
    }


@router.get("/{video_id}/transcript")
def get_transcript(video_id: int, db: Session = Depends(get_db)):
    video = db.get(Video, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if not video.transcript_json:
        raise HTTPException(status_code=404, detail="Transcript not available")
    return video.transcript_json


@router.get("/{video_id}/thumbnails")
def get_thumbnails(video_id: int, db: Session = Depends(get_db)):
    video = db.get(Video, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if not video.thumbnails_json:
        raise HTTPException(status_code=404, detail="Thumbnails not available")
    return video.thumbnails_json
