"""Lark-based parser for ConfigLang source text."""

from __future__ import annotations

from pathlib import Path

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedInput

from configlang.ast_nodes import (
    ArrayValue,
    Assignment,
    ConstantDefinition,
    ConstantReference,
    Statement,
    Value,
)
from configlang.errors import ConfigSyntaxError


_GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
_PARSER = Lark.open(
    str(_GRAMMAR_PATH),
    parser="lalr",
    propagate_positions=True,
    maybe_placeholders=False,
)


def _syntax_message(error: UnexpectedInput, source: str) -> str:
    """Create a concise syntax error with line and column information."""
    line = getattr(error, "line", None) or 1
    column = getattr(error, "column", None) or 1
    context = error.get_context(source, span=40).strip()
    return f"Syntax error at line {line}, column {column}: {context}"


def _convert_value(node: Tree) -> Value:
    """Convert a Lark value node to an immutable AST value."""
    if node.data == "integer":
        token = node.children[0]
        return int(str(token))

    if node.data == "array":
        values = tuple(
            _convert_value(child)
            for child in node.children
            if isinstance(child, Tree)
        )
        return ArrayValue(values)

    if node.data == "constant_reference":
        token = node.children[0]
        return ConstantReference(
            name=str(token),
            line=node.meta.line,
            column=node.meta.column,
        )

    raise ConfigSyntaxError(f"Unsupported syntax node: {node.data}")


def _convert_statement(node: Tree) -> Statement:
    """Convert a statement node to an assignment or constant definition."""
    name_token = node.children[0]
    value_node = node.children[1]
    value = _convert_value(value_node)
    source_location = (node.meta.line, node.meta.column)

    if node.data == "assignment":
        return Assignment(
            name=str(name_token),
            value=value,
            line=source_location[0],
            column=source_location[1],
        )

    if node.data == "constant_definition":
        return ConstantDefinition(
            name=str(name_token),
            value=value,
            line=source_location[0],
            column=source_location[1],
        )

    raise ConfigSyntaxError(f"Unsupported statement: {node.data}")


def parse_source(source: str) -> list[Statement]:
    """Parse source text and return its top-level statements."""
    try:
        syntax_tree = _PARSER.parse(source)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(_syntax_message(error, source)) from error

    if not syntax_tree.children:
        return []

    statements_node = syntax_tree.children[0]
    return [
        _convert_statement(node)
        for node in statements_node.children
        if isinstance(node, Tree)
    ]
