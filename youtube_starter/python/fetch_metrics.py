import argparse
import csv
from pathlib import Path
from time import sleep
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

BASE = Path(__file__).parent
TOKEN_PATH = BASE / 'token.json'

SCOPES = [
    'https://www.googleapis.com/auth/yt-analytics.readonly',
]


def with_backoff(func, retries=5, base=0.5):
    attempt = 0
    while True:
        try:
            return func()
        except Exception as e:
            status = getattr(getattr(e, 'resp', None), 'status', None)
            if attempt >= retries or status not in (403, 429, 500, 502, 503):
                raise
            wait = min(15.0, base * (2 ** attempt))
            print(f"Rate-limited/server error ({status}). Retry in {wait:.1f}s...")
            sleep(wait)
            attempt += 1


def write_csv(path, rows):
    header = ['date', 'views', 'watchTime', 'impressions', 'clickThroughRate', 'likes']
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([r['date'], r['views'], r['watchTime'], r['impressions'], r['clickThroughRate'], r['likes']])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--videoId', required=True)
    p.add_argument('--start', required=True, help='YYYY-MM-DD')
    p.add_argument('--end', required=True, help='YYYY-MM-DD')
    args = p.parse_args()

    if not TOKEN_PATH.exists():
        raise SystemExit('Missing token.json. Run: python auth.py')

    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    yta = build('youtubeAnalytics', 'v2', credentials=creds)

    metrics = [
        'views',
        'estimatedMinutesWatched',
        'impressions',
        'impressionClickThroughRate',
        'likes',
    ]

    def call():
        return yta.reports().query(
            ids='channel==MINE',
            startDate=args.start,
            endDate=args.end,
            metrics=','.join(metrics),
            dimensions='day',
            filters=f'video=={args.videoId}',
            sort='day'
        ).execute()

    resp = with_backoff(call)
    cols = [c['name'] for c in resp.get('columnHeaders', [])]
    rows = resp.get('rows', [])

    def idx(name):
        try:
            return cols.index(name)
        except ValueError:
            return -1

    out_rows = []
    for r in rows:
        out_rows.append({
            'date': r[idx('day')],
            'views': r[idx('views')] if idx('views') != -1 else 0,
            'watchTime': (r[idx('estimatedMinutesWatched')] if idx('estimatedMinutesWatched') != -1 else 0) * 60,
            'impressions': r[idx('impressions')] if idx('impressions') != -1 else 0,
            'clickThroughRate': r[idx('impressionClickThroughRate')] if idx('impressionClickThroughRate') != -1 else 0,
            'likes': r[idx('likes')] if idx('likes') != -1 else 0,
        })

    out_path = BASE / f'metrics_{args.videoId}.csv'
    write_csv(out_path, out_rows)
    print(f'Wrote {out_path} ({len(out_rows)} rows)')


if __name__ == '__main__':
    main()
