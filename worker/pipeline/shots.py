import cv2
import numpy as np
from typing import List, Tuple


def detect_shots_and_keyframes(video_path: str, threshold: float = 0.3, max_keyframes: int = 50) -> List[Tuple[float, np.ndarray]]:
    """
    Detect shot boundaries using histogram difference and extract keyframes.
    Returns: [(timestamp_seconds, frame_bgr), ...]
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    
    prev_hist = None
    keyframes = []
    frame_idx = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Sample every Nth frame to reduce computation
        if frame_idx % max(1, total_frames // max_keyframes) != 0:
            frame_idx += 1
            continue
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        
        if prev_hist is not None:
            diff = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
            if diff > threshold:
                timestamp = frame_idx / fps
                keyframes.append((timestamp, frame.copy()))
        
        prev_hist = hist
        frame_idx += 1
    
    cap.release()
    
    # Rank by variance and diversity
    scored = []
    for ts, frame in keyframes:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        variance = float(np.var(gray))
        scored.append((variance, ts, frame))
    
    scored.sort(reverse=True)
    
    # Select top diverse keyframes
    top = []
    used_ts = []
    for var, ts, frame in scored:
        if len(top) >= 20:
            break
        if all(abs(ts - u) > 2.0 for u in used_ts):
            top.append((ts, frame))
            used_ts.append(ts)
    
    return top
