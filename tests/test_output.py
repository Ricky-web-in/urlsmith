"""Tests for JSONL / TXT emission."""

from __future__ import annotations

import json

from urlsmith.models import SpecRecord
from urlsmith.output import record_to_jsonl_line, records_to_txt


def test_jsonl_roundtrip() -> None:
    rec = SpecRecord(
        tool="urlsmith",
        input="https://a.com",
        url="https://a.com/",
        scheme="https",
        host="a.com",
        path="/",
        params=[],
        param_count=0,
        shape="https://a.com/",
        tags=["api"],
        duplicate=False,
        timestamp="2026-01-01T12:00:00Z",
        error="",
    )
    line = record_to_jsonl_line(rec)
    data = json.loads(line.strip())
    assert data["url"] == "https://a.com/"
    assert data["tags"] == ["api"]
    assert data["params"] == []


def test_txt_skips_errors_and_only_urls() -> None:
    bad = SpecRecord(
        tool="urlsmith",
        input="not a url",
        timestamp="2026-01-01T12:00:00Z",
        error="missing host",
    )
    good = SpecRecord(
        tool="urlsmith",
        input="https://z.com",
        url="https://z.com/",
        scheme="https",
        host="z.com",
        path="/",
        params=[],
        param_count=0,
        shape="https://z.com/",
        tags=[],
        duplicate=False,
        timestamp="2026-01-01T12:00:00Z",
        error="",
    )
    txt = records_to_txt([bad, good])
    assert txt.strip() == "https://z.com/"
    assert "[" not in txt
    assert "&amp;" not in txt
