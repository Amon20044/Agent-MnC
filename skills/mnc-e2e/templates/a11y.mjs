// MNC accessibility and vitals check for one screen, run inside ego lite.
// Run: ego-browser nodejs < tests/ui/a11y-<screen>.mjs   (from the repo root, with axe-core
// installed as a dev dependency: npm i -D axe-core)
// Uses the documented helpers taskSpace, task.page, page.goto, page.evaluate, task.finish.
// If the page's Content Security Policy blocks eval, axe cannot be injected: say so in the
// review and do the keyboard pass by hand.

const NAME = 'a11y-home';
const URL_ = (typeof process !== 'undefined' && process.env && process.env.APP_URL) || 'http://localhost:3000/';
const { readFileSync } = await import('node:fs');
const axeSource = readFileSync(process.env.AXE_PATH || 'node_modules/axe-core/axe.min.js', 'utf8');

const task = await taskSpace(`MNC check: ${NAME}`);
try {
  const page = task.page('p1');
  await page.goto(URL_);

  const axe = await page.evaluate(async (src) => {
    (0, eval)(src);
    const r = await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] });
    return r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length }));
  }, axeSource);

  const vitals = await page.evaluate(() => new Promise((done) => {
    let cls = 0, lcp = 0;
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) cls += e.value; })
      .observe({ type: 'layout-shift', buffered: true });
    new PerformanceObserver((l) => { const es = l.getEntries(); if (es.length) lcp = es[es.length - 1].startTime; })
      .observe({ type: 'largest-contentful-paint', buffered: true });
    setTimeout(() => done({ cls: Math.round(cls * 1000) / 1000, lcp: Math.round(lcp) }), 3000);
  }));

  const serious = axe.filter(v => v.impact === 'critical' || v.impact === 'serious');
  console.log(JSON.stringify({ name: NAME, axe, vitals }));
  const problems = [];
  if (serious.length) problems.push(`${serious.length} critical or serious axe issues: ${serious.map(v => v.id).join(', ')}`);
  if (vitals.lcp > 2500) problems.push(`LCP ${vitals.lcp} ms`);
  if (vitals.cls > 0.1) problems.push(`CLS ${vitals.cls}`);
  console.log(problems.length ? `MNC-UI FAIL ${NAME}: ${problems.join('; ')}` : `MNC-UI PASS ${NAME}`);
} catch (e) {
  console.log(`MNC-UI FAIL ${NAME}: ${e && e.message ? e.message : e}`);
} finally {
  await task.finish({ keep: [] });
}
