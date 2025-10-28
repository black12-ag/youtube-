#!/usr/bin/env python3
"""
Generate a small test video with audio for integration testing.
Requires ffmpeg.
"""
import subprocess
import sys
from pathlib import Path

OUTPUT = Path(__file__).parent / "test_video.mp4"


def main():
    # Generate 10-second video with color bars and sine wave audio
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "testsrc=duration=10:size=640x480:rate=25",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=10",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
        "-c:a", "aac", "-b:a", "64k",
        "-pix_fmt", "yuv420p",
        str(OUTPUT)
    ]
    
    print(f"Generating test video: {OUTPUT}")
    subprocess.run(cmd, check=True)
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
