import os
from sqlalchemy.orm import Session
from common.models import Job, Video
from .ingest import download_video
from .transcribe import transcribe_video, format_transcript_with_timestamps
from .shots import detect_shots_and_keyframes
from .thumbnails import generate_thumbnails
from .summarize import summarize_transcript
from .clips import select_highlight_segments, generate_clips


def run_pipeline(db: Session, job: Job, title: str | None = None, log=None) -> int:
    """
    Run end-to-end video processing pipeline.
    Returns: video_id
    """
    def _log(msg: str):
        if log:
            log("INFO", msg)
        else:
            print(f"[{job.id}] {msg}")
    
    _log("Starting pipeline")
    
    # 1. Ingest
    _log("Downloading video")
    local_path, metadata = download_video(job.source, job.video_path_or_url)
    
    # 2. Create Video record
    video = Video(
        title=title or "Untitled",
        duration=metadata.get("duration"),
        fps=metadata.get("fps"),
        width=metadata.get("width"),
        height=metadata.get("height"),
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    
    _log(f"Created video record: {video.id}")
    
    # 3. Transcription
    _log("Transcribing audio")
    transcript_segments = transcribe_video(local_path)
    transcript_data = format_transcript_with_timestamps(transcript_segments)
    video.transcript_json = transcript_data
    db.commit()
    
    _log(f"Transcription complete: {len(transcript_segments)} segments")
    
    # 4. Shot detection & keyframes
    _log("Detecting shots and keyframes")
    keyframes = detect_shots_and_keyframes(local_path, threshold=0.3, max_keyframes=50)
    
    _log(f"Extracted {len(keyframes)} keyframes")
    
    # 5. Thumbnails
    _log("Generating thumbnails")
    thumbnails_data = generate_thumbnails(keyframes, title or "Video", job.id)
    video.thumbnails_json = thumbnails_data
    db.commit()
    
    _log(f"Thumbnails generated: {sum(len(v) for v in thumbnails_data.values())} total")
    
    # 6. Summarization
    _log("Summarizing transcript")
    summary_data = summarize_transcript(transcript_segments)
    video.summary = summary_data.get("summary", "")
    video.tags_json = {"tags": summary_data.get("tags", [])}
    video.chapters_json = {"chapters": summary_data.get("chapters", [])}
    db.commit()
    
    _log(f"Summary: {len(video.summary)} chars; Tags: {len(summary_data.get('tags', []))}")
    
    # 7. Clips (optional)
    _log("Generating highlight clips")
    try:
        highlight_segments = select_highlight_segments(
            transcript_segments,
            summary_data.get("chapters", []),
            k=3
        )
        clip_urls = generate_clips(local_path, highlight_segments, job.id)
        video.clips_json = {"clips": clip_urls}
        db.commit()
        _log(f"Clips generated: {len(clip_urls)}")
    except Exception as e:
        _log(f"Clip generation failed: {e}")
        video.clips_json = {"clips": [], "error": str(e)}
        db.commit()
    
    # Cleanup temp file if needed
    if job.source == "local" and job.video_path_or_url.startswith("s3://"):
        try:
            os.remove(local_path)
        except Exception:
            pass
    
    _log("Pipeline complete")
    return video.id
