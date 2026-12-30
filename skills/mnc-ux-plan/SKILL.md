---
name: mnc-ux-plan
description: 'Plan a user journey as the smallest set of screens and show it as one HTML page people can open. Use only when the user asks to plan, map or sketch the UX or a user journey. Do not use for ordinary UI work.'
---

# Plan the UX

> Department: **Frontend** · Phase: `plan` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

Only when asked. For ordinary UI work go straight to `mnc-frontend-ui`.

## Procedure

1. Write down the person, what they came to do, and how they know it worked. If you cannot, ask one question.
2. Draw the shortest path that works. For each step: what they see, the one decision, what happens next. Then cut steps: merge, prefill, or decide for them with a way to change it.
3. Add the paths people really take: nothing there yet, a mistake, coming back later, no connection, a phone, and a keyboard only.
4. Make one self-contained HTML file with the journey as a row of simple screens, using the project's tokens. No build step and nothing loaded from outside. Real words, made-up data.
5. If the agent can publish a private page (an artifact), offer that version too. Never publish it more widely without a yes.
6. End with the open questions and the one decision you need. Build nothing until they answer.

## Rules

- Minimal: if a screen can be a line in another screen, it is.
- Mark guesses as guesses. Say what you did not check with real people.
- Save the file to `.mnc/evidence/ux-plan.html`.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend plan "journey planned"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
