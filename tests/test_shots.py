import pytest
from worker.pipeline.shots import detect_shots_and_keyframes


def test_detect_shots(test_video_path):
    """Test shot detection and keyframe extraction."""
    if not test_video_path.exists():
        pytest.skip("Test video not found")
    
    keyframes = detect_shots_and_keyframes(str(test_video_path), threshold=0.3, max_keyframes=20)
    
    assert isinstance(keyframes, list)
    assert len(keyframes) > 0
    
    for ts, frame in keyframes:
        assert isinstance(ts, float)
        assert ts >= 0.0
        assert frame.shape[2] == 3  # BGR
