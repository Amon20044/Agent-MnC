# Patterns worth reusing

Each one is a shape, not a style. Take the look from the project's tokens and its `design.rules.json`, which win over anything here.

## App frame

- A quiet menu on the left, one light page beside it. The page scrolls, the frame does not.
- Menu: logo, search with its shortcut, groups split by a thin line, then notifications and the account card at the foot.
- "You are here" shows in more than colour, the same way in every menu and tab row.
- Counts show only work waiting on this person, and vanish at zero.
- On a phone: a bar at the bottom with three or four places and "More". The chosen one shows its name. Every item has an accessible name. Notifications carry a small count.
- The menu folds to icons with tooltips. Remember the choice.

## Number card

See `mnc-dashboard`, `references/number-card.md`.

## Block that wraps anything

- Props: `title`, `icon`, `info`, `actions`, `state`, `skeleton`, `children`.
- It draws the frame, the heading, the states and a crash guard. What goes inside does not know about any of them.
- Lists, charts, forms and assistant answers all go in the same block, so a new feature looks right on its first day.

## Loading

- An outline in the shape of what is coming, at the same size. One light moves through all of them.
- One spoken message ("Loading orders by month"), not one per bar.
- On refresh keep the old content, slightly dimmed. Show an outline only when there is nothing yet.

## Settings in the account card

- The account card opens a short panel: theme, text size, spacing, then the switches for reading, contrast and motion.
- Changes apply at once. There is no Save button. Reset appears when something was changed.
- Details in `mnc-frontend-a11y`.

## Sign-in

- One column, one main button, nothing else asking for attention.
- Correct `autocomplete` values: `username`, `current-password`, `new-password`, `one-time-code`. Paste and password managers always work.
- A show-password button. Errors sit under the field, in words, and are announced.
- The same answer whether or not the account exists, so the form does not reveal who has one.
- After a mistake, keep what they typed (never the password) and put focus on the field to fix.

## Code entry

- One real input drawn as separate boxes. Paste fills all of them, and a phone can offer the code from the message.
- `inputmode="numeric"`, `autocomplete="one-time-code"`, one label for the whole code.
- Submit by itself when the last digit is in, but never lock the form. A wrong code clears the boxes, says so and keeps focus.
- "Send a new code" with a visible wait.

## Lists and tables

- The first column is the name people look for. Numbers line up on the right with equal-width digits.
- The whole row is the link. A wide table scrolls inside its own named region, which the keyboard can reach.
- Hide a column that says the same thing in every row.

## Things that cannot be undone, and things that can

- Prefer a change that can be reversed, with Undo, over a "Are you sure?" question.
- Something switched off stays visible in grey with the way to bring it back.
