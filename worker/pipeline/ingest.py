import os
import subprocess
import tempfile
from pathlib import Path
from typing import Tuple
import requests
from common.config import settings
from common.s3 import get_s3


def download_video(source: str, video_path_or_url: str) -> Tuple[str, dict]:
    """
    Download or locate video file and return local path + metadata.
    Returns: (local_path, metadata_dict)
    """
    if source == "local":
        if video_path_or_url.startswith("s3://"):
            # Download from S3
            bucket, key = video_path_or_url.replace("s3://", "").split("/", 1)
            s3 = get_s3()
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
            s3.download_fileobj(bucket, key, tmp)
            tmp.close()
            local_path = tmp.name
        else:
            # Local file path
            if not os.path.exists(video_path_or_url):
                raise FileNotFoundError(f"Video not found: {video_path_or_url}")
            local_path = video_path_or_url
    elif source == "youtube":
        # Download from YouTube (requires yt-dlp or similar)
        # For now, placeholder: assume video_path_or_url is a direct URL
        # In production, use yt-dlp with OAuth if needed
        raise NotImplementedError("YouTube download not yet implemented. Use local files or S3.")
    else:
        raise ValueError(f"Unknown source: {source}")

    # Extract metadata with ffprobe
    metadata = extract_metadata(local_path)
    return local_path, metadata


def extract_metadata(video_path: str) -> dict:
    """Extract duration, fps, resolution using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-show_entries", "format=duration",
        "-of", "json",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    import json
    data = json.loads(result.stdout)
    
    stream = data.get("streams", [{}])[0]
    fmt = data.get("format", {})
    
    width = stream.get("width", 0)
    height = stream.get("height", 0)
    fps_str = stream.get("r_frame_rate", "25/1")
    num, denom = map(int, fps_str.split("/"))
    fps = num / denom if denom else 25.0
    duration = float(stream.get("duration") or fmt.get("duration") or 0)
    
    return {
        "width": width,
        "height": height,
        "fps": fps,
        "duration": duration,
    }
