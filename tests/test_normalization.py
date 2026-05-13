"""Tests for URL normalization and Markdown cleanup."""

from __future__ import annotations

from urlsmith.normalization import extract_url_candidates, normalize_url, prepare_raw_url


def test_scheme_host_lowercased() -> None:
    url, _, _ = normalize_url("HTTPS://Example.COM/Path", keep_tracking=False)
    assert url.startswith("https://example.com/")


def test_default_https_port_removed() -> None:
    url, _, _ = normalize_url("https://example.com:443/foo", keep_tracking=False)
    assert ":443" not in url
    assert url.startswith("https://example.com/")


def test_default_http_port_removed() -> None:
    url, _, _ = normalize_url("http://example.com:80/foo", keep_tracking=False)
    assert ":80" not in url


def test_fragment_removed() -> None:
    url, _, _ = normalize_url("https://example.com/a#frag", keep_tracking=False)
    assert "#" not in url
    assert url.endswith("/a")


def test_query_sorted() -> None:
    url, params, keys = normalize_url("https://example.com/?b=2&a=1", keep_tracking=False)
    assert keys == ["a", "b"]
    assert list(params.keys()) == ["a", "b"]


def test_tracking_stripped_by_default() -> None:
    url, params, keys = normalize_url(
        "https://example.com/?a=1&utm_source=x&b=2",
        keep_tracking=False,
    )
    assert "utm_source" not in params
    assert keys == ["a", "b"]


def test_keep_tracking() -> None:
    _, params, keys = normalize_url(
        "https://example.com/?a=1&utm_source=z",
        keep_tracking=True,
    )
    assert "utm_source" in params
    assert "utm_source" in keys


def test_repeated_slashes_collapsed() -> None:
    url, _, _ = normalize_url("https://example.com/foo//bar///baz", keep_tracking=False)
    assert "//" not in url.replace("https://", "")


def test_protocol_relative() -> None:
    url, _, _ = normalize_url("//example.com/foo", keep_tracking=False)
    assert url.startswith("https://example.com/")


def test_bare_host_gets_https() -> None:
    assert prepare_raw_url("example.com/foo").startswith("https://")


def test_markdown_link_extracted() -> None:
    assert extract_url_candidates("[click](https://example.com/a)", keep_tracking=False) == [
        "https://example.com/a"
    ]


def test_dirty_richtext_markdown() -> None:
    got = extract_url_candidates("++**[example.com](http://example.com/path)**++", keep_tracking=False)
    assert got == ["http://example.com/path"]


def test_mixed_line_prefers_embedded_http_url() -> None:
    got = extract_url_candidates('see https://example.com/x not "whole line"', keep_tracking=False)
    assert got == ["https://example.com/x"]


def test_html_entities_amp_in_query() -> None:
    url, _, keys = normalize_url("https://example.com/login?b=2&amp;a=1", keep_tracking=False)
    assert keys == ["a", "b"]
    assert url == "https://example.com/login?a=1&b=2"


def test_nested_markdown_extracts_clean_url() -> None:
    messy = (
        "[[https://example.com/reset-password](https://example.com/reset-password)]"
        "(https://example.com/reset-password](https://example.com/reset-password))"
    )
    got = extract_url_candidates(messy, keep_tracking=False)
    assert got == ["https://example.com/reset-password"]
    canonical, _, _ = normalize_url(got[0], keep_tracking=False)
    assert "%5D" not in canonical.lower()
    assert "](" not in canonical
