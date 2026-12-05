import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class TestDemo(unittest.TestCase):
    def test_demo_files_and_hooks(self):
        html = (ROOT/"demo"/"index.html").read_text(encoding="utf-8")
        js = (ROOT/"demo"/"demo.js").read_text(encoding="utf-8")
        self.assertIn('name="viewport"', html)
        self.assertIn("getCurrentPosition", js); self.assertIn("watchPosition", js); self.assertIn("clearWatch", js)
        self.assertIn("8.84979", js)  # school-gate reference preset
        self.assertTrue((ROOT/"demo"/"demo.css").is_file())
if __name__ == "__main__": unittest.main()
