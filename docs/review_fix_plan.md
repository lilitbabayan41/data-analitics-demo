# Fix the code review findings and record plan mode, /code-review and memory

## Context
`/code-review medium src sql app` reported 7 findings. You asked for real examples of plan mode,
code review and memory in the capability list. This plan fixes the findings, so the three
examples form one story: review, plan, approve, fix.

## Changes (each with a test)

| # | Problem | Fix | Files |
|---|---|---|---|
| 1 | Missing AE severity counts as MILD | Map MILD explicitly; anything else is `NOT RECORDED`. Show that category in the severity chart | `sql/analytics/04_adverse_events.sql`, `app/pages/adverse_events.py` |
| 2 | Impossible and partial end dates not flagged | New `invalid_date` error for start and end dates; `partial_date` covers end dates too | `src/quality.py` (`checks`, `full_date`, `DATE_PAIRS`) |
| 3 | Height change from baseline is a blank chart | Show "No baseline recorded for this vital sign" when no rows remain | `app/pages/labs_vitals.py` |
| 4 | Partial first dose date silently drops AEs | New `no_first_dose` error for a subject in `EX` without any complete start date | `src/quality.py` (`ex` checks) |
| 5 | `build` or `quality` before `load` leaves an empty database | One shared `require_loaded()` that stops with a clear message without creating the file | `src/load.py`, `src/build.py`, `src/quality.py` |
| 6 | Comparison labels planned arm as actual | Label rows `N vs TRT01A` and `N vs TRT01P` | `src/reconcile.py` |
| 7 | Required `ACTARM` footnote missing | Add one sentence to the page header | `app/common.py` |

For #4 the dashboard numbers do not change: the problem is flagged, no date is guessed.

## Record
- `CAPABILITIES.md`: add rows for plan mode (this plan), `/code-review` (7 findings and outcomes)
  and memory (the saved "one phase, then stop" preference, already written). State that memory
  recall in a new session has not been tried. Remove the "Not used" line.
- Save a copy of this plan as `docs/review_fix_plan.md`, as evidence for the presentation.
- Update the slide note on the deck that says these three were not used.

## Verification
- `uv run pytest`, `uv run ruff check .`
- `uv run python -m src.quality`: no new findings expected on the study data
- `uv run python -m src.build`, then `uv run python -m src.reconcile`: all rows `ok`
- Open the Adverse events and Labs and vitals pages in the browser pane
- Commit
