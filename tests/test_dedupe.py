"""Tests for deduplication keys and modes."""

from __future__ import annotations

from urlsmith.normalization import dedupe_key_shape, normalize_url


def test_exact_vs_shape_same_query_values() -> None:
    a, _, keys_a = normalize_url("https://ex.com/a?id=1", keep_tracking=False)
    b, _, keys_b = normalize_url("https://ex.com/a?id=2", keep_tracking=False)
    assert a != b
    assert keys_a == keys_b
    assert dedupe_key_shape(a, keys_a) == dedupe_key_shape(b, keys_b)


def test_shape_diff_paths() -> None:
    u1, _, k1 = normalize_url("https://ex.com/a", keep_tracking=False)
    u2, _, k2 = normalize_url("https://ex.com/b", keep_tracking=False)
    assert dedupe_key_shape(u1, k1) != dedupe_key_shape(u2, k2)
