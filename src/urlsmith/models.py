"""Pydantic models for urlsmith JSONL output (SPEC schema)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SpecRecord(BaseModel):
    """JSONL record matching SPEC (exact field names)."""

    tool: Literal["urlsmith"] = "urlsmith"
    input: str = ""
    url: str = ""
    scheme: str = ""
    host: str = ""
    path: str = ""
    params: list[str] = Field(default_factory=list)
    param_count: int = 0
    shape: str = ""
    tags: list[str] = Field(default_factory=list)
    duplicate: bool = False
    timestamp: str = ""
    error: str = ""
