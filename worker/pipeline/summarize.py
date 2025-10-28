import math
from typing import List, Dict
from common.config import settings


STOP = set("""
a an the and or but if while with without to from of for in on at by is are was were be been being
it this that those these you we they he she i me my our your their as not no do does did have has had
can could should would will shall may might about over under into out up down than then so because just
also only more most less least very really
""".split())


def score_sentence(text: str) -> float:
    words = [w.lower().strip(".,!?;:\"'()[]{}") for w in text.split()]
    ws = [w for w in words if w and w not in STOP]
    if not ws:
        return 0.0
    tf = {}
    for w in ws:
        tf[w] = tf.get(w, 0) + 1
    score = sum(1 + math.log(t) for t in tf.values())
    score /= math.sqrt(len(ws))
    return score


def heuristic_summarize(transcript: List[Dict]) -> dict:
    """
    Heuristic summarization: extract top sentences, generate tags, suggest chapters.
    Returns: {"summary": str, "tags": [str], "chapters": [{"title": str, "start": float, "end": float}]}
    """
    # Score sentences
    scored = []
    for seg in transcript:
        text = seg.get("text", "")
        if not text:
            continue
        sc = score_sentence(text)
        scored.append((sc, seg))
    
    scored.sort(reverse=True)
    
    # Summary: top 5 sentences
    top_sentences = [seg["text"] for sc, seg in scored[:5]]
    summary = " ".join(top_sentences)
    
    # Tags: top 5 words by frequency
    all_words = []
    for seg in transcript:
        words = [w.lower().strip(".,!?;:\"'()[]{}") for w in seg.get("text", "").split()]
        all_words.extend([w for w in words if w and w not in STOP])
    
    freq = {}
    for w in all_words:
        freq[w] = freq.get(w, 0) + 1
    
    tags = sorted(freq.keys(), key=lambda w: freq[w], reverse=True)[:5]
    
    # Chapters: divide into 3 equal parts
    if not transcript:
        chapters = []
    else:
        duration = transcript[-1]["end"]
        chunk = duration / 3
        chapters = [
            {"title": "Introduction", "start": 0.0, "end": chunk},
            {"title": "Main Content", "start": chunk, "end": 2 * chunk},
            {"title": "Conclusion", "start": 2 * chunk, "end": duration},
        ]
    
    return {
        "summary": summary,
        "tags": tags,
        "chapters": chapters,
    }


def openai_summarize(transcript: List[Dict]) -> dict:
    """
    Use OpenAI API to generate summary, tags, and chapters.
    Requires OPENAI_API_KEY in settings.
    """
    import openai
    openai.api_key = settings.openai_api_key
    
    full_text = " ".join(seg["text"] for seg in transcript)
    
    prompt = f"""Analyze this video transcript and provide:
1. A concise summary (2-3 sentences)
2. 5 keyword tags
3. Suggested chapters with start/end times (format: title, start_seconds, end_seconds)

Transcript:
{full_text[:3000]}

Output as JSON: {{"summary": "...", "tags": ["..."], "chapters": [{{"title": "...", "start": 0, "end": 60}}]}}
"""
    
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    
    import json
    result = json.loads(response.choices[0].message.content)
    return result


def summarize_transcript(transcript: List[Dict]) -> dict:
    """
    Summarize transcript using configured provider (heuristic or openai).
    """
    provider = settings.summarizer_provider or "heuristic"
    
    if provider == "openai" and settings.openai_api_key:
        try:
            return openai_summarize(transcript)
        except Exception as e:
            print(f"OpenAI summarization failed: {e}. Falling back to heuristic.")
            return heuristic_summarize(transcript)
    else:
        return heuristic_summarize(transcript)
