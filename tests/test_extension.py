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

class TestExtensionCliSync(unittest.TestCase):
    def test_content_fetches_cli_location(self):
        content = (EXT/"content.js").read_text(encoding="utf-8")
        self.assertIn("locamask-get-config", content)
        bg = (EXT/"background.js").read_text(encoding="utf-8")
        self.assertIn("127.0.0.1:8765/location", bg)
        self.assertIn("locamask-get-config", bg)
    def test_popup_has_sync_button_and_logic(self):
        html = (EXT/"popup.html").read_text(encoding="utf-8")
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        self.assertIn('id="sync"', html); self.assertIn("127.0.0.1:8765/location", js)
    def test_manifest_allows_localhost_cli(self):
        m = json.loads((EXT/"manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(any("127.0.0.1:8765" in p for p in m["host_permissions"]))

class TestFirefoxManifest(unittest.TestCase):
    def test_firefox_uses_background_scripts_not_service_worker(self):
        m = json.loads((EXT/"manifest.firefox.json").read_text(encoding="utf-8"))
        self.assertEqual(m["background"], {"scripts": ["background.js"]})
        self.assertNotIn("service_worker", json.dumps(m.get("background", {})))
    def test_firefox_manifest_version_matches_chrome_manifest(self):
        chrome_v = json.loads((EXT/"manifest.json").read_text(encoding="utf-8"))["version"]
        firefox_v = json.loads((EXT/"manifest.firefox.json").read_text(encoding="utf-8"))["version"]
        self.assertEqual(chrome_v, firefox_v)

class TestCspSafeInjection(unittest.TestCase):
    def test_content_uses_external_script_and_background_fallback(self):
        content = (EXT/"content.js").read_text(encoding="utf-8")
        self.assertIn('chrome.runtime.getURL("page.js")', content)
        self.assertIn("dataset.locamaskConfig", content)
        self.assertIn("locamask-inject-main", content)
        bg = (EXT/"background.js").read_text(encoding="utf-8")
        self.assertIn("executeScript", bg); self.assertIn('"MAIN"', bg)
    def test_page_reads_dataset_config(self):
        page = (EXT/"page.js").read_text(encoding="utf-8")
        self.assertIn("currentScript", page); self.assertIn("locamaskConfig", page)
    def test_both_manifests_have_scripting_permission(self):
        for name in ("manifest.json", "manifest.firefox.json"):
            m = json.loads((EXT/name).read_text(encoding="utf-8"))
            self.assertIn("scripting", m["permissions"])
