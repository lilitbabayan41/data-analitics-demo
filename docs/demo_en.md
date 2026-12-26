# Demo script (about 5 minutes)

A training demo on the public CDISC pilot study (CDISCPILOT01). Not a source of clinical findings.

## Setup

In the project folder, run:

```bash
~/Library/Python/3.9/bin/uv run streamlit run app/Home.py
```

Open http://localhost:8501 in the browser.

## 1. Overview (1 minute)

- Show the subject counts: 306 screened, 254 treated (86 placebo, 84 low dose, 84 high dose).
- Scroll down to **Disposition**.

Say: "About half of each active arm left because of adverse events, against about 9% on placebo."

## 2. Adverse events (1 minute)

- Show the chart of the most frequent events.
- Tick **Serious or fatal only**.

Say: "Skin events are more frequent on the drug. The rates are not adjusted for exposure, and no statistical test was done."

## 3. Labs and vitals (30 seconds)

- On the **Labs** tab, show the mean by visit and the **Shifts after baseline** table.

## 4. Data quality (1 minute)

- In **Severity**, choose `error`.
- Show the three records: a fatal outcome (`AESDTH = Y`) on an event not marked serious (`AESER = N`).

Say: "Info items are observations, not errors."

## 5. Patient profile (1 minute)

- In **Subject**, choose `01-701-1211`, one of the three subjects from the previous step.
- Show the timeline: dosing, adverse events, out-of-range labs.

Say: "Partial dates are never filled in. Those events stay in the table and are not drawn."

## 6. Claude Code (30 seconds)

- Open `CAPABILITIES.md` and show the capability table.

Say: "All tests passed, yet the second reviewer and `/code-review` still found errors."
