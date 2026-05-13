"""Serialize SPEC JSONL and plain-text URL lists."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from urlsmith.models import SpecRecord


def record_to_jsonl_line(rec: SpecRecord) -> str:
    """Single JSON object with stable key order."""
    data = rec.model_dump()
    return json.dumps(data, sort_keys=True, ensure_ascii=False) + "\n"


def records_to_txt(records: list[SpecRecord]) -> str:
    """One canonical URL per line; successful parses only; no duplicates unless emitted."""
    lines: list[str] = []
    for r in records:
        if r.url and not r.error:
            lines.append(r.url)
    return "\n".join(lines) + ("\n" if lines else "")


def write_output(content: str, output_file: str | None) -> None:
    if output_file:
        Path(output_file).write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)
