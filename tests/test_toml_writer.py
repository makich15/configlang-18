"""Tests for the TOML writer and complete translation pipeline."""

import unittest

from configlang.toml_writer import serialize_toml
from configlang.translator import translate_source


class TomlWriterTests(unittest.TestCase):
    """Verify TOML output for scalar and nested array values."""

    def test_integer_value(self) -> None:
        """Serialize a single integer to a TOML key-value pair."""
        self.assertEqual(serialize_toml({"port": 8080}), "port = 8080\n")

    def test_array_value(self) -> None:
        """Serialize an array with TOML comma spacing."""
        self.assertEqual(
            serialize_toml({"ports": [8080, 8081]}),
            "ports = [8080, 8081]\n",
        )

    def test_nested_array_value(self) -> None:
        """Serialize nested arrays without flattening their structure."""
        result = serialize_toml({"matrix": [[1, 2], [3, [4, 5]]]})
        self.assertEqual(result, "matrix = [[1, 2], [3, [4, 5]]]\n")

    def test_multiple_entries_keep_source_order(self) -> None:
        """Keep the original order of configuration assignments."""
        result = serialize_toml({"port": 8080, "workers": 4})
        self.assertEqual(result, "port = 8080\nworkers = 4\n")

    def test_compile_time_constant_is_omitted(self) -> None:
        """Write evaluated values but not compile-time declarations."""
        source = "(def PORT 8080)\nhttp_port = ?(PORT)"
        self.assertEqual(translate_source(source), "http_port = 8080\n")

    def test_constant_inside_nested_array_is_serialized(self) -> None:
        """Resolve references before serializing nested arrays."""
        source = "(def LIMIT 5)\nvalues = [[1, ?(LIMIT)], [3, 4]]"
        expected = "values = [[1, 5], [3, 4]]\n"
        self.assertEqual(translate_source(source), expected)

    def test_comments_are_not_written(self) -> None:
        """Remove source comments from the resulting TOML document."""
        source = ":: comment\nport = 8080\n|# block #|"
        self.assertEqual(translate_source(source), "port = 8080\n")


if __name__ == "__main__":
    unittest.main()
