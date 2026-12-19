"""Tests for compile-time constants and semantic validation."""

import unittest

from configlang.errors import ConfigSemanticError
from configlang.evaluator import evaluate_program
from configlang.parser import parse_source


class EvaluatorTests(unittest.TestCase):
    """Verify constants, arrays, and invalid semantic references."""

    def test_constant_is_resolved(self) -> None:
        """Replace a constant reference with its declared integer."""
        source = "(def PORT 8080)\nhttp_port = ?(PORT)"
        self.assertEqual(evaluate_program(parse_source(source)), {
            "http_port": 8080,
        })

    def test_constant_array_is_resolved(self) -> None:
        """Allow an array to be stored as a compile-time constant."""
        source = "(def PORTS [8000, 8001])\nports = ?(PORTS)"
        self.assertEqual(evaluate_program(parse_source(source)), {
            "ports": [8000, 8001],
        })

    def test_constant_inside_nested_array(self) -> None:
        """Resolve a reference at any nesting depth in an array."""
        source = "(def LIMIT 5)\nvalues = [[1, ?(LIMIT)], [3, 4]]"
        self.assertEqual(evaluate_program(parse_source(source)), {
            "values": [[1, 5], [3, 4]],
        })

    def test_constant_can_use_previous_constant(self) -> None:
        """Evaluate declarations in source order."""
        source = "(def BASE 10)\n(def TOTAL ?(BASE))\nvalue = ?(TOTAL)"
        self.assertEqual(evaluate_program(parse_source(source)), {
            "value": 10,
        })

    def test_undefined_constant_is_rejected(self) -> None:
        """Reject references to names that were not declared before use."""
        source = "port = ?(UNKNOWN)"
        with self.assertRaisesRegex(
            ConfigSemanticError,
            "Undefined constant 'UNKNOWN'",
        ):
            evaluate_program(parse_source(source))

    def test_forward_reference_is_rejected(self) -> None:
        """Require compile-time constants to be declared before use."""
        source = "port = ?(PORT)\n(def PORT 8080)"
        with self.assertRaises(ConfigSemanticError):
            evaluate_program(parse_source(source))

    def test_duplicate_constant_is_rejected(self) -> None:
        """Reject duplicate compile-time constant declarations."""
        source = "(def PORT 8080)\n(def PORT 8081)\nport = 80"
        with self.assertRaisesRegex(ConfigSemanticError, "declared more"):
            evaluate_program(parse_source(source))

    def test_duplicate_configuration_key_is_rejected(self) -> None:
        """Reject duplicate TOML keys before writing the output file."""
        source = "port = 8080\nport = 8081"
        with self.assertRaisesRegex(ConfigSemanticError, "duplicated"):
            evaluate_program(parse_source(source))

    def test_constants_alone_are_not_a_configuration(self) -> None:
        """Require at least one output assignment."""
        with self.assertRaisesRegex(ConfigSemanticError, "at least one"):
            evaluate_program(parse_source("(def PORT 8080)"))

    def test_toml_integer_limit_is_checked(self) -> None:
        """Reject positive integers outside TOML's signed 64-bit range."""
        source = "large_value = 9223372036854775808"
        with self.assertRaisesRegex(ConfigSemanticError, "TOML limit"):
            evaluate_program(parse_source(source))


if __name__ == "__main__":
    unittest.main()
