"""Build plugin/ from the skills, agents and hooks in .claude/. Safe to run again."""

import json
import shutil
import sys
from pathlib import Path

from src.load import ROOT

SOURCE = ROOT / ".claude"
OUTPUT = ROOT / "plugin"

MANIFEST = {
    "name": "clinical-qc",
    "version": "0.1.0",
    "description": "SDTM data quality and safety review: skills, agents and hooks",
}

README = """\
# clinical-qc plugin

Built by `python -m src.package_plugin`. Edit the files in `.claude/`, not here.

Try it in another project:

    claude --plugin-dir /path/to/plugin

- Hooks work in any project: they block edits to `data/raw/`, and format Python
  and run tests if the project has ruff and pytest in `.venv`.
- Skills and agents expect this project's layout (`src/`, `analytics` views).
- Do not load it inside the original project: the hooks would run twice.
"""


def command(interpreter: str, script: str, **extra: object) -> dict:
    run = f'{interpreter} "${{CLAUDE_PLUGIN_ROOT}}/hooks/{script}"'
    return {"type": "command", "command": run, **extra}


def hooks_config() -> dict:
    return {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Edit|Write|NotebookEdit",
                    "hooks": [command("python3", "protect_raw.py")],
                }
            ],
            "PostToolUse": [
                {"matcher": "Edit|Write", "hooks": [command("bash", "format.sh")]}
            ],
            "Stop": [{"hooks": [command("bash", "run_tests.sh", timeout=120)]}],
        }
    }


def build(output: Path = OUTPUT) -> None:
    if output.exists():
        shutil.rmtree(output)
    for folder in ("skills", "agents", "hooks"):
        shutil.copytree(
            SOURCE / folder,
            output / folder,
            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"),
        )
    (output / ".claude-plugin").mkdir()
    for path, data in (
        (output / ".claude-plugin" / "plugin.json", MANIFEST),
        (output / "hooks" / "hooks.json", hooks_config()),
    ):
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (output / "README.md").write_text(README, encoding="utf-8")


def main() -> int:
    build()
    print("Built plugin/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
