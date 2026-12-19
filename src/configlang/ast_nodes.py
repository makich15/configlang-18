"""Immutable syntax tree nodes for the educational configuration language."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True)
class ConstantReference:
    """Reference to a previously declared compile-time constant."""

    name: str
    line: int
    column: int


@dataclass(frozen=True)
class ArrayValue:
    """Array value that can contain integers or nested arrays."""

    values: tuple[Value, ...]


Value: TypeAlias = int | ArrayValue | ConstantReference


@dataclass(frozen=True)
class Assignment:
    """Named configuration value that will be written to TOML."""

    name: str
    value: Value
    line: int
    column: int


@dataclass(frozen=True)
class ConstantDefinition:
    """Compile-time constant declaration."""

    name: str
    value: Value
    line: int
    column: int


Statement: TypeAlias = Assignment | ConstantDefinition
