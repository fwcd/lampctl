import json
import os
import pathlib
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import lampctl
from lampctl.system import LampSystem


class FakeSystem(LampSystem):
    def __init__(self):
        self.bulbs = [SimpleNamespace(name=name, on=False) for name in ("Desk", "Hall", "Bed")]

    @property
    def lamps(self):
        return self.bulbs


class TestSelection(unittest.TestCase):
    def toggle(self, default, *args, env_name=""):
        system = FakeSystem()
        with tempfile.TemporaryDirectory() as directory:
            config = pathlib.Path(directory) / "config.json"
            config.write_text(json.dumps({"default-lamp": default}))
            argv = ["lampctl", "--config", str(config), *args, "toggle"]
            with patch("lampctl.CombinedLampSystem", return_value=system), \
                    patch("sys.argv", argv), patch.dict(os.environ, DEFAULT_LAMP=env_name):
                lampctl.main()
        return [lamp.name for lamp in system.lamps if lamp.on]

    def test_multiple_defaults(self):
        self.assertEqual(self.toggle(["Desk", "Bed"]), ["Desk", "Bed"])

    def test_no_duplicate_toggles(self):
        self.assertEqual(self.toggle(["Desk", "Desk"]), ["Desk"])

    def test_single_default(self):
        self.assertEqual(self.toggle("Hall"), ["Hall"])

    def test_overrides(self):
        defaults = ["Desk", "Bed"]
        self.assertEqual(self.toggle(defaults, env_name="Hall"), ["Hall"])
        self.assertEqual(self.toggle(defaults, "-n", "Desk", env_name="Hall"), ["Desk"])
        self.assertEqual(self.toggle(defaults, "--all"), ["Desk", "Hall", "Bed"])

    def test_unknown_default(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.toggle(["Desk", "Missing"])
