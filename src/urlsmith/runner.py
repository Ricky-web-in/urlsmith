"""Orchestrate reading inputs, normalization, deduplication, and SPEC records."""

from __future__ import annotations

import select
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from urlsmith.classifier import classify_url
from urlsmith.dedupe import primary_key
from urlsmith.models import SpecRecord
from urlsmith.normalization import build_shape_url, extract_url_candidates, normalize_url


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def collect_lines(
    urls: list[str],
    input_files: list[str],
    stdin_text: str | None,
) -> list[str]:
    lines: list[str] = []
    for u in urls:
        lines.append(u)
    for path in input_files:
        lines.extend(Path(path).read_text(encoding="utf-8").splitlines())
    if stdin_text is not None:
        lines.extend(stdin_text.splitlines())
    return lines


def read_stdin_if_available() -> str | None:
    """Read piped stdin without blocking when nothing is actually piped in."""
    try:
        if sys.stdin.isatty():
            return None
    except OSError:
        return None
    try:
        readable, _, _ = select.select([sys.stdin], [], [], 0.0)
        if readable:
            return sys.stdin.read()
    except (ValueError, OSError):
        return None
    return None


def _param_names_sorted(params: dict[str, str]) -> list[str]:
    return sorted(params.keys(), key=lambda k: k.lower())


def build_records(
    lines: list[str],
    *,
    dedupe_mode: str,
    keep_tracking: bool,
    include_duplicates: bool,
) -> list[SpecRecord]:
    pending: list[SpecRecord] = []
    for line in lines:
        if not line.strip():
            continue
        for cand in extract_url_candidates(line, keep_tracking=keep_tracking):
            input_display = cand
            try:
                canonical, params, _qkeys = normalize_url(cand, keep_tracking=keep_tracking)
                pr = urlparse(canonical)
                names = _param_names_sorted(params)
                tags = classify_url(canonical)
                shape_val = build_shape_url(canonical, names)
                pending.append(
                    SpecRecord(
                        tool="urlsmith",
                        input=input_display,
                        url=canonical,
                        scheme=pr.scheme or "",
                        host=pr.hostname or "",
                        path=pr.path or "",
                        params=names,
                        param_count=len(names),
                        shape=shape_val,
                        tags=tags,
                        duplicate=False,
                        timestamp=utc_timestamp(),
                        error="",
                    )
                )
            except ValueError as exc:
                pending.append(
                    SpecRecord(
                        tool="urlsmith",
                        input=input_display,
                        timestamp=utc_timestamp(),
                        error=str(exc),
                    )
                )

    seen: set[str] = set()
    out: list[SpecRecord] = []
    for rec in pending:
        if rec.error or not rec.url:
            out.append(rec)
            continue

        key = primary_key(
            mode=dedupe_mode,
            canonical=rec.url,
            query_keys=sorted({p.lower() for p in rec.params}),
        )
        if include_duplicates:
            rec.duplicate = key in seen
            seen.add(key)
            out.append(rec)
        else:
            if key in seen:
                continue
            seen.add(key)
            out.append(rec)

    return out
