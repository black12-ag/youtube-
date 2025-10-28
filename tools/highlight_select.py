import argparse
import json
import math
import os
from pathlib import Path
from typing import List, Dict, Tuple

# Simple stopwords list for scoring
STOP = set("""
a an the and or but if while with without to from of for in on at by is are was were be been being it this that those these you we they he she i me my our your their as not no do does did have has had can could should would will shall may might about over under into out up down than then so because just also only more most less least very really
are's it's don't can't won't shouldn't couldn't wouldn't i'm you're we're they're i've you've we've they've
""".split())


def words(text: str) -> List[str]:
    return [w.lower().strip(".,!?;:\"'()[]{}") for w in text.split()]


def score_sentence(text: str) -> float:
    ws = [w for w in words(text) if w and w not in STOP]
    if not ws:
        return 0.0
    # tf scoring with length normalization
    tf = {}
    for w in ws:
        tf[w] = tf.get(w, 0) + 1
    score = sum(1 + math.log(t) for t in tf.values())
    score /= math.sqrt(len(ws))
    return score


def select_top_segments(transcript: List[Dict], k: int = 3, target_lengths=(15, 30, 60)) -> List[Dict]:
    # transcript: list of {start, end, text}
    items: List[Tuple[float, Dict]] = []
    for seg in transcript:
        s = float(seg.get('start', 0))
        e = float(seg.get('end', s))
        txt = seg.get('text', '') or ''
        sc = score_sentence(txt)
        items.append((sc, {'start': s, 'end': e, 'text': txt}))
    items.sort(key=lambda x: x[0], reverse=True)

    top = []
    used = []
    for sc, seg in items:
        if len(top) >= k:
            break
        # skip segments overlapping previously chosen
        if any(not (seg['end'] <= u['start'] or seg['start'] >= u['end']) for u in used):
            continue
        # expand to nearest target length centered on sentence
        mid = (seg['start'] + seg['end']) / 2
        target = target_lengths[min(len(top), len(target_lengths)-1)]
        start = max(0.0, mid - target / 2)
        end = start + target
        sel = {'start': start, 'end': end, 'score': sc, 'text': seg['text'], 'target': target}
        top.append(sel)
        used.append({'start': start, 'end': end})
    return top


def main():
    ap = argparse.ArgumentParser(description='Select highlight segments from transcript')
    ap.add_argument('--transcript', required=True, help='Path to transcript JSON: list of {start,end,text}')
    ap.add_argument('--k', type=int, default=3, help='Number of highlights')
    ap.add_argument('--output', default='segments.json', help='Output JSON path')
    args = ap.parse_args()

    with open(args.transcript, 'r') as f:
        transcript = json.load(f)
    if not isinstance(transcript, list):
        raise SystemExit('transcript must be a list of {start,end,text}')

    segments = select_top_segments(transcript, k=args.k)
    with open(args.output, 'w') as f:
        json.dump(segments, f, indent=2)
    print(f'Wrote {args.output} ({len(segments)} segments)')


if __name__ == '__main__':
    main()
