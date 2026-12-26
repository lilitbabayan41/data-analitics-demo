"""PreToolUse hook: block file edits inside data/raw/."""

import json
import os
import sys
from pathlib import Path


def is_protected(file_path: str, project_dir: str) -> bool:
    # casefold: the default macOS file system ignores case
    raw = str((Path(project_dir) / "data" / "raw").resolve()).casefold()
    target = str((Path(project_dir) / file_path).resolve()).casefold()
    return target == raw or target.startswith(raw + os.sep)


def main() -> int:
    event = json.load(sys.stdin)
    tool_input = event.get("tool_input", {})
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path")
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd", ".")

    if file_path and is_protected(file_path, project_dir):
        print("Blocked: data/raw/ is read-only source data.", file=sys.stderr)
        return 2  # exit code 2 blocks the tool call
    return 0


if __name__ == "__main__":
    sys.exit(main())
