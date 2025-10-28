# YouTube OAuth Helper (Optional)

Helper scripts to authenticate with YouTube Data API and list videos from your channel.

## Setup

1. **Create OAuth credentials** in Google Cloud Console:
   - Go to APIs & Services → Credentials
   - Create OAuth 2.0 Client ID (Desktop app)
   - Download as `client_secret.json`
   - Place in this directory

2. **Enable YouTube Data API v3** in your Google Cloud project

## Usage

### Python

```bash
cd youtube_oauth
pip install google-auth google-auth-oauthlib google-api-python-client

# Authenticate (opens browser)
python auth.py

# List your channel videos
python list_my_videos.py
```

### Required Scopes

- `https://www.googleapis.com/auth/youtube.readonly` - Read channel data
- `https://www.googleapis.com/auth/youtube.upload` - (Optional) Upload videos

## Integration with Pipeline

To process videos from your YouTube channel:

1. Use `list_my_videos.py` to get video IDs
2. Submit jobs via API with `source=youtube` and video URL
3. Ensure proper permissions proof is logged

## Security

- Store `client_secret.json` and `token.json` securely
- Never commit credentials to version control
- Use read-only scopes unless upload is required
