import argparse
import os
from pathlib import Path
from typing import List, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ASPECTS = {
    "16x9": (16, 9),
    "4x5": (4, 5),
    "9x16": (9, 16),
}


def extract_keyframes(video_path: str, max_frames: int = 50) -> List[Tuple[int, np.ndarray]]:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, total // max_frames)

    prev_hist = None
    keyframes = []

    frame_index = 0
    grabbed = True
    while grabbed:
        grabbed, frame = cap.read()
        if not grabbed:
            break
        if frame_index % step != 0:
            frame_index += 1
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        score = 1.0
        if prev_hist is not None:
            score = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
        prev_hist = hist
        keyframes.append((frame_index, frame.copy()))
        frame_index += 1

    cap.release()

    # Rank frames by variance and histogram distance heuristic
    scored = []
    for idx, frame in keyframes:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        variance = float(np.var(gray))
        scored.append((variance, idx, frame))

    scored.sort(reverse=True)
    # Keep top 20 diverse frames by index spread
    top = []
    used = []
    for s in scored:
        if len(top) >= 20:
            break
        _, idx, frame = s
        if all(abs(idx - u) > step * 5 for u in used):
            top.append((idx, frame))
            used.append(idx)

    return top


def center_crop_to_aspect(img: Image.Image, w_ratio: int, h_ratio: int) -> Image.Image:
    W, H = img.size
    target = W * h_ratio / w_ratio
    if target <= H:
        # crop vertically
        new_h = int(target)
        top = (H - new_h) // 2
        return img.crop((0, top, W, top + new_h))
    else:
        # crop horizontally
        target_w = int(H * w_ratio / h_ratio)
        left = (W - target_w) // 2
        return img.crop((left, 0, left + target_w, H))


def overlay_title(img: Image.Image, title: str, font_path: str | None, size: int) -> Image.Image:
    if not title:
        return img
    draw = ImageDraw.Draw(img)
    # Choose font
    try:
        font = ImageFont.truetype(font_path or "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size=size)
    except Exception:
        font = ImageFont.load_default()
    text = title
    W, H = img.size
    # Text wrapping simple heuristic
    max_width = int(W * 0.9)
    lines = []
    words = text.split()
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        tw, th = draw.textbbox((0, 0), test, font=font)[2:]
        if tw > max_width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)

    text_h = sum(draw.textbbox((0, 0), ln, font=font)[3] - draw.textbbox((0,0), ln, font=font)[1] for ln in lines) + 10 * (len(lines) - 1)
    y = H - text_h - int(H * 0.06)

    # Background rectangle for contrast
    pad = 20
    rect_top = y - pad
    rect_bottom = y + text_h + pad
    draw.rectangle([0, rect_top, W, rect_bottom], fill=(0, 0, 0, 160))

    # Draw shadowed white text
    line_y = y
    for ln in lines:
        tw, th = draw.textbbox((0, 0), ln, font=font)[2:]
        x = (W - tw) // 2
        # Shadow
        draw.text((x+2, line_y+2), ln, font=font, fill=(0, 0, 0))
        # Text
        draw.text((x, line_y), ln, font=font, fill=(255, 255, 255))
        line_y += th + 10
    return img


def save_thumbnails(frames: List[Tuple[int, np.ndarray]], out_dir: Path, title: str, font: str | None, size: int, safe_mode: bool):
    out_dir.mkdir(parents=True, exist_ok=True)
    # pick top 5
    chosen = frames[:5] if len(frames) >= 5 else frames
    for aspect_name, (arw, arh) in ASPECTS.items():
        for i, (_, frame) in enumerate(chosen, start=1):
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img = center_crop_to_aspect(img, arw, arh)
            if not safe_mode:
                img = overlay_title(img, title, font, size)
            fname = out_dir / f"thumb_{aspect_name}_{i}.png"
            img.save(fname, format="PNG")


def main():
    ap = argparse.ArgumentParser(description="Thumbnail generator based on keyframes")
    ap.add_argument('--input', required=True, help='Path to video file')
    ap.add_argument('--title', required=False, default="")
    ap.add_argument('--font', required=False, default=None, help='Path to .ttf font file')
    ap.add_argument('--size', type=int, default=64, help='Title font size')
    ap.add_argument('--output-dir', default='thumbnails', help='Output directory')
    ap.add_argument('--safe-mode', action='store_true', help='Disable text overlays')
    args = ap.parse_args()

    frames = extract_keyframes(args.input, max_frames=80)
    save_thumbnails(frames, Path(args.output_dir), args.title, args.font, args.size, args.safe_mode)
    print(f"Saved thumbnails to {args.output_dir}")


if __name__ == '__main__':
    main()
