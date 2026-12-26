# Clinical Trial Safety & Data Quality Dashboard

Course project on the public CDISC pilot study (CDISCPILOT01). The full plan is in `PLAN.md`.
This is a training demo, not a source of clinical findings.

## Commands

`uv` is at `~/Library/Python/3.9/bin/uv` if it is not on PATH.

- Install: `uv sync`
- Test: `uv run pytest`
- Report: `uv run python -m src.report` (needs a logged-in `claude` CLI)
- Rebuild plugin after changing `.claude/`: `uv run python -m src.package_plugin`
- Lint and format: `uv run ruff check .` and `uv run ruff format .`
- UI (from Phase 4): `uv run streamlit run app/Home.py`

## Layout

- `data/raw/`: source `.xpt` files. Read-only, not committed.
- `data/clinical.duckdb`: database, not committed.
- `src/`: loading, quality checks, reports
- `sql/`: views and checks
- `app/`: Streamlit UI
- `tests/`: pytest

## Conventions

- Never edit files in `data/raw/`. Only `src/download.py` writes there.
- Never use company or patient data from work.
- Database schemas: `raw` (as loaded), `analytics` (views), `dq` (quality issues).
- The UI opens the database read-only.
- When a phase is done, tick it in `PLAN.md` and update `CAPABILITIES.md`.

@AGENTS.md
