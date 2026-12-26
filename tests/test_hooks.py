import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".claude" / "hooks"


def run(script: str, event: dict, project: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(HOOKS / script)],
        input=json.dumps(event),
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(project)},
    )


def fake_project(path: Path, pytest_exit: int) -> Path:
    """A git project with a code change and a stand-in pytest."""
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    (path / "code.py").write_text("x=1\n")
    tool = path / ".venv" / "bin" / "pytest"
    tool.parent.mkdir(parents=True)
    tool.write_text(f"#!/bin/sh\necho 'one test failed'\nexit {pytest_exit}\n")
    tool.chmod(0o755)
    return path


def test_stop_hook_reports_failures_once(tmp_path: Path) -> None:
    project = fake_project(tmp_path, pytest_exit=1)
    failed = run("run_tests.sh", {"stop_hook_active": False}, project)
    assert failed.returncode == 2
    assert "one test failed" in failed.stderr
    assert run("run_tests.sh", {"stop_hook_active": True}, project).returncode == 0


def test_stop_hook_passes_when_tests_pass(tmp_path: Path) -> None:
    project = fake_project(tmp_path, pytest_exit=0)
    assert run("run_tests.sh", {}, project).returncode == 0


def test_format_hook_formats_an_edited_file(tmp_path: Path) -> None:
    tool = tmp_path / ".venv" / "bin" / "ruff"
    tool.parent.mkdir(parents=True)
    tool.symlink_to(shutil.which("ruff") or ROOT / ".venv" / "bin" / "ruff")
    target = tmp_path / "code.py"
    target.write_text("x=1\n")
    run("format.sh", {"tool_input": {"file_path": str(target)}}, tmp_path)
    assert target.read_text() == "x = 1\n"
