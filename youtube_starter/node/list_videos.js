import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import minimist from 'minimist';
import {google} from 'googleapis';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const TOKEN_PATH = path.join(__dirname, 'token.json');
const CREDENTIALS_PATH = path.join(__dirname, 'client_secret.json');

function readJSON(p) { return JSON.parse(fs.readFileSync(p, 'utf8')); }

async function withBackoff(fn, {retries=5, base=500}={}) {
  let attempt = 0;
  while (true) {
    try { return await fn(); } 
    catch (e) {
      const status = e?.response?.status || e?.code;
      if (attempt >= retries || ![403, 429, 500, 502, 503].includes(status)) throw e;
      const wait = Math.min(10000, base * Math.pow(2, attempt));
      console.warn(`Rate-limited or server error (${status}). Retry in ${wait}ms...`);
      await new Promise(r => setTimeout(r, wait));
      attempt++;
    }
  }
}

async function main() {
  const argv = minimist(process.argv.slice(2));
  const channelId = argv.channelId || argv.c;
  if (!channelId) {
    console.error('Usage: node list_videos.js --channelId UCxxxxxxxx');
    process.exit(1);
  }

  const creds = readJSON(CREDENTIALS_PATH).installed || readJSON(CREDENTIALS_PATH).web;
  const tokens = readJSON(TOKEN_PATH);

  const {client_secret, client_id, redirect_uris} = creds;
  const oAuth2Client = new google.auth.OAuth2(
    client_id, client_secret, (redirect_uris && redirect_uris[0]) || 'http://localhost'
  );
  oAuth2Client.setCredentials(tokens);

  const youtube = google.youtube({version: 'v3', auth: oAuth2Client});

  let pageToken = undefined;
  const results = [];
  do {
    const resp = await withBackoff(() => youtube.search.list({
      part: ['snippet'],
      channelId,
      maxResults: 50,
      order: 'date',
      type: ['video'],
      pageToken,
    }));

    for (const item of resp.data.items || []) {
      results.push({
        id: item.id.videoId,
        title: item.snippet.title,
        publishDate: item.snippet.publishedAt,
      });
    }
    pageToken = resp.data.nextPageToken;
  } while (pageToken);

  for (const v of results) {
    console.log(`${v.id},${JSON.stringify(v.title)},${v.publishDate}`);
  }
}

main().catch(e => { console.error(e); process.exit(1); });
