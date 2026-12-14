"""Run with python3 -I -B test_settings.py."""

import runpy
import unittest
from pathlib import Path

interval = runpy.run_path(str(Path(__file__).with_name("settings.py")))["interval"]


class RefreshTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(interval("overview", {}), 30)
        self.assertEqual(interval("detail", {}), 10)

    def test_existing_values(self):
        saved = {"refresh_seconds": 45, "tabs": {"overview": 15}}
        self.assertEqual(interval("overview", saved), 15)
        self.assertEqual(interval("detail", saved), 45)


if __name__ == "__main__":
    unittest.main()
