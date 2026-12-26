# Claude Code capabilities used

| Capability | Where | Why | Evidence |
|---|---|---|---|
| Plan mode / planning | `PLAN.md` | Agree on scope before code | The plan file |
| `CLAUDE.md` | Project root | Commands and conventions for every session | The file |
| Rules | `.claude/rules/` | Standards applied by file path | Four rule files |
| Permissions | `.claude/settings.json` | Deny edits to raw data | Deny rules |
| Hooks | `.claude/hooks/protect_raw.py` | Block raw data edits with a reason | `tests/test_protect_raw.py` |
| MCP | `.mcp.json` (DuckDB, read-only) | Ask the database questions in plain English | Configured, not yet tried in a session |
