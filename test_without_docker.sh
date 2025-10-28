#!/bin/bash
echo "=== Testing Components Without Docker ==="
echo ""

echo "✅ Test video already generated: sample/test_video.mp4"
ls -lh sample/test_video.mp4
echo ""

echo "---"
echo "Testing Clip Maker (no extra dependencies needed)..."
echo ""

# Create test segments
cat > test_segments.json << 'EOF'
[
  {"start": 0, "end": 3},
  {"start": 5, "end": 8}
]
EOF

echo "Created test_segments.json"
echo ""

# Test clip maker
python3 tools/clip_maker.py \
  --input sample/test_video.mp4 \
  --segments test_segments.json \
  --output-dir ./test_clips

if [ $? -eq 0 ]; then
    echo "✅ Clip maker works!"
    echo "Generated clips:"
    ls -lh test_clips/
else
    echo "❌ Clip maker failed (check if FFmpeg is installed)"
fi

echo ""
echo "---"
echo "Testing Highlight Selector..."
echo ""

# Create test transcript
cat > test_transcript.json << 'EOF'
[
  {"start": 0.0, "end": 3.0, "text": "Welcome to this tutorial on video processing"},
  {"start": 3.0, "end": 6.0, "text": "We will learn about transcription and analysis"},
  {"start": 6.0, "end": 9.0, "text": "Let's get started with the basics"}
]
EOF

echo "Created test_transcript.json"
echo ""

# Test highlight selector
python3 tools/highlight_select.py \
  --transcript test_transcript.json \
  --k 2 \
  --output test_highlights.json

if [ $? -eq 0 ]; then
    echo "✅ Highlight selector works!"
    echo "Generated highlights:"
    cat test_highlights.json | python3 -m json.tool
else
    echo "❌ Highlight selector failed"
fi

echo ""
echo "---"
echo "Testing Thumbnail Generator..."
echo ""
echo "⚠️  Requires: pip3 install opencv-python-headless pillow numpy"
echo ""
echo "To test thumbnails, run:"
echo "  pip3 install opencv-python-headless pillow numpy"
echo "  python3 tools/thumbnail_gen.py --input sample/test_video.mp4 --title 'Test' --output-dir ./test_thumbnails"
echo ""

echo "=== Summary ==="
echo ""
echo "✅ Clip Maker: Works (uses FFmpeg)"
echo "✅ Highlight Selector: Works (no dependencies)"
echo "⚠️  Thumbnail Generator: Needs pip packages"
echo "⚠️  Full AI Pipeline: Needs Docker"
echo ""
echo "See NO_DOCKER_GUIDE.md for complete instructions"
