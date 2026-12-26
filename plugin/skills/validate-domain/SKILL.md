---
name: validate-domain
description: Run data quality checks on one SDTM domain (DM, AE, LB, VS, EX, DS) or all of them, and explain the findings. Use when asked to validate, QC or check study data.
argument-hint: "[DM|AE|LB|VS|EX|DS]"
---
# Validate a domain

Requested domain: `$ARGUMENTS` (empty means all domains).

1. Run the checks. Add the domain only if it is one of the six listed above.

   ```bash
   ~/Library/Python/3.9/bin/uv run python -m src.quality $ARGUMENTS
   ```

2. For each check with findings, look at up to five examples in `dq.issues`.
   Open the database read-only.
3. Report:
   - a table of check, severity and count
   - for each check, one example and what it most likely means
   - what a data manager should query, listing errors first

Rules:
- Never change the data to remove a finding.
- `info` findings are not errors. A lab value outside its range is a clinical
  observation, and an event before the first dose can be valid history.
- Say when something was not checked. `VS` has no reference ranges.
