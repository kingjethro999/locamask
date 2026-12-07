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

class TestBrandTheme(unittest.TestCase):
    def test_popup_theme_tokens(self):
        css = (EXT/"popup.css").read_text(encoding="utf-8")
        self.assertIn("--gold: #e3b341", css)
        self.assertIn("--bg: #0a1930", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("button:active", css)  # instant press feedback
    def test_popup_header_uses_logo(self):
        html = (EXT/"popup.html").read_text(encoding="utf-8")
        self.assertIn("assets/icon48.png", html)
    def test_icon_dimensions(self):
        import struct
        for name, size in (("icon48.png", 48), ("icon128.png", 128)):
            data = (EXT/"assets"/name).read_bytes()
            self.assertEqual(struct.unpack(">II", data[16:24]), (size, size))
    def test_logo_svg_source_present(self):
        svg = (EXT/"assets"/"logo.svg").read_text(encoding="utf-8")
        self.assertIn("#E3B341", svg); self.assertIn("#0A1930", svg); self.assertIn("Lucide", svg)

class TestRoundedShell(unittest.TestCase):
    def test_popup_shell_is_rounded_and_inset(self):
        css = (EXT/"popup.css").read_text(encoding="utf-8")
        self.assertIn("border-radius: 18px", css)   # main shell
        self.assertIn("padding: 8px", css)          # body inset creating the margin

class TestCustomControls(unittest.TestCase):
    def test_custom_switch_and_no_native_select(self):
        html = (EXT/"popup.html").read_text(encoding="utf-8")
        self.assertIn('class="switch-input"', html)
        self.assertIn("switch-track", html)
        self.assertNotIn('<select id="preset"', html)
        self.assertIn('id="presetButton"', html); self.assertIn('id="presetList"', html)
    def test_custom_stepper_buttons_and_hidden_native_spinners(self):
        html = (EXT/"popup.html").read_text(encoding="utf-8")
        for fid in ("latitude", "longitude", "accuracy"):
            self.assertIn(f'data-target="{fid}"', html)
        self.assertIn("step-btn", html)
        css = (EXT/"popup.css").read_text(encoding="utf-8")
        self.assertIn("::-webkit-outer-spin-button", css)
        self.assertIn(".switch-knob", css); self.assertIn(".preset-option", css)
    def test_popup_js_stepper_and_dropdown_logic(self):
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        self.assertIn("stepFieldValue", js); self.assertIn("pointerdown", js)
        self.assertIn("setPreset", js); self.assertIn("aria-expanded", js)
        self.assertNotIn("els.preset.value", js)

class TestLiveSync(unittest.TestCase):
    def test_content_live_updates(self):
        content = (EXT/"content.js").read_text(encoding="utf-8")
        self.assertIn("__locamask_config__", content)
        self.assertIn("storage.onChanged", content)
        self.assertIn("2000", content)  # CLI poll interval
    def test_page_reads_live_config(self):
        page = (EXT/"page.js").read_text(encoding="utf-8")
        self.assertIn("function readCfg", page)
        self.assertIn("__locamask_config__", page)
    def test_popup_write_through_and_instant_toggle(self):
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        self.assertIn('method: "POST"', js)
        self.assertIn('addEventListener("change"', js)
        self.assertIn("persistFromFields", js)

class TestStandaloneProfiles(unittest.TestCase):
    def test_profile_store_and_controls(self):
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        html = (EXT/"popup.html").read_text(encoding="utf-8")
        self.assertIn("locamask_profiles_v1", js)
        self.assertIn("userProfiles", js)
        self.assertIn('id="saveProfile"', html); self.assertIn('id="deleteProfile"', html)
        self.assertIn('id="newProfileName"', html)
        self.assertNotIn("Reload tabs", js)

class TestFirefoxAmoCompliance(unittest.TestCase):
    def test_firefox_manifest_has_stable_id_and_data_declaration(self):
        m = json.loads((EXT/"manifest.firefox.json").read_text(encoding="utf-8"))
        gecko = m["browser_specific_settings"]["gecko"]
        self.assertIn("@", gecko["id"])
        self.assertEqual(gecko["data_collection_permissions"]["required"], ["locationInfo"])
    def test_popup_uses_no_inner_html(self):
        js = (EXT/"popup.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", js)
