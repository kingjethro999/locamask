import unittest
from pathlib import Path
from unittest.mock import patch
from locamask.browser import build_launch_command, detect_browsers, launch
class TestBrowser(unittest.TestCase):
    def test_detect_none(self):
        with patch("locamask.browser.shutil.which", return_value=None):
            self.assertEqual(detect_browsers(), {})
    def test_chromium_command_loads_extension(self):
        cmd = build_launch_command("chromium", "/usr/bin/chromium", "https://example.com", "/tmp/ext")
        self.assertIn("--load-extension=" + str(Path("/tmp/ext")), cmd); self.assertEqual(cmd[-1], "https://example.com")
    def test_firefox_command_has_no_load_extension(self):
        cmd = build_launch_command("firefox", "/usr/bin/firefox", "https://example.com", "/tmp/ext")
        self.assertFalse(any(a.startswith("--load-extension") for a in cmd))
    def test_launch_unknown_browser(self):
        with self.assertRaises(Exception): launch(browser_name="netscape")
if __name__ == "__main__": unittest.main()
