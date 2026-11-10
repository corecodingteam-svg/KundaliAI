"""Shared API schemas: meta block, envelope, pagination, RFC 9457 problems."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApiModel(BaseModel):
    """Base for API request/response bodies (unknown fields rejected)."""

    model_config = ConfigDict(extra="forbid")


class Meta(ApiModel):
    """Present on every JSON response (CLAUDE.md Step 14)."""

    engine_version: str = Field(examples=["0.2.0"])
    ruleset_version: str = Field(examples=["0.0.0"])
    template_version: str = Field(examples=["0.0.0"])
    model_version: str = Field(examples=["none"])
    language: str = Field(description="Language of text in this response", examples=["en", "hi"])
    generated_at: datetime


class Envelope(ApiModel):
    """Every JSON success response is ``{"data": ..., "meta": {...}}``."""

    meta: Meta


class Page(ApiModel):
    """Cursor pagination."""

    next_cursor: str | None = Field(
        default=None, description="Pass as ?cursor= to get the next page; null on the last page"
    )


class FieldError(ApiModel):
    """One invalid input field."""

    loc: str = Field(description="Dotted location, e.g. body.birth.date", examples=["query.q"])
    msg: str


class Problem(ApiModel):
    """RFC 9457 problem details (media type application/problem+json)."""

    type: str = Field(description="URI identifying the problem type")
    title: str = Field(description="Short, localised summary")
    status: int
    code: str = Field(description="Stable machine-readable code, e.g. validation_error")
    detail: str | None = None
    instance: str | None = Field(default=None, description="Request path")
    errors: list[FieldError] | None = None


DISCLAIMER_DESCRIPTION = "Guidance-only disclaimer in the response language (always present)"  # i18n: ignore (OpenAPI doc)
