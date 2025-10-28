import subprocess
import tempfile
from typing import List, Dict
from common.s3 import put_file


def select_highlight_segments(transcript: List[Dict], chapters: List[Dict], k: int = 3) -> List[Dict]:
    """
    Select top k highlight segments from transcript based on scoring.
    Returns: [{"start": float, "end": float, "duration": int}, ...]
    """
    from .summarize import score_sentence
    
    scored = []
    for seg in transcript:
        text = seg.get("text", "")
        if not text:
            continue
        sc = score_sentence(text)
        scored.append((sc, seg))
    
    scored.sort(reverse=True)
    
    # Pick top k non-overlapping segments
    target_lengths = [15, 30, 60]
    highlights = []
    used = []
    
    for sc, seg in scored:
        if len(highlights) >= k:
            break
        
        start = seg["start"]
        end = seg["end"]
        
        # Check overlap
        if any(not (end <= u["start"] or start >= u["end"]) for u in used):
            continue
        
        # Expand to target length
        mid = (start + end) / 2
        target = target_lengths[min(len(highlights), len(target_lengths) - 1)]
        start = max(0.0, mid - target / 2)
        end = start + target
        
        highlights.append({"start": start, "end": end, "duration": target})
        used.append({"start": start, "end": end})
    
    return highlights


def generate_clips(video_path: str, segments: List[Dict], job_id: str) -> List[str]:
    """
    Generate short clips using FFmpeg and upload to S3.
    Returns: [url1, url2, ...]
    """
    urls = []
    
    for i, seg in enumerate(segments, start=1):
        start = seg["start"]
        end = seg["end"]
        duration = max(0.1, end - start)
        
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tmp.close()
        
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{start:.3f}",
            "-i", video_path,
            "-t", f"{duration:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            tmp.name
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        key = f"clips/{job_id}/clip_{i}_{int(seg['duration'])}s.mp4"
        url = put_file(tmp.name, key, content_type="video/mp4")
        urls.append(url)
    
    return urls
