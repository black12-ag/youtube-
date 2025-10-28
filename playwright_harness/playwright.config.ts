import { defineConfig, devices } from '@playwright/test';

const headed = process.env.HEADED === 'true';
const isolateMetrics = process.env.ISOLATE_METRICS === 'true';

export default defineConfig({
  testDir: './tests',
  retries: 1,
  timeout: 60_000,
  reporter: [['html', { outputFolder: 'reports/html', open: 'never' }]],
  use: {
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    headless: !headed,
    viewport: { width: 1280, height: 800 },
    launchOptions: {
      args: [
        '--autoplay-policy=no-user-gesture-required',
        ...(isolateMetrics ? ['--incognito'] : []),
      ],
    },
  },
  projects: [
    {
      name: 'chromium-desktop',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'chromium-mobile',
      use: { ...devices['Pixel 7'] },
    },
  ],
});
