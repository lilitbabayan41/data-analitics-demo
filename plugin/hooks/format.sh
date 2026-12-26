#!/bin/bash
# PostToolUse hook: format the Python file that was just edited.
file=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
ruff="$CLAUDE_PROJECT_DIR/.venv/bin/ruff"
case "$file" in
  "$CLAUDE_PROJECT_DIR"/*.py) [ -x "$ruff" ] && [ -f "$file" ] && "$ruff" format --quiet "$file" ;;
esac
exit 0
