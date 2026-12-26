---
name: safety-summary
description: Summarize the safety results of the study by treatment arm. Use when asked for a safety summary, safety overview or what differs between arms.
argument-hint: "[focus, for example: skin events]"
---
# Safety summary

Optional focus: `$ARGUMENTS`

1. Get the totals:

   ```bash
   ~/Library/Python/3.9/bin/uv run python -m src.report --facts-only
   ```

2. Summarize in at most 200 words: population, discontinuations, adverse events
   by arm, then data quality points that affect how to read them.
3. If there is a focus, query `analytics.ae_incidence` read-only for it.

Rules:
- Give counts as n/N.
- Rates are not adjusted for exposure. Say so.
- No claims of statistical significance or causality.
- This is a training demo, not a source of clinical findings.
