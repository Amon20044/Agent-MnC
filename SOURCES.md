# Sources

What Agent MNC is built on, with links to the official pages. Things we ran and checked ourselves while building v0.1 (18 December 2026) are marked CHECKED. Rules marked OURS are our own choices.

## Formats and where agents read skills

- Agent Skills format (`SKILL.md` with `name` and `description` front matter): https://agentskills.io
- Gemini CLI: context files (`GEMINI.md`), extensions (`gemini-extension.json`, `gemini extensions install <url> --ref <sha>`), and skills: https://github.com/google-gemini/gemini-cli/tree/main/docs
- OpenCode: rules (`AGENTS.md`) and skills: https://opencode.ai/docs
- Claude Code: skills, plugins and marketplaces: https://docs.claude.com/en/docs/claude-code
- Codex: skills, plugins and `AGENTS.md`: https://developers.openai.com/codex
- The shared folder `~/.agents/skills` follows the skills CLI convention: https://github.com/vercel-labs/skills
- MCP Registry API, `GET /v0/servers?search=`: https://registry.modelcontextprotocol.io (CHECKED: `mnc-scout` reads it)

## Tools the departments use

- ego lite and its `ego-browser` skill, the only browser tool here: https://github.com/citrolabs/ego-lite and https://lite.ego.app/document/ . What we rely on (CHECKED by reading the docs): macOS and Windows only, Linux on the roadmap; saved scripts run with `ego-browser nodejs < file.mjs`; the helpers `taskSpace`, `task.page`, `page.goto`, `page.fill`, `page.click`, `page.waitForSelector`, `page.evaluate`, `task.finish`; a click receipt does not prove the result. No headless mode is documented.
- axe-core: https://github.com/dequelabs/axe-core
- k6 thresholds and scenarios: https://grafana.com/docs/k6/latest/
- `package.json` fields read from the npm registry, including `peerDependencies` and `engines`: https://docs.npmjs.com/cli/configuring-npm/package-json (CHECKED: `mnc-maintainer` reads it and found real peer conflicts in tests)
- npm range syntax: https://github.com/npm/node-semver
- PyPI JSON API: https://docs.pypi.org/api/json/ (CHECKED)
- Version specifiers (PEP 440): https://packaging.python.org/en/latest/specifications/version-specifiers/
- The rest of the tool table, with links, is in [tools/guide.md](tools/guide.md).

## Standards

- Nielsen's 10 usability heuristics: https://www.nngroup.com/articles/ten-usability-heuristics/
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Core Web Vitals thresholds: https://web.dev/articles/vitals
- OWASP Top 10 and ASVS: https://owasp.org/www-project-top-ten/ and https://owasp.org/www-project-application-security-verification-standard/
- WAI-ARIA Authoring Practices: https://www.w3.org/WAI/ARIA/apg/

## Reused work, with credit

- [101-percent-of-astra-6.3](https://github.com/51bodila/101-percent-of-astra-6.3) by 51bodila (MIT): the README style, the icon grid layout, the marked rules block and backup approach in the installers, and the isolated-home test for `install.ps1`.
- [Phosphor Icons](https://github.com/phosphor-icons/core) (MIT): the white glyphs in every skill and department icon.

## Our own choices (OURS)

- The 13 departments, the four modes and which phases each mode runs.
- The install loop: search, vet, the user's yes, install pinned to a commit, log every use.
- The code-graph rule: fan-in of 5 or more, a cycle or a public API means an adapter instead of an in-place edit.
- Running the maintainer check before any code is written.
