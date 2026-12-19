"""Command-line interface for ConfigLang."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence, TextIO

from configlang.errors import ConfigLanguageError
from configlang.translator import translate_source


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="configlang",
        description=(
            "Translate the educational configuration language from stdin "
            "to a TOML file."
        ),
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="path to the resulting TOML file",
    )
    return parser


def _write_output(output_path: Path, content: str) -> None:
    """Write output atomically and create the parent directory if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(output_path.name + ".tmp")
    try:
        temporary_path.write_text(
            content,
            encoding="utf-8",
            newline="\n",
        )
        temporary_path.replace(output_path)
    except OSError:
        temporary_path.unlink(missing_ok=True)
        raise


def main(
    argv: Sequence[str] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Read source from stdin and save the translated TOML document."""
    argument_parser = build_argument_parser()
    arguments = argument_parser.parse_args(argv)
    input_stream = stdin if stdin is not None else sys.stdin
    output_stream = stdout if stdout is not None else sys.stdout
    error_stream = stderr if stderr is not None else sys.stderr

    try:
        source = input_stream.read()
        toml_text = translate_source(source)
        _write_output(Path(arguments.output), toml_text)
    except ConfigLanguageError as error:
        print(f"Error: {error}", file=error_stream)
        return 1
    except OSError as error:
        print(f"File error: {error}", file=error_stream)
        return 1

    print(f"TOML file written: {arguments.output}", file=output_stream)
    return 0
