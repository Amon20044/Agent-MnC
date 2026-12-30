#!/usr/bin/env node
// MNC moodboard: one self-contained HTML page for a new feature, drawn with the project's own tokens.
//   node moodboard.mjs board.json --tokens src/design/tokens.css --out .mnc/evidence/moodboard-orders.html
//   node moodboard.mjs --sample > board.json
// It reads the custom properties (--name: value) from :root, @theme and the dark block of each --tokens file.
// `sketch` in a direction is HTML you write yourself, using those tokens: <div style="background: var(--surface)">.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

export const SAMPLE = {
  feature: 'Orders waiting for a person',
  person: 'Someone who opens this ten times a day, often on a phone',
  job: 'See what is stuck and clear it',
  feeling: ['calm', 'exact', 'quick'],
  not: ['busy', 'playful'],
  references: [{ name: 'A mail inbox', link: '', take: 'One line per item, the strongest text is the sender', leave: 'Folders and labels' }],
  directions: [
    { name: 'One list', idea: 'Everything in one list, oldest first', good: 'Nothing to choose', cost: 'Long on busy days', sketch: '<div style="padding:16px;border:1px solid currentColor;border-radius:12px">Order, reason, age</div>' },
    { name: 'By reason', idea: 'Three short lists, one for each reason', good: 'You can work in batches', cost: 'The oldest item can hide', sketch: '<div style="padding:16px;border:1px solid currentColor;border-radius:12px">Reason, count, list</div>' },
  ],
  motion: 'A cleared item folds away in 200 ms',
  suggestion: 'One list, because the oldest item matters most',
  chosen: '',
};

/** The custom properties of a stylesheet, for light and for dark. */
export function readTokens(css) {
  const tokens = { light: {}, dark: {} };
  const text = css.replace(/\/\*[\s\S]*?\*\//g, '');
  for (const [, selector, body] of text.matchAll(/([^{};]*)\{([^{}]*)\}/g)) {
    const name = selector.trim();
    const mode = /dark/.test(name) ? 'dark' : /(^|[\s,])(:root|:host|html)\b|^@theme/.test(name) ? 'light' : '';
    if (!mode) continue;
    for (const [, key, value] of body.matchAll(/(--[\w-]+)\s*:\s*([^;]+)/g)) {
      if (!/url\(|[<>]/i.test(value)) tokens[mode][key] = value.trim().replace(/\s+/g, ' ');
    }
  }
  return tokens;
}

const text = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => `&#${char.charCodeAt(0)};`);
const link = (value) => (/^https?:\/\//.test(value ?? '') ? ` <a href="${text(value)}" rel="noreferrer">${text(new URL(value).hostname)}</a>` : '');
const declare = (tokens) => Object.entries(tokens).map(([key, value]) => `${key}:${value}`).join(';');

export function moodboard(board, tokens = { light: {}, dark: {} }) {
  const names = Object.keys({ ...tokens.light, ...tokens.dark });
  const tokenViews = (mode) => `<div class="board ${mode}"><h3>${mode === 'dark' ? 'Dark' : 'Light'}</h3><div class="tokens">${names.map((name) => `<span class="token" data-name="${text(name)}"><i></i>${text(name.slice(2))}</span>`).join('')}</div></div>`;
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Moodboard: ${text(board.feature)}</title>
<style>
.board{${declare(tokens.light)}}
.board.dark{${declare(tokens.dark)}}
body{margin:0;background:#f6f6f5;color:#1d1d1f;font:16px/1.5 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:clamp(16px,4vw,48px);display:grid;gap:40px}
h1{font-size:clamp(26px,5vw,38px);line-height:1.15;margin:0 0 8px}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:0 0 8px}p{margin:0 0 6px}
.quiet{color:#5f5f66}.two{display:grid;gap:20px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.card,.board{background:#fff;border:1px solid #e4e4e2;border-radius:16px;padding:20px;min-width:0}
.board.dark{background:#17171a;color:#f2f2f4;border-color:#2b2b30}.sketch{margin:14px 0;overflow-x:auto}
.tokens{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px}.token{display:inline-flex;align-items:center;gap:7px}.token i{width:20px;height:20px;border-radius:6px;box-shadow:inset 0 0 0 1px #8886}
.pick{border-color:#1d1d1f}
</style>
</head>
<body>
<main>
<header><h1>${text(board.feature)}</h1><p>${text(board.person)}. ${text(board.job)}.</p><p class="quiet">It should feel ${text((board.feeling ?? []).join(', '))}. Not ${text((board.not ?? []).join(', '))}.</p></header>
<section><h2>Directions</h2><div class="two">${(board.directions ?? []).map((item) => `<article class="board${item.name === board.chosen ? ' pick' : ''}"><h3>${text(item.name)}${item.name === board.chosen ? ' (chosen)' : ''}</h3><p>${text(item.idea)}</p><div class="sketch">${item.sketch ?? ''}</div><p class="quiet">Good: ${text(item.good)}</p><p class="quiet">Cost: ${text(item.cost)}</p></article>`).join('')}</div></section>
<section><h2>What we look at</h2><div class="two">${(board.references ?? []).map((item) => `<article class="card"><h3>${text(item.name)}${link(item.link)}</h3><p>Take: ${text(item.take)}</p><p class="quiet">Leave: ${text(item.leave)}</p></article>`).join('')}</div></section>
${names.length ? `<section><h2>The project's own colours, type and corners</h2><div class="two">${tokenViews('light')}${tokenViews('dark')}</div></section>` : ''}
<section class="card"><h2>${board.chosen ? 'Decided' : 'My suggestion'}</h2><p>${text(board.chosen || board.suggestion)}</p><p class="quiet">Movement: ${text(board.motion)}</p></section>
</main>
<script>
for (const token of document.querySelectorAll('.token')) {
  const name = token.dataset.name, value = getComputedStyle(token).getPropertyValue(name).trim(), mark = token.firstElementChild;
  if (CSS.supports('color', value)) mark.style.background = 'var(' + name + ')';
  else if (/radius/.test(name)) { mark.style.borderRadius = 'var(' + name + ')'; mark.style.width = mark.style.height = '32px'; }
  else if (/font/.test(name) && CSS.supports('font-family', value) && !/^[\\d.]/.test(value)) { mark.remove(); token.style.fontFamily = 'var(' + name + ')'; token.style.fontSize = '18px'; }
  else if (/text|size/.test(name) && CSS.supports('font-size', value)) { mark.remove(); token.style.fontSize = 'var(' + name + ')'; }
  else token.remove();
}
</script>
</body>
</html>
`;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const args = process.argv.slice(2);
  if (args.includes('--sample') || !args.length) console.log(JSON.stringify(SAMPLE, null, 2));
  else {
    const after = (flag) => args.flatMap((arg, at) => (arg === flag && args[at + 1] ? [args[at + 1]] : []));
    const tokens = after('--tokens').map((file) => readTokens(readFileSync(file, 'utf8'))).reduce((all, one) => ({ light: { ...all.light, ...one.light }, dark: { ...all.dark, ...one.dark } }), { light: {}, dark: {} });
    const out = after('--out')[0] ?? 'moodboard.html';
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, moodboard(JSON.parse(readFileSync(args[0], 'utf8')), tokens));
    console.log(`Wrote ${out} with ${Object.keys(tokens.light).length} light and ${Object.keys(tokens.dark).length} dark tokens.`);
  }
}
