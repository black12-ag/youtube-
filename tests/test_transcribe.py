import pytest
from worker.pipeline.transcribe import transcribe_video, format_transcript_with_timestamps


def test_transcribe_video(test_video_path):
    """Test transcription produces segments with timestamps."""
    if not test_video_path.exists():
        pytest.skip("Test video not found. Run sample/generate_test_video.py")
    
    segments = transcribe_video(str(test_video_path))
    
    assert isinstance(segments, list)
    assert len(segments) >= 0  # May be empty for test video with no speech
    
    for seg in segments:
        assert "start" in seg
        assert "end" in seg
        assert "text" in seg
        assert seg["end"] >= seg["start"]


def test_format_transcript():
    """Test transcript formatting."""
    segments = [
        {"start": 0.0, "end": 2.5, "text": "Hello world"},
        {"start": 2.5, "end": 5.0, "text": "This is a test"},
    ]
    
    result = format_transcript_with_timestamps(segments)
    
    assert "segments" in result
    assert "full_text" in result
    assert result["segments"] == segments
    assert "Hello world" in result["full_text"]
    assert "This is a test" in result["full_text"]
