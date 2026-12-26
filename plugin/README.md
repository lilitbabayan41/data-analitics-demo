# clinical-qc plugin

Built by `python -m src.package_plugin`. Edit the files in `.claude/`, not here.

Try it in another project:

    claude --plugin-dir /path/to/plugin

- Hooks work in any project: they block edits to `data/raw/`, and format Python
  and run tests if the project has ruff and pytest in `.venv`.
- Skills and agents expect this project's layout (`src/`, `analytics` views).
- Do not load it inside the original project: the hooks would run twice.
