You are implementing a professional cybersecurity reconnaissance helper tool .

Read these files first:

- SPEC.md
- AGENTS.md
- CHECKLIST.md

Task:

Implement Milestone 1 of urlsmith.

Important:

- Implement only what is listed in SPEC.md.
- Use Python.
- Use Typer for CLI.
- Use Pydantic if useful.
- Keep code modular.
- Add tests for URL normalization, query sorting, tracking parameter removal, default port removal, fragment removal, Markdown input cleanup, exact dedupe, shape dedupe, classification tags, JSONL output, TXT output, invalid URL handling, and CLI defaults.
- Add README.md with clear explanation, install instructions, usage examples, output examples, and safety note.
- Ensure CLI works as urlsmith.
- Run uv run pytest and fix failures.
- Run uv run ruff check . and fix issues.

Expected structure:

- src/urlsmith/__init__.py
- src/urlsmith/__main__.py
- src/urlsmith/cli.py
- src/urlsmith/models.py
- src/urlsmith/normalization.py
- src/urlsmith/classifier.py
- src/urlsmith/dedupe.py
- src/urlsmith/output.py
- src/urlsmith/runner.py
- tests/
- examples/
- README.md

At the end, summarize:

1. Files created/changed
2. How to install
3. How to run
4. How to test
5. Known limitations
