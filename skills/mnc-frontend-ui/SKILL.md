---
name: mnc-frontend-ui
description: 'Build UI with the project''s design tokens and components: quiet surfaces, clear text hierarchy, parts that wrap any content, a moodboard for each new feature, every state covered (empty, loading, error, partial, success), responsive at 375, 768 and 1440 px. Use when writing or changing screens and components.'
---

# Build the UI

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

Good screens here are simple, exact and quiet. When in doubt, remove something.

## Procedure

1. Say in one line who looks at this screen and what they do next. Cut what does not help that. **A new feature** follows all eight phases in `references/design-sequence.md`, and starts with a moodboard: one HTML page with two directions in the project's own tokens (`templates/moodboard.mjs`). The user picks one before you build.
2. Find what exists: design tokens, the component library, a reuse list, similar screens. Reuse, then compose, then add a variant, then make a new part, in that order. Read `design.rules.json` if there is one: the project's own rules win over everything in this skill. If the project has no tokens or design rules yet, open `mnc-design-system` first.
3. Need a library? Look in `references/libraries-and-sites.md`, then `mnc-library-first`. Installing needs the user's yes.
4. Build with the patterns in `references/patterns.md` (app frame, number card, wrapping block, settings card, sign-in, code entry). Guarded screens, analytics and tracing follow `references/guards-and-telemetry.md`: closed by default, off unless told.
5. Cover every state: loading, empty, error, partial data, ready, and long text. The loading outline has the shape of the real thing, so nothing jumps.
6. Mobile first. Check at 375, 768 and 1440 px. On a phone things get compact, not cut off: text never under 12 px, touch targets 44 px where you can and never under 24.
7. Semantics: real buttons and links, labels on inputs, headings in order, alt text on meaningful images.
8. Keep logic out of components where the repo has a pattern for it (hooks, stores, plain functions you can test).
9. Write a test for each piece of logic, and add the main flow to `mnc-e2e`.
10. Run `mnc-ux-review` before calling it done.

Other jobs in this department: charts and boards `mnc-dashboard`, icons `mnc-icons`, 404 and empty-state art `mnc-graphics`, movement `mnc-motion`, display settings `mnc-frontend-a11y`.

## What makes a screen clear

- **Hierarchy through text colour.** The strongest ink is for values, names and the chosen tab. Labels, units, hints and icons are grey. On a tinted surface, text uses the dark shade of that tint.
- **One strong button on a screen.** Every other button is quiet.
- **Say it once.** No line that repeats a label, a heading or the chart below it.
- **The thing is the link.** People press the card or the row. No "View details" beside it.
- **Explanations wait behind an info button.** So does anything only some people need.
- **Show a control when it can be used.** A download button appears when there is a file. A choice nobody made yet is not preselected.
- **Surfaces nest one way,** for example card, then panel, then tile, and corners get smaller with each step.

## Parts that wrap anything

Make parts that take `children`, so people and agents can put anything inside and still get the frame, the states and the names for free:

```tsx
<Block title="Notes" icon={NotesIcon} state={{ is: "loading" }} skeleton={<RowsSkeleton />}>
  <AnythingYouLike />
</Block>
```

- `state` is one value with a few allowed shapes (`loading`, `empty`, `error`, `partial`, `ready`), not three booleans that can disagree.
- The block catches a crash inside it, so one broken part does not take the page down.
- A scaffold command (`new part Name`) writes the part, its loading outline, its test and its gallery entry. People then never start from an empty file.

## Rules

- No new colours, font sizes or spacing values outside the tokens without saying why.
- No layout shift on load: reserve space for images and async content.
- Never edit generated component files (shadcn copies, for example). Wrap them, or change a token.
- When the user shows a picture, name the two or three things to take from it (frame, spacing, hierarchy) and build those. Do not copy another product's brand or art.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "UI built"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
