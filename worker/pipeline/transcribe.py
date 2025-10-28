from typing import List, Dict
from faster_whisper import WhisperModel
from common.config import settings


def transcribe_video(video_path: str) -> List[Dict]:
    """
    Transcribe video using faster-whisper.
    Returns list of segments: [{"start": float, "end": float, "text": str}, ...]
    """
    model_size = settings.whisper_model or "tiny"
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    
    segments_list = []
    segments, info = model.transcribe(video_path, beam_size=5, language="en")
    
    for seg in segments:
        segments_list.append({
            "start": seg.start,
            "end": seg.end,
            "text": seg.text.strip(),
        })
    
    return segments_list


def format_transcript_with_timestamps(segments: List[Dict]) -> dict:
    """
    Format transcript with timestamps for storage.
    Returns: {"segments": [...], "full_text": "..."}
    """
    full_text = " ".join(s["text"] for s in segments)
    return {
        "segments": segments,
        "full_text": full_text,
    }
