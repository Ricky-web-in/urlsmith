"""Integration tests for runner dedupe behavior."""

from __future__ import annotations

from unittest.mock import patch

from urlsmith.runner import build_records


def test_include_duplicates_marks_second() -> None:
    lines = ["https://example.com/a", "https://example.com/a"]
    recs = build_records(lines, dedupe_mode="exact", keep_tracking=False, include_duplicates=True)
    assert len(recs) == 2
    assert recs[0].duplicate is False
    assert recs[1].duplicate is True


def test_default_dedupe_drops_duplicate() -> None:
    lines = ["https://example.com/a", "https://example.com/a"]
    recs = build_records(lines, dedupe_mode="exact", keep_tracking=False, include_duplicates=False)
    assert len(recs) == 1


@patch(
    "urlsmith.runner.extract_url_candidates",
    return_value=["ftp://bad-url/path"],
)
def test_invalid_emitted_with_error(_mock: object) -> None:
    recs = build_records([":::bad"], dedupe_mode="exact", keep_tracking=False, include_duplicates=False)
    assert len(recs) == 1
    assert recs[0].error
