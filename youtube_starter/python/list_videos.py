import argparse
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from time import sleep

BASE = Path(__file__).parent
TOKEN_PATH = BASE / 'token.json'
CLIENT_SECRET = BASE / 'client_secret.json'

SCOPES = [
    'https://www.googleapis.com/auth/youtube.readonly',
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
            wait = min(10.0, base * (2 ** attempt))
            print(f"Rate-limited/server error ({status}). Retry in {wait:.1f}s...")
            sleep(wait)
            attempt += 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--channelId', required=True)
    args = p.parse_args()

    if not TOKEN_PATH.exists():
        raise SystemExit('Missing token.json. Run: python auth.py')

    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    yt = build('youtube', 'v3', credentials=creds)

    page_token = None
    results = []
    while True:
        def call():
            return yt.search().list(
                part='snippet', channelId=args.channelId, maxResults=50,
                order='date', type='video', pageToken=page_token
            ).execute()
        resp = with_backoff(call)
        for item in resp.get('items', []):
            vid = item['id']['videoId']
            title = item['snippet']['title']
            published = item['snippet']['publishedAt']
            results.append((vid, title, published))
        page_token = resp.get('nextPageToken')
        if not page_token:
            break

    for vid, title, published in results:
        print(f"{vid},{json.dumps(title)},{published}")


if __name__ == '__main__':
    main()
