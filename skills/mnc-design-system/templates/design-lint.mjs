#!/usr/bin/env node
// MNC design lint. Checks UI code against design.config.json (limits and folders) and design.rules.json (learned rules).
//   node scripts/design-lint.mjs                 every UI file under src
//   node scripts/design-lint.mjs a.tsx b.css     only these files
//   node scripts/design-lint.mjs --hook          as an agent hook: reads the edited file's path from standard input (JSON)
// Exit code 0 is clean, 1 means something to fix (2 in hook mode, which shows the text to the agent).
// Allow one line with a reason:  // design-allow: the logo has its own colour
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, relative, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

const ROOT = process.cwd();
const json = (file, fallback) => (existsSync(join(ROOT, file)) ? JSON.parse(readFileSync(join(ROOT, file), 'utf8')) : fallback);
const UI_FILE = /\.(tsx|jsx|vue|svelte|html|css|scss)$/;
const PALETTE = 'slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose';

export function rulesFrom(config = {}, learned = {}) {
  const smallest = config.limits?.smallestTextPx ?? 12;
  const libraries = (config.icons?.libraries ?? []).map((name) => name.replace(/[/\\^$*+?.()|[\]{}]/g, '\\$&'));
  const rules = [
    { id: 'raw-colour', pattern: /#[0-9a-f]{3,8}\b(?![-\w])|\b(?:rgba?|hsla?|oklch|oklab)\(/gi, fix: 'Use a colour token.' },
    { id: 'palette-colour', pattern: new RegExp(`\\b(?:bg|text|border|ring|fill|stroke)-(?:${PALETTE})-\\d{2,3}\\b`, 'g'), fix: 'Use a name that says what the colour is for.' },
    { id: 'text-size', pattern: /\btext-\[\d*\.?\d+(?:px|rem|em)\]/g, fix: `Use a step of the type scale. Nothing under ${smallest}px.` },
    { id: 'spacing', pattern: /(?<![\w-])-?(?:[pm][xytrbl]?|gap(?:-[xy])?)-\[[^\]]+\]/g, fix: 'Use a spacing step or a spacing role.' },
    { id: 'lost-focus', pattern: /\boutline-none\b|outline:\s*(?:none|0)\b/g, fix: 'Keep a visible focus ring.' },
    { id: 'click-on-box', pattern: /<(?:div|span|li|p)\b(?=[^>]*\son[Cc]lick=)(?![^>]*\srole=)[^>]*>/g, fix: 'Use a button or a link, so the keyboard can reach it.' },
    { id: 'all-motion', pattern: /\btransition-all\b|transition:\s*all\b/g, fix: 'Name what moves.' },
  ];
  if (libraries.length) rules.push({ id: 'icon-door', pattern: new RegExp(`from\\s+["'](?:${libraries.join('|')})["']`, 'g'), fix: `Import icons from ${config.icons.import}.`, except: config.icons.door });
  for (const rule of learned.rules ?? []) {
    if (rule.retired || !rule.check?.pattern) continue; // retired rules stay for their history
    rules.push({ id: rule.id, files: new RegExp(rule.check.files ?? '.'), pattern: new RegExp(rule.check.pattern, `g${(rule.check.flags ?? '').replace('g', '')}`), fix: rule.check.fix ?? rule.rule });
  }
  return rules;
}

export function lint(file, text, config = {}, learned = {}) {
  const skip = [...(config.tokens ?? []), ...(config.generated ?? [])].some((folder) => file.startsWith(`${folder}/`));
  if (skip || !UI_FILE.test(file)) return [];
  const lines = text.split('\n');
  // Blank out comments but keep every line where it was.
  const code = text.replace(/\/\*[\s\S]*?\*\/|<!--[\s\S]*?-->|(?<![:"'`\w])\/\/[^\n]*/g, (part) => part.replace(/[^\n]/g, ' '));
  const found = [];
  for (const rule of rulesFrom(config, learned)) {
    if (rule.except === file || (rule.files && !rule.files.test(file))) continue;
    for (const match of code.matchAll(rule.pattern)) {
      const line = code.slice(0, match.index).split('\n').length;
      if (/design-allow:\s*\S/.test(lines[line - 1])) continue;
      found.push({ file, line, id: rule.id, text: match[0].trim().slice(0, 60), fix: rule.fix });
    }
  }
  return found;
}

const walk = (folder) => (existsSync(folder) ? readdirSync(folder, { withFileTypes: true }).flatMap((entry) => {
  if (entry.name === 'node_modules' || entry.name.startsWith('.')) return [];
  const path = join(folder, entry.name);
  return entry.isDirectory() ? walk(path) : [path];
}) : []);

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const args = process.argv.slice(2);
  const hook = args.includes('--hook');
  let files = args.filter((arg) => !arg.startsWith('--'));
  if (hook) {
    let edited = '';
    try { edited = JSON.parse(readFileSync(0, 'utf8')).tool_input?.file_path ?? ''; } catch { /* not an edit */ }
    if (!edited) process.exit(0);
    files = [edited];
  } else if (!files.length) files = walk(join(ROOT, 'src'));
  const config = json('design.config.json', {});
  const learned = json('design.rules.json', {});
  const names = files.map((file) => relative(ROOT, resolve(file)).split(sep).join('/')).filter((file) => !file.startsWith('..') && UI_FILE.test(file) && existsSync(join(ROOT, file)));
  const found = names.flatMap((file) => lint(file, readFileSync(join(ROOT, file), 'utf8'), config, learned));
  const report = found.map((item) => `${item.file}:${item.line}  ${item.id}: ${item.text}\n    ${item.fix}`).join('\n');
  if (found.length) (hook ? console.error : console.log)(`${report}\n\n${found.length} to fix.`);
  else if (!hook) console.log(`Design rules pass: ${names.length} files.`);
  process.exitCode = found.length ? (hook ? 2 : 1) : 0;
}
