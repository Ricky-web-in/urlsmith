"""Typer CLI for urlsmith."""

from __future__ import annotations

from typing import Annotated

import typer

from urlsmith.output import record_to_jsonl_line, records_to_txt, write_output
from urlsmith.runner import build_records, collect_lines, read_stdin_if_available

VERSION = "0.1.0"

app = typer.Typer(
    name="urlsmith",
    help="Normalize, deduplicate, and classify URLs.",
    add_completion=False,
    invoke_without_command=True,
    rich_markup_mode=None,
    subcommand_metavar="",
)


def _version_callback(show_version: bool) -> None:
    if show_version:
        typer.echo(f"urlsmith {VERSION}")
        raise typer.Exit()


@app.callback()
def cli_main(
    urls: Annotated[list[str], typer.Option("-u", "--url", help="URL (repeatable).")] = [],
    input_files: Annotated[list[str], typer.Option("-i", "--input", help="Input file (repeatable).")] = [],
    output_file: Annotated[str | None, typer.Option("-o", "--output", help="Output file path.")] = None,
    output_format: Annotated[
        str,
        typer.Option("--format", help="Output format: jsonl or txt."),
    ] = "jsonl",
    dedupe_mode: Annotated[
        str,
        typer.Option("--dedupe-mode", help="exact or shape."),
    ] = "exact",
    keep_tracking: Annotated[bool, typer.Option("--keep-tracking", help="Keep tracking query params.")] = False,
    include_duplicates: Annotated[
        bool,
        typer.Option("--include-duplicates", help="Emit every row; mark duplicates."),
    ] = False,
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Print stats to stderr.")] = False,
    version: Annotated[
        bool | None,
        typer.Option("--version", callback=_version_callback, is_eager=True),
    ] = None,
) -> None:
    """Normalize and classify URLs from -u, -i, and/or stdin."""
    del version
    if output_format not in {"jsonl", "txt"}:
        raise typer.BadParameter("--format must be jsonl or txt")
    if dedupe_mode not in {"exact", "shape"}:
        raise typer.BadParameter("--dedupe-mode must be exact or shape")

    stdin_text = read_stdin_if_available()
    lines = collect_lines(urls=urls, input_files=input_files, stdin_text=stdin_text)
    if not lines:
        raise typer.BadParameter("Provide at least one URL via -u, -i, or stdin.")

    records = build_records(
        lines,
        dedupe_mode=dedupe_mode,
        keep_tracking=keep_tracking,
        include_duplicates=include_duplicates,
    )

    if output_format == "jsonl":
        content = "".join(record_to_jsonl_line(r) for r in records)
    else:
        content = records_to_txt(records)

    write_output(content, output_file)

    if verbose:
        ok = sum(1 for r in records if r.url and not r.error)
        bad = sum(1 for r in records if r.error)
        typer.echo(f"records={len(records)} normalized={ok} errors={bad}", err=True)


def entrypoint() -> None:
    app()
