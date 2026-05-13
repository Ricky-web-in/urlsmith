"""URL normalization, HTML entity decoding, and URL extraction."""

from __future__ import annotations

import html
import re
from ipaddress import ip_address
from urllib.parse import ParseResult, parse_qsl, quote, unquote, urlencode, urlparse, urlunparse

# Common tracking / analytics query keys (lowercase for comparison).
TRACKING_PARAMS: frozenset[str] = frozenset(
    {
        "_ga",
        "_gl",
        "clid",
        "dclid",
        "fbclid",
        "gclid",
        "gclsrc",
        "igshid",
        "mc_cid",
        "mc_eid",
        "msclkid",
        "ref",
        "si",
        "utm_campaign",
        "utm_content",
        "utm_id",
        "utm_medium",
        "utm_source",
        "utm_term",
        "wickedid",
    }
)

_HTTP_START = re.compile(r"https?://", re.IGNORECASE)
_MARKDOWN_ANY = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def decode_html_entities(text: str) -> str:
    """Decode HTML entities (at minimum &amp; &lt; &gt; via html.unescape)."""
    return html.unescape(text)


def strip_markdown_noise(line: str) -> str:
    """Remove common Markdown emphasis characters around tokens."""
    s = line.strip()
    s = s.strip("*").strip("_").strip("`").strip()
    s = re.sub(r"^\++|\++$", "", s)
    return s.strip()


def _markdown_junk_in_canonical(canonical: str) -> bool:
    """True if path/query still contain Markdown link artifacts."""
    pr = urlparse(canonical)
    pth = unquote(pr.path or "")
    qry = unquote(pr.query or "")
    combined = pth + "?" + qry
    low = canonical.lower()
    if "](" in combined or "[[" in combined:
        return True
    if "%5d%28" in low or "%5D%28" in canonical:
        return True
    if "%5d" in low and "%28" in low:
        return True
    last_seg = pth.split("/")[-1]
    # Stray ')' without '(' in the same segment usually means Markdown debris (not Wiki "(foo)" titles).
    if ")" in last_seg and "(" not in last_seg:
        return True
    return False


def collapse_path_slashes(path: str) -> str:
    if not path or path == "/":
        return "/"
    collapsed = re.sub(r"/{2,}", "/", path)
    if not collapsed.startswith("/"):
        collapsed = "/" + collapsed
    return collapsed or "/"


def prepare_raw_url(raw: str) -> str:
    """Add scheme for bare hosts or protocol-relative URLs."""
    s = raw.strip()
    if not s:
        return s
    if s.startswith("//"):
        return "https:" + s
    pr = urlparse(s)
    if pr.scheme:
        return s
    if re.match(r"^[A-Za-z0-9._-]+(?::\d+)?(?:/|$)", s):
        return "https://" + s
    return s


def _format_netloc(pr: ParseResult) -> str:
    hostname = pr.hostname
    if not hostname:
        return ""

    try:
        ip_address(hostname)
        host_fmt = f"[{hostname}]"
    except ValueError:
        host_fmt = hostname.lower()

    port = pr.port
    if port is not None and (
        (pr.scheme.lower() == "http" and port == 80)
        or (pr.scheme.lower() == "https" and port == 443)
    ):
        port = None

    host_part = host_fmt
    if port is not None:
        host_part = f"{host_fmt}:{port}"

    userinfo = ""
    if pr.username is not None:
        userinfo = quote(pr.username, safe="")
        if pr.password is not None:
            userinfo += ":" + quote(pr.password, safe="")
        userinfo += "@"

    return userinfo + host_part


def normalize_url(raw: str, *, keep_tracking: bool) -> tuple[str, dict[str, str], list[str]]:
    """
    Return (canonical_url, parameters dict, sorted lowercase query key names).
    """
    raw = decode_html_entities(raw.strip())
    prepared = prepare_raw_url(raw)
    p = urlparse(prepared)

    scheme = (p.scheme or "").lower()
    if scheme not in {"http", "https"}:
        raise ValueError(f"unsupported scheme: {scheme or '(missing)'}")

    if not p.hostname:
        raise ValueError("missing host")

    netloc = _format_netloc(p)

    path_decoded = unquote(p.path or "")
    path_clean = collapse_path_slashes(path_decoded)
    path_encoded = quote(path_clean, safe="/@")

    pairs = parse_qsl(p.query, keep_blank_values=True)
    filtered: list[tuple[str, str]] = []
    for k, v in pairs:
        if not keep_tracking and k.lower() in TRACKING_PARAMS:
            continue
        filtered.append((k, v))

    filtered.sort(key=lambda kv: (kv[0].lower(), kv[1]))
    params: dict[str, str] = {}
    for k, v in filtered:
        params[k] = v

    query_keys = sorted({k.lower() for k in params})
    query_str = urlencode(list(params.items()), doseq=True)

    canonical = urlunparse((scheme, netloc, path_encoded, "", query_str, ""))
    return canonical, params, query_keys


def _trim_http_tail(line: str, start: int) -> str:
    """Slice from scheme start up to (but not including) whitespace."""
    tail = line[start:]
    for i, c in enumerate(tail):
        if c in " \t\r\n":
            return tail[:i]
    return tail


def peel_to_valid_http_url(tail: str, *, keep_tracking: bool) -> str | None:
    """Shorten from the right until normalize yields a clean http(s) URL."""
    chunk = tail.split("\n")[0].strip()
    while chunk:
        try:
            canonical, _, _ = normalize_url(chunk, keep_tracking=keep_tracking)
            if not _markdown_junk_in_canonical(canonical):
                return chunk
        except ValueError:
            pass
        chunk = chunk[:-1].rstrip(" \t)*\\]")
    return None


def extract_url_candidates(line: str, *, keep_tracking: bool) -> list[str]:
    """
    Prefer the first http(s) candidate that normalizes without Markdown junk.
    Order: raw https?:// scan (whitespace-delimited), Markdown (...) captures,
    then bare-host fallback.
    """
    line = decode_html_entities(line.strip())
    if not line:
        return []

    for m in _HTTP_START.finditer(line):
        tail = _trim_http_tail(line, m.start())
        cand = peel_to_valid_http_url(tail, keep_tracking=keep_tracking)
        if cand:
            return [cand]

    for m in _MARKDOWN_ANY.finditer(line):
        inner = m.group(1).strip()
        first_tok = inner.split()[0] if inner else ""
        if first_tok.lower().startswith(("http://", "https://")):
            cand = peel_to_valid_http_url(first_tok, keep_tracking=keep_tracking)
            if cand:
                return [cand]
        prepared = prepare_raw_url(first_tok)
        if prepared.startswith(("http://", "https://")):
            cand = peel_to_valid_http_url(prepared, keep_tracking=keep_tracking)
            if cand:
                return [cand]

    stripped = strip_markdown_noise(line)
    if not _HTTP_START.search(stripped):
        prepared = prepare_raw_url(stripped)
        if prepared.startswith(("http://", "https://")):
            cand = peel_to_valid_http_url(prepared, keep_tracking=keep_tracking)
            if cand:
                return [cand]
            try:
                canonical, _, _ = normalize_url(prepared, keep_tracking=keep_tracking)
                if not _markdown_junk_in_canonical(canonical):
                    return [prepared]
            except ValueError:
                pass

    return []


def shape_query_string(param_names: list[str]) -> str:
    """SPEC shape query: key= empty pairs, sorted by key (case-insensitive)."""
    if not param_names:
        return ""
    ordered = sorted(param_names, key=lambda k: k.lower())
    return "&".join(f"{k}=" for k in ordered)


def build_shape_url(canonical: str, param_names: list[str]) -> str:
    """Shape URL: scheme://host/path?a=&b= (keys only, empty values)."""
    pr = urlparse(canonical)
    base = urlunparse((pr.scheme, pr.netloc, pr.path, "", "", ""))
    qs = shape_query_string(param_names)
    if qs:
        return f"{base}?{qs}"
    return base


def dedupe_key_exact(canonical: str) -> str:
    return canonical


def dedupe_key_shape(canonical: str, query_keys: list[str]) -> str:
    pr = urlparse(canonical)
    base = urlunparse((pr.scheme, pr.netloc, pr.path, "", "", ""))
    if query_keys:
        return base + "?" + "&".join(query_keys)
    return base
