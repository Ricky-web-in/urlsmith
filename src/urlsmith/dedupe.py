"""Deduplication helpers selecting exact vs shape keys."""

from __future__ import annotations

from urlsmith.normalization import dedupe_key_exact, dedupe_key_shape


def primary_key(*, mode: str, canonical: str, query_keys: list[str]) -> str:
    if mode == "shape":
        return dedupe_key_shape(canonical, query_keys)
    return dedupe_key_exact(canonical)
