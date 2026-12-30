---
name: mnc-design-system
description: 'Set up or extend a design system that works for any brand: tokens as the single source, surfaces, type and spacing scales, a gallery, a scaffold command, a design lint, and a loop that turns feedback into rules. Use when starting a UI repo, when colours, sizes or spacing are scattered, when the brand may change, or when someone corrects a design.'
---

# Design system

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

One place to change a value, and every screen follows. The brand is data, not code.

## Set it up

1. Read the brand from the project, never from memory: its guidelines, its site, its existing tokens. Undecided? Use a neutral ramp and keep the brand swappable.
2. Write two files at the repo root (samples in `templates/`):
   - `design.config.json`: where tokens live, which folders are generated, the icon import, limits such as the smallest text;
   - `design.rules.json`: what people taught us, as data.
3. Make tokens in three layers:
   - **raw values:** colour ramps, only read by the next layer;
   - **meaning:** `surface`, `text-secondary`, `line`, `action`, `danger`. A brand is one block that points `brand-50` to `brand-950` at a ramp. Dark theme is chosen values, not an automatic flip;
   - **names people type:** Tailwind or CSS classes for those meanings.
4. Space by role, not by number: page gutter, gap between cards, gap between bands, panel padding, row height. Phone and compact modes change only these.
5. Type: a few steps with one ratio, sizes that glide between phone and desktop, never under 12 px.
6. Decide how this project shows three things, and use each the same way everywhere: "press me", "you are here" and "these are separate". Flat, outlined or raised is the project's choice.
7. Build a gallery page with every part, state, theme and brand live. A generated reuse list (name, one line, file) keeps people and agents from building a second version.
8. Test the tokens: contrast of every text and surface pair, for every brand, in both themes (4.5:1 for text, 3:1 for marks and focus).

`references/starting-points.md` holds first guesses for a project with no opinion yet, and the questions only the project can answer. The project's own rules always win.

## Check it

`node templates/design-lint.mjs` (copy it to `scripts/`) reads both files and fails on raw colours, odd text sizes, arbitrary spacing, icons imported around the front door, and every learned rule that has a pattern. A line may break a rule when it says why: `// design-allow: the reason`.

It can also run as an agent hook after each edit: `node scripts/design-lint.mjs --hook`. Hooks change how the agent runs, so show the user the settings and get a yes first. If you add a hook that runs before finishing, let it ask at most three times.

## Let the rules grow with the project

`design.rules.json` starts almost empty and belongs to this project only. It grows from what people here say, and it changes when they change their mind. When someone corrects a design, do this in the same turn, without being asked.

1. Fix it everywhere it applies, not only where they pointed.
2. Add it to `design.rules.json`: a short rule, why, and the date. Keep it about the work, not the person.
3. Can a pattern catch it? Add `check` with a `pattern` and a `fix`, and the lint guards it from then on.
4. Read the rules near it. Merge two that say the same. If the new one disagrees with an old one, the new one wins: give the old one `"retired": "<date>"` and a reason. The lint skips retired rules, and nobody brings the idea back by accident.
5. Skip what was only about this one task, and anything private.

Tell the user in one line which rule you added or retired, so they can say no. Things that are not about design go to `mnc-memory`.

**Rules do not travel.** One project's taste is not a rule for the next one, and it never goes into this skill. If the same rule grew by itself in several projects, tell the user and ask whether it should be a starting point for new ones.

## Rules

- Never edit generated component files. Wrap them, or change a token.
- A new idea is welcome when it makes a decision faster or clearer. Build it in the gallery beside the plain version, and keep it if someone would miss it.
- Copying code from a component site: check the licence, credit it in a list of copied code, and restyle it with your tokens.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "design system updated"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
