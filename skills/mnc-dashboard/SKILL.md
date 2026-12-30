---
name: mnc-dashboard
description: 'Design and build dashboards and charts that are honest and quick to read: number cards, funnels, trends, rankings, maps, tables, and boards people can rearrange. Use when building a dashboard, a report screen, a chart or a KPI card, or when a chart is hard to read.'
---

# Dashboards and charts

> Department: **Frontend** · Phase: `build` · Part of [Agent MNC](https://github.com/Amon20044/agent-MnC)

A dashboard answers "what needs me now?" first and "how are we doing?" second.

## Procedure

1. List the decisions people make here. Each number or chart must serve one. Drop the rest.
2. Order the page: what needs a person today, then this period against the last one, then the charts.
3. Pick the form by the question:

   | Question | Form |
   |---|---|
   | How many right now? | Number card |
   | Where do people drop out? | Funnel, with the biggest drop named in words |
   | Is it going up? | Line, same time last period behind it |
   | Which is biggest? | Ranked bars with names on the left |
   | What is it made of? | One split bar with a list. Not a pie with many slices |
   | When is best? | Columns by hour or a heat table |
   | Where? | A real map of the area you serve, beside a ranked list |
   | Exact values? | Table |

4. Build number cards from `references/number-card.md`.
5. Give every chart: a plain title, a sentence for screen readers, a table view of the same numbers, a legend when there are two or more series, and all five states.
6. Colour by job: one hue for amounts, a fixed order of hues for categories, and red, amber and green for state only. Check the category colours for colour blindness with a tool, not by eye.
7. Boards people can change: drag, resize, add, remove and reset. Everything works from a menu too. Save the layout on the device with a version number, and ignore a saved layout you cannot read.
8. Run `mnc-ux-review`, with long names, zeros and one very large number in the data.

## Honest charts

- Bars start at zero. One scale per chart, never two.
- A line goes through the real values. A loose, extra smooth curve invents highs and lows; keep it for small decorative graphs with no axis.
- A share of a tiny number is written as a count: "2 of 3", not "67%".
- If a later stage is larger than the one before, show it and say why. Do not trim it.
- When a refresh fails, keep the old numbers and say how old they are.
- Sample data is labelled as sample data on the screen.

## Rules

- Filters live in the address, so a view can be sent to someone.
- Three filters or fewer in sight.
- Map shapes come from an official public source. Simplify them and load them only where they are shown.

## Log it

Run these after the work, so the ledger and the event log stay true:

```bash
mnc event frontend build "dashboard built"
```

If `mnc` is not on your PATH, use `python3 ~/.mnc/bin/mnc.py` (Windows: `py %USERPROFILE%\.mnc\bin\mnc.py`).
