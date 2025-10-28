#!/bin/bash
set -e

echo "=== AI Video Analysis Pipeline - Quick Start ==="
echo ""

# Check prerequisites
if ! command -v docker &> /dev/null; then
    echo "Error: Docker not found. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Error: docker-compose not found. Please install docker-compose first."
    exit 1
fi

# Setup environment
if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "✓ .env created"
fi

# Generate test video
if [ ! -f sample/test_video.mp4 ]; then
    echo ""
    echo "Generating test video..."
    python3 sample/generate_test_video.py
    echo "✓ Test video created"
fi

# Start services
echo ""
echo "Starting Docker services..."
docker-compose up -d --build

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Check API health
echo ""
echo "Checking API..."
if curl -s http://localhost:8000/jobs > /dev/null 2>&1; then
    echo "✓ API is running"
else
    echo "⚠ API not responding yet. Check logs: docker-compose logs api"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services running:"
echo "  - API:           http://localhost:8000"
echo "  - MinIO Console: http://localhost:9001 (user: minio, pass: minio123)"
echo ""
echo "Next steps:"
echo "  1. Make CLI executable:  chmod +x process_video"
echo "  2. Process test video:   ./process_video --input sample/test_video.mp4 --output-dir ./results"
echo "  3. View logs:            docker-compose logs -f"
echo "  4. Run tests:            pytest"
echo ""
echo "To stop services:          docker-compose down"
echo ""
