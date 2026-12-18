// MNC journey template for ego lite. Copy to tests/ui/<journey>.mjs and fill in the steps.
// Run one:  ego-browser nodejs < tests/ui/<journey>.mjs
// Run all:  python3 ~/.agents/skills/mnc-e2e/scripts/run_ui.py tests/ui
//
// It uses only helpers named in ego lite's docs: taskSpace, task.page, page.goto, page.fill,
// page.click, page.waitForSelector, page.evaluate, task.finish. Check them against the guide
// that `ego-browser skill` prints for your installed version before the first run.
// The last line printed must be "MNC-UI PASS <name>" or "MNC-UI FAIL <name>: <reason>".

const NAME = 'sign-up';                      // the journey's name
const BASE = (typeof process !== 'undefined' && process.env && process.env.APP_URL) || 'http://localhost:3000';

const task = await taskSpace(`MNC journey: ${NAME}`);   // a fresh, signed-out Task Space
try {
  const page = task.page('p1');
  await page.goto(`${BASE}/signup`);

  // Steps: prefer labels, roles and data-testid over CSS chains.
  await page.fill('[name="email"]', `mnc-test+${Date.now()}@example.com`);
  await page.click('button[type="submit"]', { label: 'Create account' });
  await page.waitForSelector('[data-testid="welcome"]', { timeout: 10000 });

  // A click receipt only proves the click was sent. Read the result back.
  const text = await page.evaluate(() => document.querySelector('[data-testid="welcome"]')?.textContent || '');
  if (!text.includes('Welcome')) throw new Error(`welcome text was "${text.trim()}"`);

  console.log(`MNC-UI PASS ${NAME}`);
} catch (e) {
  console.log(`MNC-UI FAIL ${NAME}: ${e && e.message ? e.message : e}`);
} finally {
  await task.finish({ keep: [] });
}
