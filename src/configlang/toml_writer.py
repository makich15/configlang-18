"""Serialize evaluated configuration values to valid TOML text."""

from __future__ import annotations

from configlang.evaluator import ResolvedValue


def _format_value(value: ResolvedValue) -> str:
    """Format an integer or nested array using TOML value syntax."""
    if isinstance(value, int):
        return str(value)

    if isinstance(value, list):
        items = [_format_value(item) for item in value]
        return "[" + ", ".join(items) + "]"

    raise TypeError(f"Unsupported TOML value: {type(value).__name__}")


def serialize_toml(configuration: dict[str, ResolvedValue]) -> str:
    """Return a TOML document containing top-level key-value entries."""
    lines = [
        f"{name} = {_format_value(value)}"
        for name, value in configuration.items()
    ]
    return "\n".join(lines) + "\n"
