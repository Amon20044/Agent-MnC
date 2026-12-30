---
name: mnc-motion
description: 'Add purposeful UI motion: one movement language, short and interruptible transitions, icons that answer when they become active, figures that roll, code entry and sign-in steps, with reduced-motion support and no layout jank. Use when adding animation, transitions or micro-interactions.'
---

# Motion with purpose

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

## Procedure

1. Name what the motion explains: where something came from, what changed, what is loading, where you are now. If it explains nothing, leave it out.
2. Pick the smallest tool that does it:
   - CSS transitions and keyframes for hover, press, fades and a moving "you are here" mark;
   - [Motion](https://motion.dev) (`motion`, MIT) for springs, exits and layout changes in React or Vue. Read its live docs first: https://motion.dev/llms.txt, and add `.md` to any docs URL.
3. Use one language everywhere: two or three durations and two easings, kept as tokens. 100 to 200 ms for small feedback, 200 to 400 ms for larger changes. Ease out when entering, ease in when leaving. Nothing in a work tool loops for show.
4. Animate `transform` and `opacity`, so the browser does not lay the page out again.
5. Make it interruptible: a second press goes to the new target at once and never queues.
6. Respect reduced motion in both places. CSS:
   ```css
   @media (prefers-reduced-motion: reduce) {
     * { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
   }
   ```
   Motion ignores the device setting until you turn it on (its default is `"never"`): wrap the app in `<MotionConfig reducedMotion="user">`. If the product has its own "less motion" switch, pass `"always"` when it is on.
7. Check that CLS stays under 0.1, with the numbers from the `a11y.mjs` template in `mnc-e2e` or the browser's performance panel.

## Patterns with a template

| Pattern | Template | What matters |
|---|---|---|
| A figure whose digits roll to the new value | `templates/rolling-number.tsx` | Screen readers get the plain number once. Digits keep their width. Motion's own `AnimateNumber` is paid; this one is not. |
| One-time code entry | `templates/one-time-code.tsx` | One real input ([input-otp](https://input-otp.rodz.dev)), so pasting and the phone's code suggestion work. |
| Sign-in or setup steps | `templates/steps.tsx` | The new step can be used at once while the old one leaves. Focus moves to the new heading. |
| An icon that answers when it becomes active | `mnc-icons` | One detail plays once, in under half a second. |

The templates are starting points: move their numbers into your tokens.

## Rules

- No motion that blocks input or delays content the user asked for.
- Never let motion carry a message alone. The words are there too.
- Watch the bundle. Motion's guide says the `motion` component loads about 33 kB at first and `LazyMotion` with `m` just over 5 kB. For one fade, use CSS.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "motion added"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
