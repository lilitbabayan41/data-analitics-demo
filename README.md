# Clinical Trial Safety & Data Quality Dashboard

A data analytics course project on the public CDISC pilot study (`CDISCPILOT01`),
built with Claude Code. It loads SDTM data into DuckDB, checks its quality,
analyzes safety by treatment arm and shows the results in a Streamlit app.

**Training demo only. Not a source of clinical findings.**

![Study overview](docs/screenshots/overview.jpg)

## Video and slides

| | English | Armenian |
|---|---|---|
| Video (1 minute) | [Watch](docs/demo_video.mp4) | [Watch](docs/demo_video_hy.mp4) |
| Slides | [Open](https://claude.ai/artifact/Vp26MCTXrKHYRXw63dgcC4) | [Open](https://claude.ai/artifact/YbfotFNRNjxMNiXGMxdAcv) |
| Live demo script | [Read](docs/demo_en.md) | [Read](docs/demo_hy.md) |

The Armenian video has Armenian captions with English narration.

## Setup

You need [uv](https://docs.astral.sh/uv/). Run these from the project folder.

```bash
uv sync
uv run python src/download.py          # six SDTM files, about 60 MB
uv run python src/download.py --adam   # two ADaM files, only for checking
uv run python -m src.load              # data into DuckDB
uv run python -m src.quality           # quality checks
uv run python -m src.build             # analysis views
uv run streamlit run app/Home.py       # http://localhost:8501
```

The data comes from
[cdisc-org/sdtm-adam-pilot-project](https://github.com/cdisc-org/sdtm-adam-pilot-project).
It is not committed here. Check that repository for its terms of use.

## Other commands

| Command | Does |
|---|---|
| `uv run pytest` | Tests. Some are skipped without the database. |
| `uv run python -m src.reconcile` | Compares totals with ADaM |
| `uv run python -m src.report` | Weekly report; needs a signed-in `claude` CLI |
| `uv run python -m src.package_plugin` | Rebuilds `plugin/` |

## Pages

| Adverse events | Data quality |
|---|---|
| ![Adverse events](docs/screenshots/adverse_events.jpg) | ![Data quality](docs/screenshots/data_quality.jpg) |

**Patient profile**

![Patient profile](docs/screenshots/patient.jpg)

Also: labs and vital signs, with trends, shifts and out-of-range values.

## Results

- 306 subjects screened, 254 treated.
- Subject and adverse event totals by arm match ADaM `ADSL` and `ADAE`.
- 3 fatal events are recorded as not serious.
- `DM.ACTARM` shows 12 high dose subjects with low dose, while ADaM analyzes
  them as high dose. The app follows ADaM.

## Limits

- Rates are not adjusted for exposure, and there are no statistical tests.
- Vital signs have no reference ranges.
- Lab results recorded as "below X" are left out of numeric summaries.
- Events have no cut-off after the last dose.

## Layout

`src/` loading, checks and reports · `sql/` analysis views · `app/` UI ·
`tests/` · `.claude/` rules, skills, agents and hooks · `plugin/` packaged copy

See [CAPABILITIES.md](CAPABILITIES.md) for how Claude Code was used.
