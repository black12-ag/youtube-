import io
from typing import List, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common.s3 import put_bytes


ASPECTS = {
    "16x9": (16, 9),
    "4x5": (4, 5),
    "9x16": (9, 16),
}


def center_crop_to_aspect(img: Image.Image, w_ratio: int, h_ratio: int) -> Image.Image:
    W, H = img.size
    target_h = W * h_ratio / w_ratio
    if target_h <= H:
        new_h = int(target_h)
        top = (H - new_h) // 2
        return img.crop((0, top, W, top + new_h))
    else:
        target_w = int(H * w_ratio / h_ratio)
        left = (W - target_w) // 2
        return img.crop((left, 0, left + target_w, H))


def overlay_title(img: Image.Image, title: str, size: int = 64) -> Image.Image:
    if not title:
        return img
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size=size)
    except Exception:
        font = ImageFont.load_default()
    
    W, H = img.size
    max_width = int(W * 0.9)
    
    # Simple text wrapping
    words = title.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        tw = draw.textbbox((0, 0), test, font=font)[2]
        if tw > max_width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    
    text_h = sum(draw.textbbox((0, 0), ln, font=font)[3] for ln in lines) + 10 * (len(lines) - 1)
    y = H - text_h - int(H * 0.06)
    
    # Background
    pad = 20
    draw.rectangle([0, y - pad, W, y + text_h + pad], fill=(0, 0, 0, 160))
    
    # Text with shadow
    line_y = y
    for ln in lines:
        tw = draw.textbbox((0, 0), ln, font=font)[2]
        x = (W - tw) // 2
        draw.text((x+2, line_y+2), ln, font=font, fill=(0, 0, 0))
        draw.text((x, line_y), ln, font=font, fill=(255, 255, 255))
        line_y += draw.textbbox((0, 0), ln, font=font)[3] + 10
    
    return img


def generate_thumbnails(keyframes: List[Tuple[float, np.ndarray]], title: str, job_id: str) -> dict:
    """
    Generate thumbnails from keyframes and upload to S3.
    Returns: {"16x9": [url1, url2, ...], "4x5": [...], "9x16": [...]}
    """
    chosen = keyframes[:5] if len(keyframes) >= 5 else keyframes
    
    result = {aspect: [] for aspect in ASPECTS}
    
    for aspect_name, (arw, arh) in ASPECTS.items():
        for i, (ts, frame) in enumerate(chosen, start=1):
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img = center_crop_to_aspect(img, arw, arh)
            img = overlay_title(img, title, size=64)
            
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            buf.seek(0)
            
            key = f"thumbnails/{job_id}/thumb_{aspect_name}_{i}.png"
            url = put_bytes(key, buf.read(), content_type="image/png")
            result[aspect_name].append(url)
    
    return result
