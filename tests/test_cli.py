"""CLI tests (defaults, aliases, Typer wiring)."""

from __future__ import annotations

import json
from unittest.mock import patch

from typer.testing import CliRunner

from urlsmith.cli import app


def test_help_exits_zero() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["--help"])
    assert r.exit_code == 0
    assert "-u" in r.stdout
    assert "urlsmith" in r.stdout
    assert "COMMAND" not in r.stdout


def test_version() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["--version"])
    assert r.exit_code == 0
    assert "urlsmith" in r.stdout


def test_defaults_match_spec_jsonl() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["-u", "https://example.com/a?utm_source=x"])
    assert r.exit_code == 0
    row = json.loads(r.stdout.strip().splitlines()[0])
    assert row["url"].startswith("https://example.com/")
    assert "utm_source" not in row["params"]
    assert row["tool"] == "urlsmith"


def test_u_o_aliases(tmp_path) -> None:
    out = tmp_path / "o.jsonl"
    runner = CliRunner()
    r = runner.invoke(
        app,
        ["-u", "https://ex.com/x", "-o", str(out), "--format", "jsonl"],
    )
    assert r.exit_code == 0
    assert out.read_text()


def test_input_file(tmp_path) -> None:
    p = tmp_path / "in.txt"
    p.write_text("https://a.com/one\nhttps://a.com/two\n", encoding="utf-8")
    runner = CliRunner()
    r = runner.invoke(app, ["-i", str(p)])
    assert r.exit_code == 0
    lines = r.stdout.strip().splitlines()
    assert len(lines) == 2


@patch(
    "urlsmith.cli.read_stdin_if_available",
    return_value="https://stdin.example/path\n",
)
def test_stdin_input(_mock_stdin: object) -> None:
    runner = CliRunner()
    r = runner.invoke(app, [])
    assert r.exit_code == 0
    row = json.loads(r.stdout.strip().splitlines()[0])
    assert row["url"].startswith("https://stdin.example/")


def test_dedupe_mode_shape() -> None:
    runner = CliRunner()
    r = runner.invoke(
        app,
        [
            "-u",
            "https://ex.com/z?id=1",
            "-u",
            "https://ex.com/z?id=2",
            "--dedupe-mode",
            "shape",
        ],
    )
    assert r.exit_code == 0
    lines = [json.loads(x) for x in r.stdout.strip().splitlines()]
    assert len(lines) == 1
