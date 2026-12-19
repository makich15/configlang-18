"""High-level source-to-TOML translation pipeline."""

from configlang.evaluator import evaluate_program
from configlang.parser import parse_source
from configlang.toml_writer import serialize_toml


def translate_source(source: str) -> str:
    """Parse, evaluate, and serialize a complete configuration program."""
    statements = parse_source(source)
    configuration = evaluate_program(statements)
    return serialize_toml(configuration)
