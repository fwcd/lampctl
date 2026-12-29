import unittest

from types import SimpleNamespace

from lampctl import Options, temp_command
from lampctl.color.hsb import HSBColor, HSB_COLORS
from lampctl.color.rgb import RGB_COLORS

class TestColors(unittest.TestCase):
    def test_hsb_to_rgb(self):
        self.assertApproximately(HSB_COLORS["white"].as_rgb, RGB_COLORS["white"])
        self.assertApproximately(HSB_COLORS["red"].as_rgb, RGB_COLORS["red"])
        self.assertApproximately(HSBColor(hue=1/3).as_rgb, RGB_COLORS["green"])
        self.assertApproximately(HSBColor(hue=1/6).as_rgb, RGB_COLORS["yellow"])
        self.assertApproximately(HSBColor(hue=2/3).as_rgb, RGB_COLORS["blue"])
        self.assertApproximately(HSB_COLORS["black"].as_rgb, RGB_COLORS["black"])
    
    def test_rgb_hsb_conversion(self):
        for name, color in RGB_COLORS.items():
            self.assertApproximately(color.as_hsb.as_rgb, color, name)

    def test_hsb_rgb_conversion(self):
        # Named lamp presets are calibrated hues, not exact RGB primaries.
        for name, color in HSB_COLORS.items():
            self.assertApproximately(color.as_rgb.as_hsb, color, name)

    def test_temp_interpolates_in_rgb(self):
        lamp = SimpleNamespace(color=HSB_COLORS["black"])
        cold, warm = HSB_COLORS["cold"], HSB_COLORS["warm"]
        for value, expected in [(0, cold), (50, cold.as_rgb.average(warm.as_rgb).as_hsb), (100, warm)]:
            with self.subTest(value=value):
                temp_command(Options([lamp], None, False, [str(value)]))
                self.assertApproximately(lamp.color, expected)
                self.assertTrue(0 <= lamp.color.hue <= 1)

    def test_temp_rejects_values_outside_the_range(self):
        for value in ["-1", "101", "nan"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                temp_command(Options([], None, False, [value]))

    def assertApproximately(self, lhs, rhs, name=None):
        self.assertTrue(lhs.approximately(rhs), f"{lhs} should approximately equal {rhs} ({name or 'unnamed'})")

if __name__ == "__main__":
    unittest.main()
