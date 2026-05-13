# urlsmith SPEC

## Goal

Build urlsmith, a local URL normalization, deduplication, and classification CLI for reconnaissance workflows.

The tool reads URLs, normalizes them, removes duplicates, extracts parameters, classifies endpoint types, and outputs structured results.

---

## Milestone 1: MVP

Implement only Milestone 1.

### CLI

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--url` | `-u` | — | URL argument (repeatable). |
| `--input` | `-i` | — | Read URLs from a text file (one per line). |
| `--output` | `-o` | stdout | Write results to a file. |
| `--format` | — | `jsonl` | `jsonl` or `txt`. |
| `--dedupe-mode` | — | `exact` | `exact` (full normalized URL) or `shape` (scheme/host/path + query keys only). |
| `--keep-tracking` | — | off | Keep known tracking query parameters (stripped by default). |
| `--include-duplicates` | — | off | Emit every input row; set `duplicate` when the dedupe key repeats. When off, only the first occurrence per key is emitted. |

Input is collected from all of: `-u` (any number), `-i` files, and stdin when not a TTY. At least one URL line must be provided.

### Normalization

- Scheme and host lowercased; default HTTP/HTTPS ports removed (`:80`, `:443`).
- Fragment (`#...`) removed.
- Query parameters sorted lexicographically by key (then value).
- Known tracking parameters removed unless `--keep-tracking`.
- Path slash runs collapsed (except the scheme `://` separator).
- Markdown link patterns `[label](url)` yield the URL inside parentheses when cleaning input lines.
- Protocol-relative URLs (`//host/path`) are interpreted as `https://`.

### Deduplication

- **exact**: dedupe key is the full normalized URL string.
- **shape**: dedupe key is `scheme://host/path` plus sorted distinct query **keys** (values ignored).

### JSONL record schema

Each line is one JSON object with exactly these fields:

| Field | Type | Description |
|-------|------|-------------|
| `tool` | string | Always `urlsmith`. |
| `input` | string | Source URL text that was parsed for this row. |
| `url` | string | Normalized URL; empty when invalid. |
| `scheme` | string | |
| `host` | string | |
| `path` | string | |
| `params` | array of string | Sorted query **parameter names** after normalization. |
| `param_count` | integer | Count of names in `params`. |
| `shape` | string | Dedupe “shape” URL: path plus `?` and each key with an empty value (e.g. `https://example.com/login?a=&b=`). |
| `tags` | array of string | Classification tags (see below). |
| `duplicate` | boolean | True when this dedupe key repeated earlier and `--include-duplicates` is set. |
| `timestamp` | string | UTC time in `YYYY-MM-DDTHH:MM:SSZ` format. |
| `error` | string | Empty on success; otherwise a short error message. |

### Classification tags (non-exclusive)

Includes `api`, `admin`, `auth`, `login`, `logout`, `signup`, `password-reset`, `graphql`, `swagger`, `static`, `javascript`, `css`, `image`, `document`, `archive`, `backup`, `config`, `parameterized`, `interesting`, and others as implemented.

---

## Input Modes

### Single URL

```bash
urlsmith -u "https://example.com/login?b=2&a=1"
```

### File input

```bash
urlsmith -i urls.txt
```

### Stdin

```bash
cat urls.txt | urlsmith
```
