#!/usr/bin/env node
// MNC state graphics: one quiet picture for each moment when a screen has nothing to show.
// A seeded field of dots around one icon. The same seed always draws the same picture.
//   import { stateGraphic } from './state-graphic.mjs';
//   stateGraphic({ state: 'empty', seed: 'invoices', glyph: '<path d="..."/>' })   returns an <svg> string
//   node state-graphic.mjs --out public/graphics [--seed name]                     writes one file per state
// The glyph is drawn on a 24px grid with a round 1.6 stroke, so a line icon fits as it is.
// Colours come from CSS variables when the SVG is inlined; the fallbacks are used in a plain file:
//   --graphic-dot, --graphic-accent, --graphic-disc, --graphic-ink
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const BOX = { width: 240, height: 176, x: 120, y: 88, reach: 80, step: 9, hole: 35 };
const TAU = Math.PI * 2;

/** A small seeded random source (mulberry32 over an FNV hash of the text). */
function randomFrom(text) {
  let hash = 2166136261;
  for (const char of text) hash = Math.imul(hash ^ char.codePointAt(0), 16777619);
  return () => {
    hash = (hash + 0x6d2b79f5) | 0;
    let value = Math.imul(hash ^ (hash >>> 15), 1 | hash);
    value = (value + Math.imul(value ^ (value >>> 7), 61 | value)) ^ value;
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

const ring = (r, at, half = 0.075) => Math.abs(r - at) < half;
/** How far an angle is from another, 0 to PI. 0 points right and a quarter turn points down. */
const apart = (angle, other) => Math.abs(((angle - other + Math.PI * 3) % TAU) - Math.PI);

// Each state answers for one dot: 0 leaves it out, 1 faint, 2 clear, 3 accent.
// r goes from 0 at the centre to 1 at the edge; n is the dot's own random number; turn is the seed's own angle.
const STATES = {
  // A calm field that thins out: there is room here.
  empty: ({ r, n }) => (n > 0.22 + r * 0.62 ? (n > 0.82 ? 2 : 1) : 0),
  // A path around the icon with a piece missing, and the missing piece further out.
  'not-found': ({ r, a, n }) => (ring(r, 0.74) && apart(a, -0.7) > 0.52 ? 3 : r > 0.9 && apart(a, -0.7) < 0.2 ? 3 : n > 0.72 ? 1 : 0),
  // Many dots, and only a few that could have matched.
  'no-results': ({ r, n }) => (n > 0.965 ? 3 : n > 0.42 + r * 0.2 ? 1 : 0),
  // The ring is split in two and the halves have slipped.
  error: ({ r, a, n }) => {
    const right = apart(a, 0) < Math.PI / 2 - 0.2;
    const left = apart(a, Math.PI) < Math.PI / 2 - 0.2;
    return (right && ring(r, 0.86)) || (left && ring(r, 0.64)) ? 3 : n > 0.76 ? 1 : 0;
  },
  // Waves that fade before they arrive.
  offline: ({ r, a, n }) => (apart(a, -Math.PI / 2) < 0.85 && ring(r, 0.58, 0.06) ? 3 : apart(a, -Math.PI / 2) < 0.85 && (ring(r, 0.76, 0.055) || ring(r, 0.94, 0.055)) ? 1 : n > 0.9 ? 1 : 0),
  // A closed wall, two dots thick.
  'no-access': ({ r, n }) => (ring(r, 0.72, 0.13) ? 3 : r > 0.86 && n > 0.72 ? 1 : 0),
  // The ring is complete and the light goes out from it.
  done: ({ r, a, turn }) => (ring(r, 0.62) ? 3 : r > 0.72 && Math.cos((a - turn) * 12) > 0.35 ? (r > 0.88 ? 1 : 2) : 0),
};
export const STATE_NAMES = Object.keys(STATES);

const GLYPHS = {
  empty: '<path d="M4 13.500 6.200 5.800A1.800 1.800 0 0 1 7.900 4.500h8.200a1.800 1.800 0 0 1 1.700 1.300L20 13.500v4.200a1.800 1.800 0 0 1-1.800 1.800H5.800A1.800 1.800 0 0 1 4 17.700z"/><path d="M4 13.500h4.200l1.300 2.200h5l1.300-2.200H20"/>',
  'not-found': '<circle cx="12" cy="12" r="8"/><path d="m14.800 9.200-1.700 3.900-3.900 1.700 1.700-3.900z"/>',
  'no-results': '<circle cx="10.750" cy="10.750" r="6.250"/><path d="m15.500 15.500 4 4"/>',
  error: '<path d="M12 4.500 20 18.500H4z"/><path d="M12 10v3.500M12 16h.01"/>',
  offline: '<path d="M7.500 17.500a4 4 0 0 1-.3-8 5.200 5.200 0 0 1 9.900 1.200 3.500 3.500 0 0 1 .4 6.800z"/><path d="M5 4.500l14 15"/>',
  'no-access': '<rect x="5.500" y="10.500" width="13" height="9" rx="2"/><path d="M8.500 10.500V8a3.500 3.500 0 0 1 7 0v2.500M12 14.250v1.750"/>',
  done: '<path d="m6 12.500 4 4 8-9"/>',
};

/** Draws one state as an SVG string. */
export function stateGraphic({ state, seed = 'default', glyph = GLYPHS[state] }) {
  const tone = STATES[state];
  if (!tone) throw new Error(`Unknown state "${state}". Use one of: ${STATE_NAMES.join(', ')}`);
  const random = randomFrom(`${state}:${seed}`);
  const turn = random() * TAU;
  const { width, height, x, y, reach, step, hole } = BOX;
  const groups = ['', '', '', ''];
  const rows = Math.ceil(reach / (step * 0.866));
  const columns = Math.ceil(reach / step) + 1;
  for (let row = -rows; row <= rows; row += 1) {
    for (let column = -columns; column <= columns; column += 1) {
      const dx = (column + (row % 2 ? 0.5 : 0)) * step;
      const dy = row * step * 0.866;
      const n = random(); // drawn for every place, so a change to one state never moves the others' dots
      const far = Math.hypot(dx, dy);
      if (far > reach || far < hole) continue;
      const level = tone({ r: far / reach, a: Math.atan2(dy, dx), n, turn });
      if (level) groups[level] += `M${(x + dx).toFixed(1)} ${(y + dy).toFixed(1)}h0`;
    }
  }
  const dots = [['1', 'var(--graphic-dot, #cfcac4)', 0.55], ['2', 'var(--graphic-dot, #cfcac4)', 1], ['3', 'var(--graphic-accent, #6b7280)', 0.75]]
    .map(([level, colour, opacity]) => (groups[level] ? `<path d="${groups[level]}" stroke="${colour}" stroke-opacity="${opacity}" stroke-width="3.6"/>` : '')).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${dots}`
    + `<circle cx="${x}" cy="${y}" r="25" fill="var(--graphic-disc, #ffffff)" stroke="var(--graphic-dot, #cfcac4)" stroke-opacity="0.7"/>`
    + `<g transform="translate(${x - 13} ${y - 13}) scale(${26 / 24})" stroke="var(--graphic-ink, #1f2328)" stroke-width="1.6">${glyph}</g></svg>`;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const value = (name, fallback) => { const at = process.argv.indexOf(name); return at > 0 ? process.argv[at + 1] : fallback; };
  const out = value('--out', 'graphics');
  mkdirSync(out, { recursive: true });
  for (const state of STATE_NAMES) writeFileSync(join(out, `${state}.svg`), stateGraphic({ state, seed: value('--seed', 'default') }));
  console.log(`${STATE_NAMES.length} graphics in ${out}: ${STATE_NAMES.join(', ')}`);
}
