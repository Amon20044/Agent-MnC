# Tool guide: which tool for which job

Every department reads this before it picks a tool.

1. Use what the repo already has.
2. If nothing fits, propose the first choice below. Install it as a project dev dependency after the user's yes, never globally.
3. Log it: `mnc ledger add --action install --dept <department> --name <tool> --source <registry or url>`.
4. When evals show a better tool, change this file in a pull request, not silently.

| Job | First choice | Use it for | Limits |
|---|---|---|---|
| UI checks, by hand and automated | [ego lite](https://github.com/citrolabs/ego-lite) (`npx skills add citrolabs/ego-lite`, `ego-browser` skill), the only browser tool here | Clicking through a flow while you build; journey scripts re-run with `ego-browser nodejs < file.mjs` and `mnc-e2e`'s `run_ui.py` | macOS and Windows only, no Linux build yet and no documented headless mode, so GitHub-hosted CI runners cannot run it (see below); it can use your real logins, so work in a signed-out Task Space |
| Accessibility | [axe-core](https://github.com/dequelabs/axe-core), injected into the page by ego lite (`mnc-e2e` template `a11y.mjs`) | Key screens in the journey run | Finds only part of the issues; add a keyboard pass; a strict Content Security Policy can block it |
| Web performance | LCP and CLS read in the page by ego lite (`a11y.mjs`); INP by hand in developer tools | A budget per key screen | Lab numbers on your machine, not real users |
| UI parts, charts, motion, icons | The list in `mnc-frontend-ui` (`references/libraries-and-sites.md`): shadcn/ui, Base UI, Recharts, Motion, Lucide and others, with licences | Picking three or four that fit the repo | Check versions with `mnc-maintainer`; each row says when not to use it |
| Design rules | `design-lint.mjs` template in `mnc-design-system` | Raw colours, odd sizes, lost focus rings and every learned rule with a pattern | Reads text, not pictures: `mnc-ux-review` still looks at the screen |
| Unit and component | The repo's runner: Vitest, Jest, pytest, go test, JUnit; Testing Library | Logic and components | - |
| API contracts | [Spectral](https://github.com/stoplightio/spectral), [Schemathesis](https://github.com/schemathesis/schemathesis), [Pact](https://pact.io), `buf` | Lint the spec, fuzz the API from it, check consumers | Needs an OpenAPI, schema or proto file |
| Backend regressions | Golden-file tests, [Testcontainers](https://testcontainers.com), WireMock or MSW | Every bug fix and refactor, with a real database | Docker needed for Testcontainers |
| Edge cases | [fast-check](https://github.com/dubzzz/fast-check), [Hypothesis](https://hypothesis.works), built-in fuzzers (`go test -fuzz`, `cargo fuzz`) | Parsers, money, dates, input handling | - |
| Test quality | [Stryker](https://stryker-mutator.io), [mutmut](https://github.com/boxed/mutmut) | Hardcore mode, or when bugs slip past good coverage | Slow; run on changed files |
| Load | [k6](https://k6.io) (template in `mnc-load`) | Thresholds taken from the SLOs | Local or staging only |
| Resilience | [Toxiproxy](https://github.com/Shopify/toxiproxy) | Latency, drops and timeouts between services | Local or staging only |
| Code security | [Semgrep](https://semgrep.dev) on every PR, [CodeQL](https://codeql.github.com) on main | Injection, auth and unsafe patterns | False positives need a human look |
| Pick a library instead of new code | `mnc-library-first` scripts: `libs.py` (npm, crates.io search; npm, PyPI, crates.io, Go info) and `isolation.py` | Before writing code for a general problem; checking a from-scratch module can become a library | Downloads include transitive installs; PyPI and Go have no search API; PyPI downloads need pypistats.org |
| Live docs | `mnc-llms-txt` script `llms.py` (llms.txt and llms-full.txt), then `mnc-docs-version` | Current docs for each language, framework and library | Many projects publish no llms.txt; it usually describes the latest release |
| Latest versions that fit together | `mnc-maintainer` script (npm and PyPI), then `npm ls --all` or `pip check` and the test suite on a branch | Before writing code, before upgrades and releases | Proves declared ranges fit, not that the code runs |
| Dependencies and images | [OSV-Scanner](https://github.com/google/osv-scanner), [Trivy](https://trivy.dev), [Syft](https://github.com/anchore/syft) and [Grype](https://github.com/anchore/grype) | Known vulnerabilities, SBOM per release | Known issues only |
| Secrets | [gitleaks](https://github.com/gitleaks/gitleaks), also as a pre-commit hook | Keys and tokens in code and history | - |
| Infrastructure files | [Checkov](https://www.checkov.io), [hadolint](https://github.com/hadolint/hadolint) | Terraform, Kubernetes, Dockerfiles | - |
| Running app | [OWASP ZAP](https://www.zaproxy.org) baseline | Headers, cookies and common flaws | Only against localhost or sites you own |
| CI/CD | GitHub Actions, [actionlint](https://github.com/rhysd/actionlint), [act](https://github.com/nektos/act), [Renovate](https://github.com/renovatebot/renovate), [release-please](https://github.com/googleapis/release-please) | Pipelines, local runs, updates, versions | Pin actions by commit SHA |
| Observability | [OpenTelemetry](https://opentelemetry.io), Prometheus, Grafana | Traces and metrics in the local stack | - |
| Code graph | `mnc-code-graph` script, or dependency-cruiser, madge, pydeps, import-linter, `go list -deps`, jdeps, ast-grep | Blast radius, cycles, edit or adapter | Misses dynamic imports |
| Documentation | [markdownlint-cli2](https://github.com/DavidAnson/markdownlint-cli2), [lychee](https://github.com/lycheeverse/lychee) for links, [Vale](https://vale.sh) for prose style, the language's doc generator (TypeDoc, Sphinx or MkDocs, godoc, rustdoc, Dokka, DocFX, DocC) | `mnc-tech-writer` checks before a release | Vale needs a style config in the repo |
| Talking to the user | [Human OS](https://github.com/Amon20044/human-os) (`mnc-human-os`), installed pinned with the user's yes | Every answer, question and trade-off the user reads | Shapes words and reasoning; does not replace checks or approvals |
| Find skills and servers | `mnc-scout` script (MCP Registry, GitHub), `npx skills find` | Candidates for a department | Lists only; vet before install |

## UI and UX standards (checked by `mnc-ux-review`)

- Nielsen's 10 usability heuristics.
- WCAG 2.2 AA: 4.5:1 text contrast (3:1 for large text), visible focus, full keyboard use, targets at least 24 by 24 px, no meaning by color alone.
- Core Web Vitals in the good range: LCP under 2.5 s, INP under 200 ms, CLS under 0.1.
- Empty, loading, error and success states on every screen; responsive at 375, 768 and 1440 px.
- One spacing scale and one type scale, from the design tokens.
- The look loop: open every picture, take one thing away, look again, three rounds at most.

## Which mode needs which tools

| Mode | Minimum kit |
|---|---|
| startup | the repo's unit runner, one smoke test |
| fast | `libs.py` library check, `llms.py` live docs, `mnc-maintainer` check, unit, regression (golden files), contract lint, code graph |
| medium | fast + ego lite journeys with axe, Semgrep, OSV-Scanner, gitleaks, actionlint, markdownlint-cli2 and lychee |
| hardcore | medium + k6, Toxiproxy, ZAP baseline, Stryker or mutmut, Syft and Grype, tested rollback |

## UI checks and the CI pipeline

ego lite is the only browser tool in Agent MNC. It runs on macOS and Windows; Linux support is on its roadmap, and it documents no headless mode. That shapes the pipeline:

- **On every pull request, in CI (Linux):** unit, component, integration, contract, regression, security scans, the `mnc-maintainer` check, a k6 smoke run. No browser step.
- **Before merge, on a developer's Mac or Windows machine:** `python3 ~/.agents/skills/mnc-e2e/scripts/run_ui.py tests/ui` runs every journey in ego lite and writes `.mnc/evidence/ui.md`. The pull request description carries that result.
- **Possible, not yet tested:** a self-hosted macOS or Windows runner with ego lite installed could run `run_ui.py` in CI. Try it on one runner before relying on it.
- No other browser tool is swapped in. If the team later wants browser tests inside hosted CI, that is a decision to record in `.mnc/memory/decisions.md` first.
