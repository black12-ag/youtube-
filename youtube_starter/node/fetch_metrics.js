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
      const wait = Math.min(15000, base * Math.pow(2, attempt));
      console.warn(`Rate-limited/server error (${status}). Retry in ${wait}ms...`);
      await new Promise(r => setTimeout(r, wait));
      attempt++;
    }
  }
}

function writeCSV(filePath, rows) {
  const header = 'date,views,watchTime,impressions,clickThroughRate,likes\n';
  const lines = rows.map(r => [r.date, r.views, r.watchTime, r.impressions, r.clickThroughRate, r.likes].join(','));
  fs.writeFileSync(filePath, header + lines.join('\n'));
}

async function main() {
  const argv = minimist(process.argv.slice(2));
  const videoId = argv.videoId || argv.v;
  const start = argv.start;
  const end = argv.end;
  if (!videoId || !start || !end) {
    console.error('Usage: node fetch_metrics.js --videoId <id> --start YYYY-MM-DD --end YYYY-MM-DD');
    process.exit(1);
  }

  const credsAll = readJSON(CREDENTIALS_PATH);
  const creds = credsAll.installed || credsAll.web;
  const tokens = readJSON(TOKEN_PATH);

  const {client_secret, client_id, redirect_uris} = creds;
  const oAuth2Client = new google.auth.OAuth2(
    client_id, client_secret, (redirect_uris && redirect_uris[0]) || 'http://localhost'
  );
  oAuth2Client.setCredentials(tokens);

  const ytAnalytics = google.youtubeAnalytics({version: 'v2', auth: oAuth2Client});

  // Query daily metrics for a given video.
  const metrics = [
    'views',
    'estimatedMinutesWatched',
    'impressions',
    'impressionClickThroughRate',
    'likes'
  ];

  const params = {
    ids: 'channel==MINE',
    startDate: start,
    endDate: end,
    metrics: metrics.join(','),
    dimensions: 'day',
    filters: `video==${videoId}`,
    sort: 'day'
  };

  const resp = await withBackoff(() => ytAnalytics.reports.query(params));
  const cols = resp.data.columnHeaders?.map(c => c.name) || [];
  const rows = resp.data.rows || [];

  const idx = (name) => cols.indexOf(name);
  const out = rows.map(r => ({
    date: r[idx('day')],
    views: r[idx('views')] ?? 0,
    watchTime: (r[idx('estimatedMinutesWatched')] ?? 0) * 60, // seconds
    impressions: r[idx('impressions')] ?? 0,
    clickThroughRate: r[idx('impressionClickThroughRate')] ?? 0,
    likes: r[idx('likes')] ?? 0
  }));

  const outPath = path.join(__dirname, `metrics_${videoId}.csv`);
  writeCSV(outPath, out);
  console.log(`Wrote ${outPath} (${out.length} rows)`);
}

main().catch(e => { console.error(e?.response?.data || e); process.exit(1); });
