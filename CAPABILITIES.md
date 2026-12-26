# Claude Code capabilities used

| Capability | Where | Why | Evidence so far |
|---|---|---|---|
| Planning | `PLAN.md` | Agree on scope before code | Phases followed in order, one commit or more each |
| `CLAUDE.md` | Project root | Commands and conventions for every session | The file |
| Rules | `.claude/rules/` | Standards applied by file path | Four rule files |
| Permissions | `.claude/settings.json` | Deny edits to raw data | A test write to `data/raw/` was refused |
| Hook: protect | `.claude/hooks/protect_raw.py` | Block raw data edits with a reason | `tests/test_protect_raw.py` |
| Hooks: format, test | `.claude/hooks/*.sh` | Format after edits, test when Claude finishes | `tests/test_hooks.py` |
| Skills | `.claude/skills/` | `/validate-domain`, `/safety-summary` | Written; try before presenting |
| Subagent: reviewer | `.claude/agents/analysis-reviewer.md` | Review of the analysis SQL | Found 3 fatal events not counted as serious, false 0% lab shifts, zeros loaded as 5.4e-79 |
| Subagent: checker | `.claude/agents/data-quality-checker.md` | Independent data check | Written; try before presenting |
| MCP | `.mcp.json` (DuckDB, read-only) | Ask the database questions in plain English | Configured; approve and try in a new session |
| Browser preview | `.claude/launch.json` | Claude checks its own UI | Found cut-off values on two pages |
| Headless mode | `src/report.py` (`claude -p`, no tools) | Scripted report | Code written; needs a signed-in terminal |
| Code review | `/code-review medium src sql app` | Find bugs before presenting | 7 findings, all fixed: missing severity counted as mild, impossible dates not flagged, blank height chart and others |
| Plan mode | `docs/review_fix_plan.md` | Agree on the fixes before any edit | Plan approved, then applied |
| Memory | Claude Code's project memory, outside the repository | Keep a working preference between sessions | Saved: do one plan phase, then stop. Recall in a new session not yet tried |
| Plugin | `plugin/` | Reuse in another project | `claude plugin validate` passes |

## Lessons

- Check results against a second source. The ADaM comparison showed that the
  views grouped 12 subjects differently from the study.
- A separate reviewer finds what the author misses.
- Keep source data read-only. The person runs the download.
