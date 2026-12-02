"""Errors raised by tools."""

from __future__ import annotations


class ToolError(Exception):
    """A tool call failed (bad input or backend error)."""


class ToolTimeout(ToolError):
    """A tool call timed out; safe to retry once."""
