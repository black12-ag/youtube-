import { test, expect } from '@playwright/test';

const TEST_VIDEO_URL = process.env.TEST_VIDEO_URL || '';
const DRY_RUN = process.env.DRY_RUN === 'true';
const ISOLATE_METRICS = process.env.ISOLATE_METRICS === 'true';
const DELAY_BETWEEN_STEPS_MS = Number(process.env.DELAY_BETWEEN_STEPS_MS || 500);
const SCREENSHOT_DIR = 'reports/screenshots';

async function wait(ms: number) { return new Promise(r => setTimeout(r, ms)); }

// Attempt to load cookies from COOKIE_JSON if provided
async function maybeLoadCookies(context) {
  const cookiePath = process.env.COOKIE_JSON;
  if (!cookiePath) return;
  try {
    const fs = await import('fs');
    const data = JSON.parse(fs.readFileSync(cookiePath, 'utf-8'));
    if (Array.isArray(data)) {
      await context.addCookies(data);
    } else if (data.cookies) {
      await context.addCookies(data.cookies);
    }
  } catch (e) {
    console.warn('Failed to load COOKIE_JSON:', e.message);
  }
}

// Helper to get the YouTube HTML5 player element
function playerLocators(page) {
  const player = page.locator('#movie_player');
  const video = page.locator('video.html5-main-video');
  const playButton = page.locator('.ytp-play-button');
  const captionsButton = page.locator('.ytp-subtitles-button');
  const settingsButton = page.locator('.ytp-settings-button');
  const fullscreenButton = page.locator('.ytp-fullscreen-button');
  const progressBar = page.locator('.ytp-progress-bar');
  return { player, video, playButton, captionsButton, settingsButton, fullscreenButton, progressBar };
}

// Only proceed if TEST_VIDEO_URL is provided
test.beforeAll(() => {
  if (!TEST_VIDEO_URL) {
    test.skip(true, 'TEST_VIDEO_URL not set');
  }
});

// Load cookies if provided
test.beforeEach(async ({ context }) => {
  await maybeLoadCookies(context);
});

// Save screenshot on failure
test.afterEach(async ({ page }, testInfo) => {
  if (testInfo.status !== testInfo.expectedStatus) {
    const fs = await import('fs');
    const path = await import('path');
    fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
    const fname = testInfo.title.replace(/[^a-z0-9-_]+/gi, '_').slice(0, 80) + '.png';
    const out = path.join(SCREENSHOT_DIR, fname);
    await page.screenshot({ path: out, fullPage: true });
  }
});

// 1) Load URL, ensure player loads
test('loads player', async ({ page }) => {
  await page.goto(TEST_VIDEO_URL, { waitUntil: 'domcontentloaded' });
  const { player, video } = playerLocators(page);
  await expect(player).toBeVisible();
  await expect(video).toBeVisible();
});

// 2) Play 5s then pause (respect DRY_RUN)
test('play 5s then pause', async ({ page }) => {
  test.skip(DRY_RUN, 'DRY_RUN enabled: not playing video');
  await page.goto(TEST_VIDEO_URL);
  const { playButton, video } = playerLocators(page);

  // Start playback
  await playButton.click();
  await wait(500); // allow state to settle
  // Wait ~5s of playback
  await wait(5000);
  // Pause
  await playButton.click();
  await wait(300);
  const paused = await page.evaluate(() => {
    const el: HTMLVideoElement | null = document.querySelector('video.html5-main-video');
    return !!el && el.paused;
  });
  expect(paused).toBeTruthy();
});

// 3) Toggle captions and open quality menu (where possible)
test('toggle captions and open quality menu', async ({ page }) => {
  await page.goto(TEST_VIDEO_URL);
  const { captionsButton, settingsButton } = playerLocators(page);
  // Captions may not be available for all videos; tolerate failure but assert button exists
  await expect(captionsButton).toBeVisible();
  await captionsButton.click();
  await wait(DELAY_BETWEEN_STEPS_MS);
  await captionsButton.click();
  await wait(DELAY_BETWEEN_STEPS_MS);

  await expect(settingsButton).toBeVisible();
  await settingsButton.click();
  await wait(DELAY_BETWEEN_STEPS_MS);
  // Open quality submenu if possible
  const qualityMenu = page.locator('.ytp-menuitem:has-text("Quality")');
  if (await qualityMenu.first().isVisible()) {
    await qualityMenu.first().click();
    await wait(DELAY_BETWEEN_STEPS_MS);
  }
});

// 4) Fullscreen enter/exit
test('fullscreen enter/exit', async ({ page }) => {
  await page.goto(TEST_VIDEO_URL);
  const { fullscreenButton } = playerLocators(page);
  await expect(fullscreenButton).toBeVisible();
  await fullscreenButton.click();
  await wait(800);
  // Exit fullscreen (press button again)
  await fullscreenButton.click();
});

// 5) Seek to 10%/50%/90% and verify player state
test('seek to 10/50/90 percent', async ({ page }) => {
  await page.goto(TEST_VIDEO_URL);
  const { video, progressBar } = playerLocators(page);

  const duration = await page.evaluate(() => {
    const el: HTMLVideoElement | null = document.querySelector('video.html5-main-video');
    return el?.duration || 0;
  });
  expect(duration).toBeGreaterThan(0);

  async function seekTo(percent: number) {
    const target = (duration * percent) / 100;
    await page.evaluate((t) => {
      const el = document.querySelector('video.html5-main-video') as HTMLVideoElement | null;
      if (el) el.currentTime = t;
    }, target);
    await wait(800);
    const current = await page.evaluate(() => {
      const el: HTMLVideoElement | null = document.querySelector('video.html5-main-video');
      return el?.currentTime || 0;
    });
    // Allow small tolerance
    expect(Math.abs(current - target)).toBeLessThanOrEqual(1.5);
  }

  await seekTo(10);
  await seekTo(50);
  await seekTo(90);
});
