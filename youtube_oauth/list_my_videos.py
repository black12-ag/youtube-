#!/usr/bin/env python3
"""
List videos from your YouTube channel.
"""
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

BASE = Path(__file__).parent
TOKEN_PATH = BASE / 'token.json'

SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']


def main():
    if not TOKEN_PATH.exists():
        raise SystemExit('Missing token.json. Run: python auth.py')
    
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    youtube = build('youtube', 'v3', credentials=creds)
    
    # Get my channel
    channels_response = youtube.channels().list(
        part='contentDetails',
        mine=True
    ).execute()
    
    if not channels_response.get('items'):
        raise SystemExit('No channel found for authenticated user')
    
    uploads_playlist_id = channels_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    
    print(f'Uploads playlist: {uploads_playlist_id}\n')
    
    # List videos
    page_token = None
    count = 0
    
    while True:
        playlist_response = youtube.playlistItems().list(
            part='snippet',
            playlistId=uploads_playlist_id,
            maxResults=50,
            pageToken=page_token
        ).execute()
        
        for item in playlist_response.get('items', []):
            video_id = item['snippet']['resourceId']['videoId']
            title = item['snippet']['title']
            published = item['snippet']['publishedAt']
            print(f'{video_id}\t{title}\t{published}')
            count += 1
        
        page_token = playlist_response.get('nextPageToken')
        if not page_token:
            break
    
    print(f'\nTotal videos: {count}')


if __name__ == '__main__':
    main()
