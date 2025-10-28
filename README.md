# AI Video Analysis Pipeline

Production-ready video processing system that generates transcripts, thumbnails, summaries, tags, chapters, and short clips from videos you own.

**Important**: This system is designed to process only videos you own or have explicit permission to process. It does not manipulate views, ads, or metrics.

## Features

- **Transcription**: Whisper-based speech-to-text with timestamps
- **Shot Detection**: OpenCV-based keyframe extraction
- **Thumbnails**: Auto-generated with title overlays (16:9, 4:5, 9:16)
- **Summarization**: LLM or heuristic-based summary, tags, and chapter suggestions
- **Clips**: Automatic 15s/30s/60s highlight clips
- **Storage**: PostgreSQL metadata + S3-compatible object storage
- **API**: FastAPI REST endpoints
- **Worker**: Celery-based async processing
- **CLI**: `process_video` command-line tool

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local CLI)
- FFmpeg (included in Docker images)

### 1. Setup

```bash
# Clone/navigate to repo
cd /Users/munir011/Desktop/youtube

# Copy environment template
cp .env.example .env

# Edit .env if needed (defaults work for local dev)
```

### 2. Start Services

```bash
# Build and start all services
docker-compose up --build

# Services will be available at:
# - API: http://localhost:8000
# - MinIO Console: http://localhost:9001 (user: minio, pass: minio123)
# - PostgreSQL: localhost:5432
```

### 3. Generate Test Video

```bash
# Create sample video for testing
python sample/generate_test_video.py
# Creates sample/test_video.mp4 (10 seconds)
```

### 4. Process a Video (CLI)

```bash
# Make CLI executable
chmod +x process_video

# Install CLI dependencies
pip install requests

# Process video
./process_video --input sample/test_video.mp4 --output-dir ./results

# Results saved to ./results/:
# - transcript.json
# - metadata.json (summary, tags, chapters)
# - thumbnails/ (15 PNGs across 3 aspect ratios)
# - clips/ (MP4 files)
```

## API Usage

### Submit a Job

**Local file upload:**
```bash
curl -X POST http://localhost:8000/jobs \
  -F "source=local" \
  -F "file=@sample/test_video.mp4" \
  -F "owner_email=you@example.com" \
  -F "permissions_proof=I own this video" \
  -F "title=My Test Video"
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "queued"
}
```

### Check Job Status

```bash
curl http://localhost:8000/jobs/{job_id}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "video_id": 1,
  "owner_email": "you@example.com",
  "error": null
}
```

### Get Transcript

```bash
curl http://localhost:8000/videos/{video_id}/transcript
```

**Response:**
```json
{
  "segments": [
    {"start": 0.0, "end": 2.5, "text": "Welcome to this video"},
    {"start": 2.5, "end": 5.0, "text": "Today we'll discuss..."}
  ],
  "full_text": "Welcome to this video Today we'll discuss..."
}
```

### Get Thumbnails

```bash
curl http://localhost:8000/videos/{video_id}/thumbnails
```

**Response:**
```json
{
  "16x9": [
    "http://localhost:9000/video-ai/thumbnails/.../thumb_16x9_1.png",
    "http://localhost:9000/video-ai/thumbnails/.../thumb_16x9_2.png",
    ...
  ],
  "4x5": [...],
  "9x16": [...]
}
```

### Get Full Video Metadata

```bash
curl http://localhost:8000/videos/{video_id}
```

**Response:**
```json
{
  "id": 1,
  "title": "My Test Video",
  "duration": 10.0,
  "fps": 25.0,
  "width": 640,
  "height": 480,
  "summary": "This video covers...",
  "tags": ["tutorial", "video", "processing"],
  "chapters": [
    {"title": "Introduction", "start": 0.0, "end": 3.33},
    {"title": "Main Content", "start": 3.33, "end": 6.66},
    {"title": "Conclusion", "start": 6.66, "end": 10.0}
  ],
  "thumbnails": {...},
  "clips": [
    "http://localhost:9000/video-ai/clips/.../clip_1_15s.mp4",
    "http://localhost:9000/video-ai/clips/.../clip_2_30s.mp4"
  ]
}
```

## Environment Variables

Key variables in `.env`:

```bash
# Database
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/videoai

# Redis/Celery
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1

# S3 (MinIO)
S3_ENDPOINT_URL=http://minio:9000
MINIO_PUBLIC_ENDPOINT=http://localhost:9000
S3_ACCESS_KEY_ID=minio
S3_SECRET_ACCESS_KEY=minio123
S3_BUCKET=video-ai

# Processing
WHISPER_MODEL=tiny  # tiny, base, small, medium, large
SUMMARIZER_PROVIDER=heuristic  # heuristic or openai
OPENAI_API_KEY=  # Optional: for OpenAI summarization

# Security
ALLOW_LOCAL_FILES=true
```

## Testing

### Unit Tests

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run unit tests (skip integration)
pytest -m "not integration"
```

### Integration Test

```bash
# Ensure services are running
docker-compose up -d

# Generate test video
python sample/generate_test_video.py

# Run integration test
pytest -m integration

# Or run all tests
pytest
```

## Architecture

```
┌─────────────┐
│   Client    │
│  (CLI/Web)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌──────────────┐
│  FastAPI    │────▶│  PostgreSQL  │
│     API     │     │  (metadata)  │
└──────┬──────┘     └──────────────┘
       │
       │ (job queue)
       ▼
┌─────────────┐     ┌──────────────┐
│   Celery    │────▶│    MinIO     │
│   Worker    │     │  (S3 media)  │
└──────┬──────┘     └──────────────┘
       │
       ▼
┌─────────────────────────────────┐
│         Pipeline                │
│  ┌───────────────────────────┐  │
│  │ 1. Ingest (download)      │  │
│  │ 2. Transcribe (Whisper)   │  │
│  │ 3. Shot detection         │  │
│  │ 4. Thumbnails             │  │
│  │ 5. Summarize (LLM)        │  │
│  │ 6. Clips (FFmpeg)         │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘
```

## Project Structure

```
.
├── api/                    # FastAPI application
│   ├── app.py
│   ├── routers/
│   │   ├── jobs.py
│   │   └── videos.py
│   └── Dockerfile
├── worker/                 # Celery worker
│   ├── tasks.py
│   ├── pipeline/
│   │   ├── pipeline.py     # Orchestrator
│   │   ├── ingest.py
│   │   ├── transcribe.py
│   │   ├── shots.py
│   │   ├── thumbnails.py
│   │   ├── summarize.py
│   │   └── clips.py
│   └── Dockerfile
├── common/                 # Shared libs
│   ├── config.py
│   ├── db.py
│   ├── models.py
│   ├── s3.py
│   └── celery_app.py
├── tools/                  # Standalone tools
│   ├── thumbnail_gen.py
│   ├── clip_maker.py
│   ├── highlight_select.py
│   └── preview.html
├── youtube_starter/        # YouTube API examples
│   ├── node/
│   └── python/
├── playwright_harness/     # QA test harness
├── tests/                  # Unit & integration tests
├── sample/                 # Test video generator
├── process_video           # CLI tool
├── docker-compose.yml
├── .env.example
└── README.md
```

## Additional Tools

### Thumbnail Generator (Standalone)

```bash
python tools/thumbnail_gen.py \
  --input video.mp4 \
  --title "My Video Title" \
  --output-dir ./thumbs \
  --font /path/to/font.ttf \
  --size 64
```

### Clip Maker (Standalone)

```bash
# Create segments.json with [{"start": 0, "end": 15}, ...]
python tools/clip_maker.py \
  --input video.mp4 \
  --segments segments.json \
  --output-dir ./clips
```

### Highlight Selector

```bash
# From transcript.json
python tools/highlight_select.py \
  --transcript transcript.json \
  --k 3 \
  --output segments.json
```

## YouTube API Starter

See `youtube_starter/README.md` for OAuth setup and scripts to:
- List channel videos
- Fetch analytics metrics
- Export CSV reports

## Playwright QA Harness

See `playwright_harness/README.md` for automated player testing.

## Ethics & Compliance

### Authorized Content Only

- **You must own** or have explicit written permission to process any video.
- The system logs `owner_email` and `permissions_proof` for every job.
- Use `--dry-run` to test without processing.

### No Metric Manipulation

- This system does **NOT**:
  - Simulate viewer behavior
  - Inflate views or watch time
  - Interact with ad systems
  - Rotate IPs to generate fake traffic

### Rate Limiting

- External API calls (if using OpenAI) are cached where possible.
- Respect YouTube API quotas if using YouTube Data API integration.

### Data Privacy

- Processed videos and metadata are stored in your own infrastructure (PostgreSQL + MinIO).
- No data is sent to third parties except optional OpenAI API calls for summarization.

## Troubleshooting

### Worker not processing jobs

```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker
```

### MinIO connection errors

```bash
# Ensure MinIO is running
docker-compose ps minio

# Check bucket exists
docker-compose exec minio mc ls local/video-ai
```

### Transcription fails

```bash
# Check Whisper model is downloaded
# First run downloads model to ~/.cache/huggingface/

# Try smaller model
# Edit .env: WHISPER_MODEL=tiny
```

### Tests fail

```bash
# Generate test video first
python sample/generate_test_video.py

# Ensure services are running for integration tests
docker-compose up -d

# Run with verbose output
pytest -v
```

## Production Deployment

### Security Checklist

- [ ] Change default passwords (PostgreSQL, MinIO)
- [ ] Use strong `S3_SECRET_ACCESS_KEY`
- [ ] Enable HTTPS (reverse proxy with nginx/Caddy)
- [ ] Restrict API access (authentication middleware)
- [ ] Set `ALLOW_LOCAL_FILES=false` if not needed
- [ ] Use managed PostgreSQL and S3 (AWS RDS + S3)
- [ ] Enable Celery result expiration
- [ ] Set up monitoring (Prometheus, Grafana)

### Scaling

- **Horizontal worker scaling**: `docker-compose up --scale worker=4`
- **Larger Whisper models**: Set `WHISPER_MODEL=base` or `medium` (requires more RAM/GPU)
- **GPU acceleration**: Add CUDA support to worker Dockerfile
- **Distributed storage**: Replace MinIO with AWS S3 or GCS

## License

This project is provided as-is for educational and authorized use only.

## Support

For issues or questions:
1. Check logs: `docker-compose logs api worker`
2. Review test output: `pytest -v`
3. Verify environment variables in `.env`

---

**Remember**: Only process videos you own or have permission to process. Do not use this system to manipulate metrics or violate platform policies.
