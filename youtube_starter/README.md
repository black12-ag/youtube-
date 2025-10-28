# YouTube Data & Analytics API Starter (Node.js + Python)

This starter authenticates with YouTube Data API v3 and YouTube Analytics API, lists channel videos, fetches per-video metrics for a date range, and exports CSV reports.

- OAuth scopes:
  - https://www.googleapis.com/auth/youtube.readonly
  - https://www.googleapis.com/auth/yt-analytics.readonly

- Scripts:
  - Node.js: `node list_videos.js --channelId <UC...>`; `node fetch_metrics.js --videoId <id> --start YYYY-MM-DD --end YYYY-MM-DD`
  - Python: `python list_videos.py --channelId <UC...>`; `python fetch_metrics.py --videoId <id> --start YYYY-MM-DD --end YYYY-MM-DD`

- Tokens stored locally as `token.json`. Use offline access tokens only for your own accounts and store securely.

## 1) Google Cloud OAuth Setup

1. Go to Google Cloud Console → APIs & Services → Credentials.
2. Create OAuth client ID:
   - Application type: Desktop app
   - Download JSON as `client_secret.json` and place it in `youtube_starter/node/` and/or `youtube_starter/python/`.
3. Enable APIs:
   - YouTube Data API v3
   - YouTube Analytics API

## 2) Node.js

In `youtube_starter/node/`:

- Install:
```bash
npm install
```

- Authenticate (first run launches browser):
```bash
node auth.js
```

- List videos for a channel you own:
```bash
node list_videos.js --channelId UCxxxxxxxx
```

- Fetch metrics for a video and export CSV:
```bash
node fetch_metrics.js --videoId VIDEO_ID --start 2025-01-01 --end 2025-01-07
```
Outputs: `metrics_VIDEO_ID.csv` with columns: date, views, watchTime, impressions, clickThroughRate, likes.

## 3) Python

In `youtube_starter/python/` (create a venv recommended):

- Install:
```bash
pip install -r requirements.txt
```

- Authenticate (first run launches browser):
```bash
python auth.py
```

- List videos for a channel you own:
```bash
python list_videos.py --channelId UCxxxxxxxx
```

- Fetch metrics for a video and export CSV:
```bash
python fetch_metrics.py --videoId VIDEO_ID --start 2025-01-01 --end 2025-01-07
```
Outputs: `metrics_VIDEO_ID.csv` as above.

## Error handling and rate limits
- Both Node and Python scripts implement exponential backoff on 403/429/5xx.
- Respect quota usage, use read-only scopes, and only access your own channels.

## CSV sample
A sample CSV for a short date range will look like:
```csv
date,views,watchTime,impressions,clickThroughRate,likes
2025-01-01,123,456.0,789,0.045,10
```

## Manual test instructions
- After `auth`, run `list_videos` and confirm it prints at least one owned video.
- Run `fetch_metrics` for one of your video IDs and confirm the CSV has daily rows between start and end.

## Quotas
- Listing videos and analytics queries consume separate quotas. Avoid tight loops; prefer batched or date-ranged queries. Cache results where practical.
