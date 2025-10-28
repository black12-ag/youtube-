import argparse
import json
import os
from pathlib import Path
import subprocess
from typing import List, Dict


def run_ffmpeg(input_path: str, start: float, end: float, out_path: str) -> None:
    duration = max(0.1, end - start)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)
    cmd = [
        'ffmpeg', '-y',
        '-ss', f'{start:.3f}',
        '-i', input_path,
        '-t', f'{duration:.3f}',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23',
        '-c:a', 'aac', '-b:a', '128k',
        '-movflags', '+faststart',
        out_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def normalize_segments(segments: List[Dict], allowed_lengths=(15, 30, 60)) -> List[Dict]:
    norm = []
    for seg in segments:
        s = float(seg['start'])
        e = float(seg['end'])
        dur = max(0.1, e - s)
        # snap duration to closest allowed length (but not exceeding available)
        target = min(allowed_lengths, key=lambda L: abs(L - dur))
        if dur < target:
            e = s + target
        elif dur > target:
            e = s + target
        norm.append({'start': s, 'end': e, 'target': target})
    return norm


def main():
    ap = argparse.ArgumentParser(description='Clip maker using FFmpeg')
    ap.add_argument('--input', required=True, help='Path to video file')
    ap.add_argument('--segments', required=True, help='JSON file with list of {start,end}')
    ap.add_argument('--output-dir', default='clips', help='Output directory for clips')
    args = ap.parse_args()

    with open(args.segments, 'r') as f:
        segments = json.load(f)
    if not isinstance(segments, list):
        raise SystemExit('segments JSON must be a list of {start,end}')

    segs = normalize_segments(segments)

    base = Path(args.output_dir)
    base.mkdir(parents=True, exist_ok=True)

    outputs = []
    for i, seg in enumerate(segs, start=1):
        out = base / f'clip_{i}_{int(seg["target"])}s.mp4'
        run_ffmpeg(args.input, seg['start'], seg['end'], str(out))
        outputs.append(str(out))
        print(f'Wrote {out}')

    print(json.dumps({'clips': outputs}, indent=2))


if __name__ == '__main__':
    main()
