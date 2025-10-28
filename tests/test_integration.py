import pytest
import requests
import time
import os


API_BASE = os.getenv("API_BASE", "http://localhost:8000")


@pytest.mark.integration
def test_full_pipeline(test_video_path):
    """Integration test: submit job, poll, verify outputs."""
    if not test_video_path.exists():
        pytest.skip("Test video not found. Run sample/generate_test_video.py")
    
    # Submit job
    with open(test_video_path, "rb") as f:
        files = {"file": (test_video_path.name, f, "video/mp4")}
        data = {
            "source": "local",
            "owner_email": "test@example.com",
            "permissions_proof": "integration test",
            "title": "Integration Test Video",
            "dry_run": "false",
        }
        resp = requests.post(f"{API_BASE}/jobs", data=data, files=files)
    
    assert resp.status_code == 200
    job_id = resp.json()["id"]
    
    # Poll for completion (max 5 minutes)
    timeout = 300
    start = time.time()
    while time.time() - start < timeout:
        resp = requests.get(f"{API_BASE}/jobs/{job_id}")
        assert resp.status_code == 200
        job = resp.json()
        
        if job["status"] == "completed":
            video_id = job["video_id"]
            assert video_id is not None
            
            # Verify transcript
            resp = requests.get(f"{API_BASE}/videos/{video_id}/transcript")
            assert resp.status_code == 200
            transcript = resp.json()
            assert "segments" in transcript or "full_text" in transcript
            
            # Verify thumbnails
            resp = requests.get(f"{API_BASE}/videos/{video_id}/thumbnails")
            assert resp.status_code == 200
            thumbnails = resp.json()
            assert len(thumbnails) > 0
            
            # Verify metadata
            resp = requests.get(f"{API_BASE}/videos/{video_id}")
            assert resp.status_code == 200
            video = resp.json()
            assert video["summary"] is not None
            assert video["tags"] is not None
            assert video["chapters"] is not None
            
            return
        
        elif job["status"] == "failed":
            pytest.fail(f"Job failed: {job.get('error')}")
        
        time.sleep(5)
    
    pytest.fail("Timeout waiting for job completion")
