"""Tests for the Lark grammar and AST construction."""

import unittest

from configlang.ast_nodes import (
    ArrayValue,
    Assignment,
    ConstantDefinition,
    ConstantReference,
)
from configlang.errors import ConfigSyntaxError
from configlang.parser import parse_source


class ParserTests(unittest.TestCase):
    """Exercise every syntactic construct from variant 18."""

    def test_positive_integer_assignment(self) -> None:
        """Parse a positive integer configuration value."""
        result = parse_source("port = 8080")
        self.assertEqual(result[0], Assignment("port", 8080, 1, 1))

    def test_array_assignment(self) -> None:
        """Parse a comma-separated array of positive integers."""
        result = parse_source("ports = [8080, 8081, 8082]")
        expected = ArrayValue((8080, 8081, 8082))
        self.assertEqual(result[0].value, expected)

    def test_nested_arrays(self) -> None:
        """Parse nested arrays, including line breaks inside arrays."""
        source = "matrix = [[1, 2],\n [3, [4, 5]]]"
        result = parse_source(source)
        expected = ArrayValue(
            (
                ArrayValue((1, 2)),
                ArrayValue((3, ArrayValue((4, 5)))),
            )
        )
        self.assertEqual(result[0].value, expected)

    def test_constant_definition(self) -> None:
        """Parse a compile-time constant declaration."""
        result = parse_source("(def DEFAULT_PORT 8080)")
        self.assertEqual(
            result[0],
            ConstantDefinition("DEFAULT_PORT", 8080, 1, 1),
        )

    def test_constant_reference(self) -> None:
        """Parse a compile-time constant reference."""
        result = parse_source("port = ?(DEFAULT_PORT)")
        self.assertEqual(
            result[0].value,
            ConstantReference("DEFAULT_PORT", 1, 8),
        )

    def test_single_line_comment(self) -> None:
        """Ignore a comment starting with a double colon."""
        result = parse_source(":: comment\nport = 8080 :: tail")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "port")

    def test_multiline_comment(self) -> None:
        """Ignore a block comment delimited by the specified markers."""
        source = "|# first\nsecond #|\nport = 8080"
        result = parse_source(source)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "port")

    def test_blank_lines_between_statements(self) -> None:
        """Allow blank lines between top-level statements."""
        result = parse_source("port = 8080\n\nworkers = 4\n")
        self.assertEqual(len(result), 2)

    def test_zero_is_not_a_valid_number(self) -> None:
        """Reject zero according to the specified number expression."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("port = 0")

    def test_leading_zero_is_not_valid(self) -> None:
        """Reject integers with a leading zero."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("port = 08080")

    def test_negative_number_is_not_valid(self) -> None:
        """Reject negative numbers because the grammar is unsigned."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("offset = -1")

    def test_missing_array_separator_is_invalid(self) -> None:
        """Require commas between array elements."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("ports = [1 2]")

    def test_empty_array_is_invalid(self) -> None:
        """Require at least one array element as in the specification."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("ports = []")

    def test_invalid_identifier_is_invalid(self) -> None:
        """Require an identifier to start with an ASCII letter."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("_port = 8080")

    def test_missing_closing_bracket_is_invalid(self) -> None:
        """Report malformed nested syntax."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("ports = [1, 2")


    def test_identifier_with_digits_and_underscores(self) -> None:
        """Accept identifiers with letters, digits, and inner underscores."""
        result = parse_source("HTTP_PORT_2 = 8080")
        self.assertEqual(result[0].name, "HTTP_PORT_2")

    def test_comments_inside_nested_array(self) -> None:
        """Ignore both comment forms between nested array elements."""
        source = (
            "values = [1, :: line comment\n"
            "|# block comment\ncontinues #|\n2]"
        )
        result = parse_source(source)
        self.assertEqual(result[0].value, ArrayValue((1, 2)))

    def test_unclosed_multiline_comment_is_invalid(self) -> None:
        """Reject a block comment without its closing delimiter."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source("|# not closed\nport = 8080")

    def test_string_value_is_not_supported(self) -> None:
        """Reject strings because variant 18 only defines numbers and arrays."""
        with self.assertRaises(ConfigSyntaxError):
            parse_source('title = "not allowed"')

    def test_error_contains_location(self) -> None:
        """Include a source line and column in syntax diagnostics."""
        with self.assertRaisesRegex(
            ConfigSyntaxError,
            r"line 1, column",
        ):
            parse_source("port = 0")


if __name__ == "__main__":
    unittest.main()
