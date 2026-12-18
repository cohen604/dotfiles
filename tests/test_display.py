import io
import unittest
from contextlib import redirect_stdout

from scripts.display import check_display


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.screen = {
            "name": "HDMI-A-1",
            "width": 3440,
            "height": 1440,
            "refreshRate": 99.98,
            "currentFormat": "XRGB2101010",
            "availableModes": ["3440x1440@99.98Hz", "3440x1440@60.00Hz", "1920x1080@60.00Hz"],
        }
        self.output = io.StringIO()

    def check(self):
        with redirect_stdout(self.output):
            return check_display([{"availableModes": []}, self.screen])

    def test_accepts_10_bit_at_lower_refresh(self):
        self.assertTrue(self.check())

    def test_reports_8_bit_fallback(self):
        self.screen["currentFormat"] = "XRGB8888"
        self.assertFalse(self.check())
        self.assertIn("3440x1440@60.00Hz", self.output.getvalue())
        self.assertNotIn("1920x1080", self.output.getvalue())

    def test_rejects_lower_resolution(self):
        self.screen["width"] = 1920
        self.assertFalse(self.check())
