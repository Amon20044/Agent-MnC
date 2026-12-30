---
name: mnc-frontend-a11y
description: 'Fix accessibility issues to WCAG 2.2 AA (semantics, labels, keyboard, focus, contrast, motion) and add display settings: text size, easy reading, more contrast, less motion. Use when axe or a review finds issues, when building forms, dialogs and menus, or when people need to adjust how the product looks and reads.'
---

# Accessibility

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

## Fix issues

1. Run axe-core inside ego lite (`mnc-e2e` template `a11y.mjs`) and list issues by impact (critical, serious, moderate).
2. Fix in this order:
   1. native elements over ARIA (a `button`, not a `div` with a click handler);
   2. names: every input has a label, every icon button has an accessible name;
   3. keyboard: tab order follows the visual order; dialogs trap focus and return it on close; Escape closes; areas that scroll can be scrolled with the keyboard;
   4. focus: visible focus style on every control;
   5. contrast: fix tokens, not single components, and test every brand in both themes;
   6. motion: respect `prefers-reduced-motion`.
3. For custom widgets (combobox, tabs, menu), follow the WAI-ARIA Authoring Practices pattern for that widget.
4. Dragging is never the only way. A menu does the same: move, wider, taller.
5. Signing in must not need a memory test: allow paste and password managers in every field, codes included (WCAG 3.3.8).
6. Re-run axe and the keyboard pass. Record before and after counts in `.mnc/evidence/ui-review.md`.

## Display settings

Put them where people look for themselves: the account card at the foot of the menu. Keep the list short, show the result at once, save it on the device, and offer one Reset. `templates/display-settings.css` and `templates/display-settings.js` are a working start.

| Setting | Choices | How it works |
|---|---|---|
| Text size | Auto, small, medium, large, extra large | One multiplier on the type tokens. Auto keeps the size set in the person's browser. Row heights grow with it. Nothing goes under 12 px. |
| Easy reading | on or off | A plain typeface people already have, with more space between letters, words and lines, all three together |
| More contrast | on or off | Darker greys and lines. On by itself when the device asks (`prefers-contrast`). |
| Less motion | on or off | On by itself when the device asks. The switch can add to the device's wish, never take it away. |
| Theme, spacing | Auto plus two | Auto follows the device |

**About dyslexia fonts.** Be honest about them. A 2026 meta-analysis of 15 studies ([Azzarello et al.](https://strathprints.strath.ac.uk/97732/)) found no reliable effect on reading speed or accuracy. Evidence on spacing is mixed, and more letter space without more word space can slow people down. So build easy reading on spacing and plain letters. Offer a special font only as a preference, because some people like one.

## Rules

- Set the choices before first paint, or the page flashes.
- Test the largest text size with easy reading on at 375 px. If something is cut off there, the layout is wrong, not the setting.
- Tools find only part of the problems. Do the main task once without a mouse and once at 200% zoom.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "a11y fixed"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
