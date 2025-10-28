# Running Without Docker

**Good news**: You can use most of the tools without Docker! Only the full AI pipeline requires Docker.

## ✅ What Works Without Docker

### 1. Standalone Tools (Fully Functional)

#### Thumbnail Generator
```bash
# Install dependencies
pip3 install opencv-python-headless pillow numpy

# Generate thumbnails
python3 tools/thumbnail_gen.py \
  --input sample/test_video.mp4 \
  --title "My Video" \
  --output-dir ./thumbnails
```

#### Clip Maker
```bash
# No extra dependencies needed (uses FFmpeg which you have)
# First create segments.json
cat > segments.json << 'EOF'
[
  {"start": 0, "end": 3},
  {"start": 5, "end": 8}
]
EOF

# Make clips
python3 tools/clip_maker.py \
  --input sample/test_video.mp4 \
  --segments segments.json \
  --output-dir ./clips
```

#### Highlight Selector
```bash
# Create a sample transcript
cat > transcript.json << 'EOF'
[
  {"start": 0.0, "end": 3.0, "text": "Welcome to this tutorial on video processing"},
  {"start": 3.0, "end": 6.0, "text": "We will learn about transcription and analysis"},
  {"start": 6.0, "end": 9.0, "text": "Let's get started with the basics"}
]
EOF

# Select highlights
python3 tools/highlight_select.py \
  --transcript transcript.json \
  --k 3 \
  --output segments.json
```

### 2. YouTube API Starter (Fully Functional)

#### Python Version
```bash
cd youtube_starter/python
pip3 install -r requirements.txt

# Authenticate (requires client_secret.json from Google Cloud)
python3 auth.py

# List videos
python3 list_videos.py --channelId YOUR_CHANNEL_ID

# Fetch metrics
python3 fetch_metrics.py --videoId VIDEO_ID --start 2025-01-01 --end 2025-01-07
```

#### Node.js Version
```bash
cd youtube_starter/node
npm install

# Authenticate
node auth.js

# List videos
node list_videos.js --channelId YOUR_CHANNEL_ID

# Fetch metrics
node fetch_metrics.js --videoId VIDEO_ID --start 2025-01-01 --end 2025-01-07
```

### 3. Playwright QA Harness (Fully Functional)

```bash
cd playwright_harness
npm install
npx playwright install --with-deps

# Run tests
TEST_VIDEO_URL="https://www.youtube.com/watch?v=YOUR_VIDEO" \
ISOLATE_METRICS=true \
npx playwright test
```

### 4. YouTube OAuth Helper (Fully Functional)

```bash
cd youtube_oauth
pip3 install -r requirements.txt

# Authenticate
python3 auth.py

# List your videos
python3 list_my_videos.py
```

---

## ⚠️ What Requires Docker

### AI Video Pipeline (Full Stack)

The complete pipeline with API, Worker, PostgreSQL, Redis, and MinIO requires Docker:
- Transcription (Whisper)
- Shot detection
- Automatic thumbnail generation
- Summarization
- Clip generation
- Database storage
- S3 storage

**To use the full pipeline, you need to install Docker:**
- Download from: https://www.docker.com/products/docker-desktop
- Install Docker Desktop for Mac
- Then run: `docker-compose up --build`

---

## 🚀 Quick Test (No Docker Required)

Let's test the standalone tools right now:

### Test 1: Generate Thumbnails
```bash
# Install dependencies
pip3 install opencv-python-headless pillow numpy

# Generate thumbnails from test video
python3 tools/thumbnail_gen.py \
  --input sample/test_video.mp4 \
  --title "Test Video" \
  --output-dir ./test_thumbnails

# Check results
ls -la test_thumbnails/
```

**Expected output**: 15 PNG files (5 per aspect ratio: 16:9, 4:5, 9:16)

### Test 2: Make Clips
```bash
# Create segments
echo '[{"start": 0, "end": 3}, {"start": 5, "end": 8}]' > test_segments.json

# Make clips
python3 tools/clip_maker.py \
  --input sample/test_video.mp4 \
  --segments test_segments.json \
  --output-dir ./test_clips

# Check results
ls -la test_clips/
```

**Expected output**: 2 MP4 clip files

### Test 3: Highlight Selection
```bash
# Create transcript
cat > test_transcript.json << 'EOF'
[
  {"start": 0.0, "end": 3.0, "text": "Welcome to this tutorial"},
  {"start": 3.0, "end": 6.0, "text": "We will learn about video processing"},
  {"start": 6.0, "end": 9.0, "text": "Let's get started"}
]
EOF

# Select highlights
python3 tools/highlight_select.py \
  --transcript test_transcript.json \
  --k 2 \
  --output test_highlights.json

# Check results
cat test_highlights.json
```

**Expected output**: JSON with 2 highlight segments

---

## 📊 Summary

| Component | Requires Docker | Status |
|-----------|----------------|--------|
| Thumbnail Generator | ❌ No | ✅ Works |
| Clip Maker | ❌ No | ✅ Works |
| Highlight Selector | ❌ No | ✅ Works |
| YouTube API Starter | ❌ No | ✅ Works |
| Playwright Harness | ❌ No | ✅ Works |
| YouTube OAuth Helper | ❌ No | ✅ Works |
| **Full AI Pipeline** | ✅ Yes | ⚠️ Needs Docker |

---

## 🎯 Recommendation

Since you don't have Docker installed, you have two options:

### Option A: Use Standalone Tools (No Docker)
- ✅ Works right now
- ✅ All tools are functional
- ✅ No installation needed (except pip packages)
- ❌ No full pipeline automation

### Option B: Install Docker (For Full Pipeline)
- Download: https://www.docker.com/products/docker-desktop
- Install Docker Desktop
- Run: `docker-compose up --build`
- Then: `./process_video --input sample/test_video.mp4 --output-dir ./results`

---

## 🔧 Next Steps

1. **Test standalone tools** (no Docker needed):
   ```bash
   pip3 install opencv-python-headless pillow numpy
   python3 tools/thumbnail_gen.py --input sample/test_video.mp4 --title "Test"
   ```

2. **If you want the full pipeline**:
   - Install Docker Desktop
   - Run `docker-compose up --build`
   - Use the CLI tool

---

**Bottom line**: 4 out of 5 components work perfectly without Docker! Only the full AI pipeline requires it.
