"""Path/query classification tags per SPEC."""

from __future__ import annotations

from urllib.parse import unquote, urlparse


def _segments(path_lower: str) -> list[str]:
    return [s for s in path_lower.split("/") if s != ""]


def classify_url(canonical_url: str) -> list[str]:
    """Return sorted unique classification tags."""
    pr = urlparse(canonical_url)
    path = unquote(pr.path or "").lower()
    tags: set[str] = set()

    if pr.query:
        tags.add("parameterized")

    segs = _segments(path)
    head = segs[0] if segs else ""

    if head == "graphql":
        tags.update({"api", "graphql"})
    elif path.endswith("/swagger.json") or path.endswith("/openapi.json") or path.rstrip("/").endswith("/api-docs"):
        tags.update({"api", "swagger"})
    elif head == "admin":
        tags.add("admin")
    elif head == "login":
        tags.update({"auth", "login"})
    elif head == "logout":
        tags.update({"auth", "logout"})
    elif head in {"signup", "register"}:
        tags.update({"auth", "signup"})
    elif (
        head in {"reset-password", "forgot-password"}
        or segs[:2] == ["password", "reset"]
        or "/password/reset" in path
    ):
        tags.update({"auth", "password-reset"})
    elif head == "api":
        tags.add("api")

    if path.endswith(".js"):
        tags.update({"static", "javascript"})
    elif path.endswith(".css"):
        tags.update({"static", "css"})
    elif any(
        path.endswith(ext)
        for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico")
    ):
        tags.update({"static", "image"})
    elif any(path.endswith(ext) for ext in (".pdf", ".doc", ".docx", ".xls", ".xlsx")):
        tags.add("document")
    elif any(path.endswith(ext) for ext in (".zip", ".tar", ".gz", ".bak", ".backup")):
        tags.update({"archive", "backup", "interesting"})

    base = path.split("/")[-1]
    if path.endswith("/.env") or base == ".env" or base in ("config.json", "settings.json"):
        tags.update({"config", "interesting"})

    return sorted(tags)
