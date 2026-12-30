# The design sequence

Eight phases for a new feature with screens. A small change starts at phase 6 and still ends with 7 and 8.

| Phase | What comes out | Ours | Outside skill that helps |
|---|---|---|---|
| 1. Brief | Who, what they came to do, what "good" means, what stays out | `mnc-brief` | design-anti-slop (its two opening questions) |
| 2. Moodboard | One page with two directions, made from the project's tokens | `templates/moodboard.mjs`, below | no-slop-design (moodboard guide and template), Hallmark for brand pages |
| 3. Structure | Screens, order, the one main action, all states listed | `mnc-dashboard`; `mnc-ux-plan` when asked | UI UX Pro Max (search by product type), `ui-research` by Emil Kowalski |
| 4. Components | Parts to reuse, parts to add, icons, quiet-moment graphics | `mnc-design-system`, `mnc-icons`, `mnc-graphics` | affectUI, for screens that show what agents do |
| 5. Motion | What moves, why, and how it ends | `mnc-motion` | `emil-design-eng` and `choreograph` by Emil Kowalski |
| 6. Build | The working screen in every state | `mnc-frontend-ui` | frontend-design by Anthropic; Taste Skill for marketing pages |
| 7. Self review | Pictures opened, things taken away, three rounds at most | `mnc-ux-review` | No Slop UI's review checklist, `improve-animations` by Emil Kowalski |
| 8. Final check | Lint, accessibility, main flow, honest report | `mnc-frontend-a11y`, `mnc-e2e`, `mnc-verify-done`, the design lint | Impeccable's `audit.md` and `harden.md`, `break-ui` by Emil Kowalski |

Do phase 5 on paper before phase 6. Movement added at the end is usually decoration.

## Phase 2: the moodboard

For each new feature, before the build. Not for a fix, a new field or a copy change.

1. Collect two or three references. For each one write what to take and what to leave. Link to them and describe them; do not paste other people's screenshots into the page.
2. Write two directions that differ in structure, not only in colour. Sketch both with the project's own tokens and made-up data.
3. Fill in a small JSON file and run:
   ```bash
   node templates/moodboard.mjs board.json --tokens src/design/tokens.css --out .mnc/evidence/moodboard-<feature>.html
   ```
   Run it without a JSON file to get a sample to copy. The page is one file, loads nothing from outside, and shows the project's real colours, type and corners in light and dark.
4. Look at it yourself first. Say which direction you would pick and why.
5. When the agent can publish a private page (an Artifact), offer the same file there. That sends it off this machine, so ask first; one yes for the project is enough. Never put real customer data in it.
6. The user picks. Write the choice in the page's JSON and in `.mnc/memory/decisions.md`, then go on to phase 3.

## Outside skills, as references

Read on 2026-12-29 at one commit each: the texts, scripts and hooks, by search and by eye. None of their code was run, and they change often, so this does not replace a check of the version you pick. **Nothing here is bundled or installed by Agent MNC.** To use one, run `mnc-vet`, show the report, and install with `mnc-install` after the user's yes to that exact version.

| Skill | Licence | Helps in phase | Careful |
|---|---|---|---|
| [design-anti-slop](https://github.com/prathameshagrawal/design-anti-slop) | README says MIT; the repo has no licence file | 1 | Text only. Ask its questions in your own words, and ask the author before you copy text |
| [no-slop-design](https://github.com/agshinrajabov/no-slop-design) | MIT | 2 | The moodboard guide and template work without its Python scripts. One of those drives a headless Chrome, one writes to a folder in your home directory |
| [Hallmark](https://github.com/Nutlope/hallmark) | MIT | 2 | For brand pages, not work screens. Its hook installer edits `.claude/settings.json`; its image script sends prompts to Together AI with your key |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT | 3 | A searchable set of UX and chart rules. It can also invent a palette and fonts: those never replace the project's tokens |
| [affectUI](https://github.com/flohoeller/affectui) | MIT | 4 | Mostly a component library. Its skill adds parts from its website with no fixed version. Most of the catalogue is paid and needs a key |
| [Emil Kowalski's skills](https://github.com/emilkowalski/skills) | MIT | 3, 5, 7, 8 | Many small text skills, no scripts or hooks. Take the one you need. `improve-animations audit` can start other agents, and `fix-layout-shift` installs Playwright |
| [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Apache 2.0, in the skill's own folder | 6 | Licences in that repo differ per folder |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | MIT | 6 | For marketing pages: it asks for at least eight sections. About 120 MB, with a hook that can run a script for up to 10 minutes when the agent stops |
| [No Slop UI](https://github.com/LeoStehlik/no-slop-ui) | MIT | 7 | Aimed at work screens. Take `examples/review-checklist.md`. The full skill bans things your project may want, such as springs and number cards |
| [Impeccable](https://github.com/pbakaus/impeccable) | Apache 2.0 | 8 | Read `reference/audit.md` and `reference/harden.md` on their own. The full tool downloads and runs a program on first use, adds hooks at start, after every edit and at stop, and its `doctor` runs a repair without asking |

Use one outside taste skill at a time. They disagree with each other, and the project's own design rules win over all of them. Several bring their own browser script; here, screens are checked in ego lite.
