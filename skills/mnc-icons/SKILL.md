---
name: mnc-icons
description: 'Draw a custom icon set in one house style, with one small movement when an icon becomes active. Use when a product needs its own icons, when icons look mixed, or when navigation icons should answer a press.'
---

# House icons

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

## Do we need one?

Common signs (close, search, check, chevron) come from a library such as [Lucide](https://lucide.dev). Draw your own for the product's own ideas and for places people look at all day, such as the menu. Import both through one file, so one icon means one thing and you can swap any of them there.

## Procedure

1. Read the style from the project's design config. If there is none, set it once: grid (24 px), stroke width, line ends, corner size, and **one signature** taken from the brand's mark, such as one soft shape behind the lines.
2. Pick one clear picture of the thing or the action. If you must explain it, it is the wrong picture.
3. Draw inside the grid with a margin of about 2.5 px, at most five or so strokes, and 2 px between them, so it stays clear at 16 px.
4. Mark the one detail that moves: the check draws itself, the clock hand turns, the bell swings, the arrow rises. Pick from a short fixed list. `templates/icon-motion.css` has seven moves and the triggers.
5. Make every icon with one factory function whose type asks for the lines, the signature shape and the moving detail. A forgotten part then fails to compile.
6. Test the whole set: every icon has the signature shape once and at least one known move.
7. Look at it at real size, in light and dark, beside its neighbours. Same weight? Same visual size? Clear when you squint?

## When it moves

A place to start. The project's own rules decide how much moves.

| Moment | What happens |
|---|---|
| Rest | Quiet line icon, signature shape very faint |
| Pointed at | The shape moves into place |
| Becomes active, opens or is chosen | The shape takes the brand colour and the detail plays once, under half a second |
| Reduced motion | The end state shows at once |

## Rules

- An icon is decoration. The label beside it, or the button's accessible name, carries the meaning.
- Never put another company's logo or a lookalike in the set.
- No icon-only navigation without an accessible name, and show the names to people who turn on easy reading.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "icons drawn"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
