#!/bin/bash
# Stop hook: run the tests when Claude finishes and code has uncommitted changes.
# Exit code 2 sends the failures back to Claude.
active=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("stop_hook_active", False))')
[ "$active" = "True" ] && exit 0 # already sent back once: do not loop

cd "$CLAUDE_PROJECT_DIR" || exit 0
pytest="$CLAUDE_PROJECT_DIR/.venv/bin/pytest"
[ -x "$pytest" ] || exit 0
git status --porcelain --untracked-files=all 2>/dev/null | grep -qE '\.(py|sql)"?$' || exit 0

if ! output=$("$pytest" -q 2>&1); then
  echo "Tests failed:" >&2
  echo "$output" | tail -n 30 >&2
  exit 2
fi
exit 0
