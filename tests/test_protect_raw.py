import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "protect_raw.py"


@pytest.mark.parametrize(
    ("file_path", "exit_code"),
    [
        ("data/raw/dm.xpt", 2),
        (str(ROOT / "data" / "raw" / "new.csv"), 2),
        ("src/../data/raw/ae.xpt", 2),
        ("DATA/Raw/ae.xpt", 2),
        ("src/load.py", 0),
        ("data/raw_notes.md", 0),
    ],
)
def test_protect_raw(file_path: str, exit_code: int) -> None:
    event = {"tool_name": "Write", "tool_input": {"file_path": file_path}}
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(event),
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT)},
    )
    assert result.returncode == exit_code
