---
name: mnc-graphics
description: 'Make small procedural graphics for 404, empty, no results, error, offline, no access and all-done screens: one seeded dot field around the feature''s own icon, light enough to inline. Use when a screen has nothing to show, failed, or cannot be reached.'
---

# Graphics for the quiet moments

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

Screens with nothing on them are still screens. Each needs three things: a small picture, one plain sentence, and the way forward.

## Procedure

1. List every such moment in the product. Go through them all; these are the ones people forget:

   | Moment | Say | Offer |
   |---|---|---|
   | 404 | There is no page at this address | Home and search |
   | Nothing here yet | What will appear, and what makes it appear | The action that creates the first one |
   | No results | Nothing matches the filters | Clear the filters |
   | All done | Nothing needs you | Nothing, or the next place to look |
   | Failed | What did not load, and that the rest is safe | Try again |
   | Offline | You are offline; what still works | Tries again by itself |
   | No access | Who can give access | Ask for it, or go back |
   | Crash | This part stopped working | Reload this part |

2. Generate the picture: `node templates/state-graphic.mjs --out <folder>`, or import `stateGraphic({ state, seed, glyph })`. The seed is the feature's name, so each screen gets its own field and always the same one. The glyph is the feature's own icon from `mnc-icons`.
3. Set its colours with the CSS variables listed in the file, so brand and dark theme follow the tokens.
4. Inline it in the page. It is one small SVG, with no request and no shift.
5. Look at all of them side by side, in both themes, at 375 px. They should read as one family, and you should be able to tell the states apart without the words.

## Rules

- The picture is quiet: no mascots, no jokes about the person's problem, no colour that competes with the action.
- It is decoration, so hide it from screen readers. The sentence carries the message. A failure that needs action uses `role="alert"`.
- Small places, such as a card in a board, get the sentence and the button without the picture.
- A server's 404 page also answers with status 404.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "graphics made"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
