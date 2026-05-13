"""URL normalization, deduplication, and classification CLI."""

from urlsmith.cli import entrypoint


def main() -> None:
    """Console script entry point (`urlsmith` command)."""
    entrypoint()


__all__ = ["entrypoint", "main"]
