"""SPEC JSONL schema and integration checks."""

from __future__ import annotations

import json
import re
from unittest.mock import patch

from typer.testing import CliRunner

from urlsmith.cli import app
from urlsmith.runner import build_records

SPEC_FIELDS = frozenset(
    {
        "tool",
        "input",
        "url",
        "scheme",
        "host",
        "path",
        "params",
        "param_count",
        "shape",
        "tags",
        "duplicate",
        "timestamp",
        "error",
    }
)


def test_jsonl_has_exact_spec_fields() -> None:
    runner = CliRunner()
    r = runner.invoke(app, ["-u", "https://example.com/login?b=2&a=1"])
    assert r.exit_code == 0
    row = json.loads(r.stdout.strip().splitlines()[0])
    assert set(row.keys()) == SPEC_FIELDS
    assert row["tool"] == "urlsmith"
    assert row["input"].startswith("http")
    assert row["url"] == "https://example.com/login?a=1&b=2"
    assert row["params"] == ["a", "b"]
    assert row["param_count"] == 2
    assert row["shape"] == "https://example.com/login?a=&b="
    assert "parameterized" in row["tags"]
    assert "auth" in row["tags"]
    assert "login" in row["tags"]
    assert row["duplicate"] is False
    assert row["error"] == ""
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", row["timestamp"])


@patch(
    "urlsmith.runner.extract_url_candidates",
    return_value=["ftp://invalid.example/path"],
)
def test_invalid_url_spec_error_record(_mock: object) -> None:
    recs = build_records(["ignored"], dedupe_mode="exact", keep_tracking=False, include_duplicates=False)
    assert len(recs) == 1
    row = json.loads(json.dumps(recs[0].model_dump(), sort_keys=True))
    assert set(row.keys()) == SPEC_FIELDS
    assert row["url"] == ""
    assert row["error"] != ""
    assert row["tool"] == "urlsmith"


def test_txt_output_clean_urls_only() -> None:
    runner = CliRunner()
    r = runner.invoke(
        app,
        ["-u", "https://example.com/foo?x=1&amp;y=2", "--format", "txt"],
    )
    assert r.exit_code == 0
    out = r.stdout.strip()
    assert out.startswith("https://")
    assert "&amp;" not in out
    assert "[" not in out
