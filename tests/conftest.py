import pytest
import os
from pathlib import Path

# Set test environment
os.environ["ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"
os.environ["CELERY_BROKER_URL"] = "redis://localhost:6379/15"
os.environ["CELERY_RESULT_BACKEND"] = "redis://localhost:6379/15"
os.environ["S3_ENDPOINT_URL"] = "http://localhost:9000"
os.environ["S3_BUCKET"] = "test-bucket"
os.environ["WHISPER_MODEL"] = "tiny"
os.environ["SUMMARIZER_PROVIDER"] = "heuristic"


@pytest.fixture(scope="session")
def test_video_path():
    """Path to test video."""
    return Path(__file__).parent.parent / "sample" / "test_video.mp4"
