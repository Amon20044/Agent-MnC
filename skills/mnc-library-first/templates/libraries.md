# Libraries

Task: <one line from the brief>
Checked: <YYYY-MM-DD>, live from the registries with `libs.py`

## Decisions

| Need | Already in the repo? | Picked | Version | Why this one | License | Docs read (llms.txt or versioned) |
|---|---|---|---|---|---|---|
| parse and format dates | no | date-fns | 4.x | most dependents of the three compared, released this year, tree-shakes | MIT | https://... |

## Candidates compared

<paste the libs.py tables here, one per need>

## Built from scratch

Only with a reason and the user's yes.

| Module | Folder | Why no library fits | User's yes (date and words) | isolation.py |
|---|---|---|---|---|
| slug | libs/slug/ | the two maintained options pull in 40 dependencies for a 20-line need | 2026-12-18 "yes, build it" | PASS |
