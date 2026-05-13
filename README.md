# urlsmith

Local URL **normalization**, **deduplication**, and **classification** for authorized reconnaissance workflows. It does not crawl sites, send probes, or execute exploits—it only transforms URL strings you supply.

## Safety

Use urlsmith only on targets you are permitted to test. The tool processes text you provide and writes structured output; it does not perform network operations.

## Install

From this directory:

```bash
uv sync
```

Or install into your environment:

```bash
uv pip install -e .
```

The console script `urlsmith` is provided via `[project.scripts]`.

## Usage

Single URL:

```bash
urlsmith -u "https://example.com/login?b=2&a=1&utm_source=x"
```

Input file (one URL or snippet per line):

```bash
urlsmith -i urls.txt -o normalized.jsonl
```

Stdin:

```bash
cat urls.txt | urlsmith --format txt
```

Repeatable `-u` / `-i`, optional `-o`, `--format jsonl|txt` (default **jsonl**), `--dedupe-mode exact|shape` (default **exact**), `--keep-tracking`, `--include-duplicates`, `-v` / `--verbose`, `--version`.

### Defaults

| Option | Default |
|--------|---------|
| `--format` | `jsonl` |
| `--dedupe-mode` | `exact` |
| `--keep-tracking` | off (tracking query params stripped) |
| `--include-duplicates` | off (emit first row per dedupe key only) |

## Output examples

**JSONL** (one object per line; keys sorted in each object):

```json
{"duplicate":false,"error":"","host":"example.com","input":"https://example.com/login?next=/dash&utm_source=newsletter","param_count":1,"params":["next"],"path":"/login","scheme":"https","shape":"https://example.com/login?next=","tags":["login","parameterized"],"timestamp":"2026-01-01T12:00:00Z","tool":"urlsmith","url":"https://example.com/login?next=%2Fdash"}
```

**TXT**: one normalized URL per line (successful parses only).

## JSONL schema

See `SPEC.md` for the Milestone 1 field definitions.

## Examples bundle

`examples/sample_urls.txt` contains mixed Markdown and plain URLs for quick experiments:

```bash
urlsmith -i examples/sample_urls.txt -v
```

## Development

```bash
uv run pytest
uv run ruff check .
```

## Known limitations

- Only `http` and `https` URLs are accepted after normalization (bare hosts get `https://`).
- Classification uses path/query heuristics; false positives/negatives are expected.
- IPv6 URLs with zone identifiers may not normalize perfectly.
- “Shape” deduplication groups URLs that share scheme, host, path, and query **keys** (values ignored).
- Piped stdin uses a POSIX `select()` peek; non-interactive use on some platforms may require `-i` instead of a pipe.
