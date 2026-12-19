"""End-to-end tests for stdin, CLI arguments, and TOML file output."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Test the command-line application in isolated processes."""

    def _run_cli(
        self,
        source: str,
        output_path: Path,
    ) -> subprocess.CompletedProcess:
        """Run the CLI with source supplied through standard input."""
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(PROJECT_ROOT / "src")
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "configlang",
                "--output",
                str(output_path),
            ],
            input=source,
            text=True,
            capture_output=True,
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
        )

    def test_cli_writes_toml_file(self) -> None:
        """Create the requested output file from stdin source."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "result.toml"
            source = "(def PORT 8080)\nhttp_port = ?(PORT)"
            result = self._run_cli(source, output_path)

            self.assertEqual(result.returncode, 0)
            self.assertEqual(output_path.read_text(encoding="utf-8"), (
                "http_port = 8080\n"
            ))
            self.assertIn("TOML file written", result.stdout)
            self.assertEqual(result.stderr, "")

    def test_cli_creates_parent_directory(self) -> None:
        """Create missing output directories automatically."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "nested" / "config.toml"
            result = self._run_cli("port = 8080", output_path)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(output_path.is_file())

    def test_cli_reports_syntax_error(self) -> None:
        """Return a nonzero status and readable syntax error."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "invalid.toml"
            result = self._run_cli("port = 0", output_path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Syntax error", result.stderr)
            self.assertFalse(output_path.exists())

    def test_cli_reports_semantic_error(self) -> None:
        """Return a nonzero status for an undefined constant."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "invalid.toml"
            result = self._run_cli("port = ?(MISSING)", output_path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Undefined constant", result.stderr)
            self.assertFalse(output_path.exists())

    def test_cli_requires_output_argument(self) -> None:
        """Require an explicit output file path."""
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(PROJECT_ROOT / "src")
        result = subprocess.run(
            [sys.executable, "-m", "configlang"],
            input="port = 8080",
            text=True,
            capture_output=True,
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--output", result.stderr)


    def test_cli_reports_output_path_error(self) -> None:
        """Report an error when the output parent is a regular file."""
        with tempfile.TemporaryDirectory() as directory:
            parent_file = Path(directory) / "not_a_directory"
            parent_file.write_text("content", encoding="utf-8")
            output_path = parent_file / "result.toml"
            result = self._run_cli("port = 8080", output_path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("File error:", result.stderr)

    def test_cli_does_not_leave_temporary_file_on_error(self) -> None:
        """Avoid partial output and temporary files after translation errors."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "result.toml"
            result = self._run_cli("port = 0", output_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output_path.exists())
            self.assertFalse(output_path.with_name("result.toml.tmp").exists())


if __name__ == "__main__":
    unittest.main()
