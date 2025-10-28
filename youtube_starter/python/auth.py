import json
import os
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials

SCOPES = [
    'https://www.googleapis.com/auth/youtube.readonly',
    'https://www.googleapis.com/auth/yt-analytics.readonly',
]

BASE = Path(__file__).parent
CLIENT_SECRET = BASE / 'client_secret.json'
TOKEN_PATH = BASE / 'token.json'

def main():
    if not CLIENT_SECRET.exists():
        raise SystemExit('Missing client_secret.json in python/ directory')

    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
    creds = flow.run_local_server(port=0, prompt='consent')

    with open(TOKEN_PATH, 'w') as f:
        f.write(creds.to_json())
    print(f'Token stored to {TOKEN_PATH}')

if __name__ == '__main__':
    main()
