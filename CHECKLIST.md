# urlsmith Checklist

## Project

- [ ] SPEC.md exists
- [ ] AGENTS.md exists
- [ ] README.md exists
- [ ] .gitignore exists
- [ ] Tests exist

## CLI

- [ ] urlsmith --help works
- [ ] urlsmith --version works
- [ ] urlsmith -u URL works
- [ ] urlsmith -i urls.txt works
- [ ] cat urls.txt | urlsmith works
- [ ] --format jsonl works
- [ ] --format txt works
- [ ] --output works
- [ ] -o alias works
- [ ] --keep-tracking works
- [ ] --dedupe-mode exact works
- [ ] --dedupe-mode shape works
- [ ] --include-duplicates works

## Normalization

- [ ] scheme lowercased
- [ ] host lowercased
- [ ] default ports removed
- [ ] fragments removed
- [ ] query parameters sorted
- [ ] tracking parameters removed by default
- [ ] tracking parameters kept with --keep-tracking
- [ ] repeated slashes normalized
- [ ] Markdown URL input cleaned

## Deduplication

- [ ] exact dedupe works
- [ ] shape dedupe works
- [ ] duplicate flag works
- [ ] include duplicates works

## Classification

- [ ] API paths tagged
- [ ] admin paths tagged
- [ ] auth/login/logout paths tagged
- [ ] GraphQL tagged
- [ ] Swagger/OpenAPI tagged
- [ ] static JS/CSS/image tagged
- [ ] backup/archive/config tagged interesting

## Output

- [ ] JSONL records are valid JSON
- [ ] JSONL schema matches SPEC
- [ ] TXT contains normalized URLs only
- [ ] invalid URL errors handled


## Quality

- [ ] uv run pytest passes
- [ ] uv run ruff check . passes
- [ ] README has examples
- [ ] README has safety note
