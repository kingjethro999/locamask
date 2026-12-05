import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT/"extension"
class TestExtension(unittest.TestCase):
    def test_manifest_valid_mv3(self):
        m = json.loads((EXT/"manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["manifest_version"], 3)
        self.assertIn("storage", m["permissions"])
        self.assertTrue((EXT/"popup.html").is_file())
        self.assertTrue((EXT/"assets"/"icon128.png").is_file())
    def test_page_override_hooks(self):
        page = (EXT/"page.js").read_text(encoding="utf-8")
        self.assertIn("getCurrentPosition", page); self.assertIn("watchPosition", page)
        self.assertIn("geolocation", page)
    def test_popup_has_brief_presets(self):
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        self.assertIn("school-gate", js); self.assertIn("brothers-school", js)
        self.assertIn("8.84979", js); self.assertIn("8.95533", js)
    def test_content_injects_page(self):
        self.assertIn("page.js", (EXT/"content.js").read_text(encoding="utf-8"))
if __name__ == "__main__": unittest.main()
