import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import {google} from 'googleapis';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SCOPES = [
  'https://www.googleapis.com/auth/youtube.readonly',
  'https://www.googleapis.com/auth/yt-analytics.readonly',
];
const TOKEN_PATH = path.join(__dirname, 'token.json');
const CREDENTIALS_PATH = path.join(__dirname, 'client_secret.json');

async function authorize() {
  const content = fs.readFileSync(CREDENTIALS_PATH, 'utf-8');
  const credentials = JSON.parse(content).installed || JSON.parse(content).web;
  const {client_secret, client_id, redirect_uris} = credentials;
  const oAuth2Client = new google.auth.OAuth2(
    client_id,
    client_secret,
    (redirect_uris && redirect_uris.length ? redirect_uris[0] : 'http://localhost')
  );

  const authUrl = oAuth2Client.generateAuthUrl({
    access_type: 'offline',
    scope: SCOPES,
    prompt: 'consent'
  });
  console.log('Authorize this app by visiting this url:', authUrl);
  console.log('\nPaste the code here and press Enter:');

  process.stdin.resume();
  process.stdin.setEncoding('utf8');
  const code = await new Promise((resolve) => {
    process.stdin.on('data', (data) => resolve(data.trim()));
  });

  const {tokens} = await oAuth2Client.getToken(code);
  fs.writeFileSync(TOKEN_PATH, JSON.stringify(tokens, null, 2));
  console.log('Token stored to', TOKEN_PATH);
}

authorize().catch((e) => {
  console.error(e);
  process.exit(1);
});
