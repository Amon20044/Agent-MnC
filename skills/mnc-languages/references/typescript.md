# TypeScript and JavaScript

**Official docs:** https://www.typescriptlang.org/docs/ · https://developer.mozilla.org/en-US/docs/Web/JavaScript · https://nodejs.org/docs/latest/api/
**llms.txt:** https://nodejs.org/llms.txt was live when checked on 18 Dec 2026. TypeScript and MDN: Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default for a new project | Notes |
|---|---|---|
| Package manager | the one whose lockfile is in the repo (npm, pnpm, yarn, bun) | never mix lockfiles |
| Types | `tsc --noEmit` with `"strict": true` | no `any` without a comment saying why |
| Format | Prettier, or Biome | run on save and in CI |
| Lint | ESLint with typescript-eslint, or Biome | |
| Tests | Vitest (Vite projects) or the repo's Jest; `node --test` for small libraries | |
| Validation at the edges | Zod or Valibot | parse input, do not cast it |
| Docs | TSDoc comments, TypeDoc for reference pages | |

**Doc comments:** `/** Summary. @param name - meaning @returns what @throws when */` on every exported symbol.

**Idioms:** ES modules; `const` by default; `async`/`await` with `try`/`catch` at the boundary; discriminated unions over class hierarchies; `unknown` over `any`; `Intl` and `Temporal` (where available) or date-fns for dates.

**Mistakes models make:** CommonJS `require` in an ESM project; old React patterns (class components, `componentWillMount`); floating promises; `==`; mutating props or state; forgetting `await` in a loop; Node APIs in browser code.
