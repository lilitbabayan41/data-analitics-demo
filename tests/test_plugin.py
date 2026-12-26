from pathlib import Path

from src.package_plugin import OUTPUT, build


def contents(folder: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(folder)): p.read_bytes()
        for p in folder.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def test_committed_plugin_is_up_to_date(tmp_path: Path) -> None:
    build(tmp_path / "plugin")
    assert contents(tmp_path / "plugin") == contents(OUTPUT)
