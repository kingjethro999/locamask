import json, re, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class TestPackaging(unittest.TestCase):
    def test_versions_agree(self):
        version = (ROOT/"VERSION").read_text(encoding="utf-8").strip()
        init = (ROOT/"locamask"/"__init__.py").read_text(encoding="utf-8")
        self.assertIn(f'__version__ = "{version}"', init)
        pyproj = (ROOT/"pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{version}"', pyproj)
    def test_readme_and_license(self):
        readme = (ROOT/"README.md").read_text(encoding="utf-8")
        self.assertIn("IP-based geolocation", readme)
        self.assertIn("MIT", (ROOT/"LICENSE").read_text(encoding="utf-8"))
    def test_extension_manifest_version_agrees_when_present(self):
        m = ROOT/"extension"/"manifest.json"
        if m.is_file():
            data = json.loads(m.read_text(encoding="utf-8"))
            self.assertEqual(data["version"], (ROOT/"VERSION").read_text(encoding="utf-8").strip())
if __name__ == "__main__": unittest.main()

class TestManifest(unittest.TestCase):
    def test_manifest_includes_shipped_trees(self):
        text = (ROOT/"MANIFEST.in").read_text(encoding="utf-8")
        for needle in ("extension", "demo", "docs", "LICENSE"):
            self.assertIn(needle, text)
