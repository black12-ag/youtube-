import pytest
from worker.pipeline.summarize import heuristic_summarize, score_sentence


def test_score_sentence():
    """Test sentence scoring."""
    score1 = score_sentence("This is a very important sentence about machine learning.")
    score2 = score_sentence("The the the and or but.")
    
    assert score1 > 0
    assert score2 >= 0
    assert score1 > score2


def test_heuristic_summarize():
    """Test heuristic summarization."""
    transcript = [
        {"start": 0.0, "end": 3.0, "text": "Welcome to this tutorial on video processing."},
        {"start": 3.0, "end": 6.0, "text": "We will learn about transcription and analysis."},
        {"start": 6.0, "end": 9.0, "text": "Let's get started with the basics."},
    ]
    
    result = heuristic_summarize(transcript)
    
    assert "summary" in result
    assert "tags" in result
    assert "chapters" in result
    
    assert isinstance(result["summary"], str)
    assert len(result["summary"]) > 0
    
    assert isinstance(result["tags"], list)
    assert len(result["tags"]) > 0
    
    assert isinstance(result["chapters"], list)
    assert len(result["chapters"]) > 0
    
    for chapter in result["chapters"]:
        assert "title" in chapter
        assert "start" in chapter
        assert "end" in chapter
