# YouTube Legal QA / Playback Test Harness (Playwright)

Automated tests for YouTube player behavior. Runs on desktop and mobile viewports with optional headless/headed mode, retries, HTML report, and screenshots on failure.

- Use only with QA test accounts and unlisted/owned videos.
- Do not attempt to alter or drive real metrics. Set `ISOLATE_METRICS=true`.
- Supports cookie-based auth injection or username/password flows if needed.

## Setup

```bash
cd playwright_harness
npm install
# Install browsers once if needed
npx playwright install --with-deps
```

## Environment variables
- `TEST_VIDEO_URL` (required): URL to your QA video (unlisted and owned by you)
- `DRY_RUN` (default false): if true, only validates player presence; skips playback
- `ISOLATE_METRICS` (default true): runs incognito and avoids persistent sessions
- `COOKIE_JSON` (optional): path to exported cookies JSON for auth (domain must match youtube.com)
- `HEADED` (default false): set `HEADED=true` to run headed
- `DELAY_BETWEEN_STEPS_MS` (default 500): delay between UI interactions

Example:
```bash
TEST_VIDEO_URL="https://www.youtube.com/watch?v=YOUR_UNLISTED_VIDEO" \
ISOLATE_METRICS=true DRY_RUN=false HEADED=false \
npx playwright test
```

Headed:
```bash
HEADED=true npx playwright test --project=chromium-desktop
```

Show last report:
```bash
npm run report
```

## What the tests cover
- Load page and assert player visible
- Play for ~5 seconds, then pause (skipped when `DRY_RUN=true`)
- Toggle captions and open quality menu (if present)
- Fullscreen enter/exit
- Seek to 10%/50%/90% and verify current time

## Reports & screenshots
- HTML report written to `reports/html`
- Screenshots on failure saved to `reports/screenshots`

## CI (GitHub Actions)
A workflow is provided at `.github/workflows/playwright.yml` to run nightly on a test video.

Set repository secrets:
- `TEST_VIDEO_URL`
- optionally `COOKIE_JSON_BASE64` to inject cookies (base64-encoded content of cookie JSON)

## Safety & ethics
- Tests must be executed only against content you own and configured for QA (unlisted).
- Do not loop playback or replay.
- Respect rate limits; the suite has small delays and retries.

## Extras
- `test_video_unlisted.html`: template you can host privately with an embedded unlisted video via `<iframe>` for stable testing.
