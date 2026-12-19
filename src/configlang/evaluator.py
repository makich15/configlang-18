"""Compile-time constant resolution and semantic validation."""

from __future__ import annotations

from typing import TypeAlias

from configlang.ast_nodes import (
    ArrayValue,
    Assignment,
    ConstantDefinition,
    ConstantReference,
    Statement,
    Value,
)
from configlang.errors import ConfigSemanticError


MAX_TOML_INTEGER = (1 << 63) - 1
ResolvedValue: TypeAlias = int | list["ResolvedValue"]


def _resolve_value(
    value: Value,
    constants: dict[str, ResolvedValue],
    line: int,
    column: int,
) -> ResolvedValue:
    """Resolve constant references recursively inside arrays."""
    if isinstance(value, int):
        if value > MAX_TOML_INTEGER:
            raise ConfigSemanticError(
                f"Integer exceeds the TOML limit at line {line}, "
                f"column {column}."
            )
        return value

    if isinstance(value, ArrayValue):
        return [
            _resolve_value(item, constants, line, column)
            for item in value.values
        ]

    if isinstance(value, ConstantReference):
        if value.name not in constants:
            raise ConfigSemanticError(
                f"Undefined constant '{value.name}' at line {value.line}, "
                f"column {value.column}. Constants must be declared first."
            )
        return _copy_resolved_value(constants[value.name])

    raise ConfigSemanticError("Unsupported value in the syntax tree.")


def _copy_resolved_value(value: ResolvedValue) -> ResolvedValue:
    """Copy a resolved value so arrays do not share mutable containers."""
    if isinstance(value, list):
        return [_copy_resolved_value(item) for item in value]
    return value


def evaluate_program(
    statements: list[Statement],
) -> dict[str, ResolvedValue]:
    """Evaluate constants and return final configuration assignments."""
    constants: dict[str, ResolvedValue] = {}
    result: dict[str, ResolvedValue] = {}

    for statement in statements:
        if isinstance(statement, ConstantDefinition):
            _add_constant(statement, constants)
        elif isinstance(statement, Assignment):
            _add_assignment(statement, constants, result)
        else:
            raise ConfigSemanticError("Unsupported top-level statement.")

    if not result:
        raise ConfigSemanticError(
            "The configuration must contain at least one key-value entry."
        )
    return result


def _add_constant(
    statement: ConstantDefinition,
    constants: dict[str, ResolvedValue],
) -> None:
    """Validate and evaluate one compile-time constant declaration."""
    if statement.name in constants:
        raise ConfigSemanticError(
            f"Constant '{statement.name}' is declared more than once "
            f"(line {statement.line})."
        )

    constants[statement.name] = _resolve_value(
        statement.value,
        constants,
        statement.line,
        statement.column,
    )


def _add_assignment(
    statement: Assignment,
    constants: dict[str, ResolvedValue],
    result: dict[str, ResolvedValue],
) -> None:
    """Validate and resolve one output configuration entry."""
    if statement.name in result:
        raise ConfigSemanticError(
            f"Configuration key '{statement.name}' is duplicated "
            f"(line {statement.line})."
        )

    result[statement.name] = _resolve_value(
        statement.value,
        constants,
        statement.line,
        statement.column,
    )
