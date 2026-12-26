# Claude Code capabilities used

| Capability | Where | Why | Evidence |
|---|---|---|---|
| Plan mode / planning | `PLAN.md` | Agree on scope before code | The plan file |
| `CLAUDE.md` | Project root | Commands and conventions for every session | The file |
| Rules | `.claude/rules/` | Standards applied by file path | Four rule files |
| Permissions | `.claude/settings.json` | Deny edits to raw data | Deny rules |
| Hooks | `.claude/hooks/protect_raw.py` | Block raw data edits with a reason | `tests/test_protect_raw.py` |
| MCP | `.mcp.json` (DuckDB, read-only) | Ask the database questions in plain English | Configured, not yet tried in a session |
| Skill | `.claude/skills/validate-domain/` | One command to check a domain and explain findings | `/validate-domain AE`, not yet tried in a session |
| Subagent | `.claude/agents/data-quality-checker.md` | Independent check with its own context | Not yet tried in a session |
