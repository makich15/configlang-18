"""Tests that all documented domain examples translate successfully."""

import unittest
from pathlib import Path

from configlang.translator import translate_source


EXAMPLES_DIRECTORY = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Keep the three complete examples valid and reproducible."""

    def _translate_example(self, filename: str) -> str:
        """Translate one source file from the examples directory."""
        source_path = EXAMPLES_DIRECTORY / filename
        source = source_path.read_text(encoding="utf-8")
        return translate_source(source)

    def test_web_server_example(self) -> None:
        """Translate the web server configuration example."""
        result = self._translate_example("web_server.cfg")
        self.assertIn("http_port = 8080", result)
        self.assertIn("retry_delays_seconds = [1, 2, 5]", result)
        self.assertIn("listen_ports = [8080, 8081, [8090, 8091]]", result)

    def test_iot_sensors_example(self) -> None:
        """Translate the industrial sensor configuration example."""
        result = self._translate_example("iot_sensors.cfg")
        self.assertIn("sensor_count = 16", result)
        self.assertIn("sampling_periods_ms = [100, 250, 500]", result)
        self.assertIn("sensor_groups = [[1, 2], [3, 4], [5, [6, 7]]]", result)

    def test_game_settings_example(self) -> None:
        """Translate the game balancing configuration example."""
        result = self._translate_example("game_settings.cfg")
        self.assertIn("starting_lives = 3", result)
        self.assertIn("level_durations_seconds = [30, 45, 60]", result)
        self.assertIn("enemy_groups = [[2, 4], [4, 8], [6, 12]]", result)


if __name__ == "__main__":
    unittest.main()
