import io, os, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
from locamask import cli

class CliCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"LOCAMASK_HOME": self.tmp.name}); self.env.start()
    def tearDown(self): self.env.stop(); self.tmp.cleanup()
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

class TestCliBasics(CliCase):
    def test_set_then_status(self):
        code, out, _ = self.run_cli("set", "8.84979", "7.87825", "--label", "school-gate")
        self.assertEqual(code, 0); self.assertIn("Mask ON", out)
        code, out, _ = self.run_cli("status"); self.assertIn("8.84979°", out); self.assertIn("ON", out)
    def test_set_pair_form(self):
        code, _, _ = self.run_cli("set", "8.95533,7.70401"); self.assertEqual(code, 0)
    def test_invalid_coordinates_exit_2(self):
        code, _, err = self.run_cli("set", "999", "0"); self.assertEqual(code, 2); self.assertIn("Error", err)
    def test_off_toggle_on(self):
        self.run_cli("preset", "use", "school-gate")
        self.run_cli("off"); _, out, _ = self.run_cli("status"); self.assertIn("OFF", out)
        self.run_cli("toggle"); _, out, _ = self.run_cli("status"); self.assertIn("ON", out)
    def test_preset_list_show_use(self):
        _, out, _ = self.run_cli("preset", "list"); self.assertIn("school-gate", out); self.assertIn("brothers-school", out)
        _, out, _ = self.run_cli("preset", "show", "abuja"); self.assertIn("9.07648°", out)
        code, _, _ = self.run_cli("preset", "use", "lagos"); self.assertEqual(code, 0)
    def test_preset_add_remove_and_builtin_guard(self):
        self.assertEqual(self.run_cli("preset", "add", "mine", "8.85", "7.91")[0], 0)
        self.assertEqual(self.run_cli("preset", "remove", "mine")[0], 0)
        self.assertEqual(self.run_cli("preset", "remove", "school-gate")[0], 2)
    def test_unknown_preset_exit_2(self):
        self.assertEqual(self.run_cli("preset", "use", "nope")[0], 2)
if __name__ == "__main__": unittest.main()

class TestCliRandomNearbyHistory(CliCase):
    def test_random_seeded_and_activate(self):
        code, out, _ = self.run_cli("random", "--near", "8.85467,7.91479", "--within-km", "5", "--seed", "3", "--activate")
        self.assertEqual(code, 0); self.assertIn("Random point", out)
        _, out, _ = self.run_cli("status"); self.assertIn("ON", out)
    def test_random_without_near_or_state_fails(self):
        self.assertEqual(self.run_cli("random", "--within-km", "5")[0], 2)
    def test_nearby_sorts_by_distance(self):
        _, out, _ = self.run_cli("nearby", "8.85", "7.88", "--limit", "2")
        self.assertIn("school-gate", out)
        first = out.strip().splitlines()[0]; self.assertIn("km", first)
    def test_history_records_activation(self):
        self.run_cli("preset", "use", "school-gate")
        _, out, _ = self.run_cli("history"); self.assertIn("activate", out); self.assertIn("school-gate", out)

class TestCliExportImportInit(CliCase):
    def test_export_import_round_trip(self):
        import json as _json, tempfile as _tf
        self.run_cli("preset", "add", "mine", "8.85", "7.91")
        with _tf.TemporaryDirectory() as d:
            f = os.path.join(d, "exp.json")
            self.assertEqual(self.run_cli("export", "--output", f)[0], 0)
            payload = _json.load(open(f)); self.assertEqual(payload["format"], "locamask-export")
            self.run_cli("reset"); self.run_cli("preset", "remove", "mine")
            self.assertEqual(self.run_cli("import", f)[0], 0)
            _, out, _ = self.run_cli("preset", "list"); self.assertIn("mine", out)
    def test_init_and_reset(self):
        self.assertEqual(self.run_cli("init")[0], 0)
        self.run_cli("preset", "use", "abuja")
        self.assertEqual(self.run_cli("reset")[0], 0)
        _, out, _ = self.run_cli("status"); self.assertIn("OFF", out)

class TestCliMisc(CliCase):
    def test_doctor_runs(self):
        code, out, _ = self.run_cli("doctor"); self.assertEqual(code, 0); self.assertIn("python", out)
    def test_extension_path(self):
        code, out, _ = self.run_cli("extension-path"); self.assertEqual(code, 0); self.assertTrue(out.strip().endswith("extension"))
    def test_completion(self):
        _, out, _ = self.run_cli("completion", "bash"); self.assertIn("_locamask", out)
    def test_browser_unknown_rejected(self):
        self.assertEqual(self.run_cli("browser", "--browser", "netscape")[0], 2)
    def test_serve_bad_host_rejected(self):
        self.assertEqual(self.run_cli("serve", "--host", "0.0.0.0")[0], 2)

class TestCliJsonStatus(CliCase):
    def test_status_json(self):
        import json as _json
        self.run_cli("preset", "use", "school-gate")
        code, out, _ = self.run_cli("status", "--json"); self.assertEqual(code, 0)
        data = _json.loads(out); self.assertTrue(data["enabled"]); self.assertEqual(data["latitude"], 8.84979)

class TestCliJsonDoctor(CliCase):
    def test_doctor_json(self):
        import json as _json
        code, out, _ = self.run_cli("doctor", "--json"); self.assertEqual(code, 0)
        names = {c["name"] for c in _json.loads(out)["checks"]}; self.assertIn("python", names)

class TestCliJsonPresetList(CliCase):
    def test_preset_list_json(self):
        import json as _json
        code, out, _ = self.run_cli("preset", "list", "--json"); self.assertEqual(code, 0)
        names = {p["name"] for p in _json.loads(out)["presets"]}; self.assertIn("brothers-school", names)

class TestCliHistoryClear(CliCase):
    def test_history_clear(self):
        self.run_cli("preset", "use", "abuja")
        code, out, _ = self.run_cli("history", "--clear"); self.assertEqual(code, 0)
        _, out, _ = self.run_cli("history"); self.assertIn("clear-history", out); self.assertNotIn("abuja", out)

class TestCliPresetSearch(CliCase):
    def test_preset_search(self):
        _, out, _ = self.run_cli("preset", "search", "school"); self.assertIn("school-gate", self.run_cli("preset","search","school")[1])
        _, out, _ = self.run_cli("preset", "search", "brother"); self.assertIn("brothers-school", out)
        _, out, _ = self.run_cli("preset", "search", "zzzz"); self.assertIn("No presets matching", out)

class TestCliHistoryJson(CliCase):
    def test_history_json(self):
        import json as _json
        self.run_cli("preset", "use", "lagos")
        _, out, _ = self.run_cli("history", "--json")
        data = _json.loads(out); self.assertEqual(data["history"][0]["profile_name"], "lagos")

class TestCliServeOpen(CliCase):
    def test_serve_open_calls_webbrowser_and_localhost_guard(self):
        with patch("locamask.server.serve") as mock_serve, patch("webbrowser.open") as mock_open:
            code, _, _ = self.run_cli("serve", "--port", "8765", "--open")
            self.assertEqual(code, 0)
            mock_open.assert_called_once_with("http://127.0.0.1:8765/demo")
            self.assertTrue(mock_serve.called)

class TestCliPresetSearchJson(CliCase):
    def test_search_json(self):
        import json as _json
        _, out, _ = self.run_cli("preset", "search", "school", "--json")
        names = [p["name"] for p in _json.loads(out)["presets"]]
        self.assertIn("school-gate", names); self.assertNotIn("lagos", names)

class TestCommaSpaceCoordinates(CliCase):
    def test_set_with_comma_space(self):
        code, out, err = self.run_cli("set", "6.41169,", "5.62922")
        self.assertEqual(code, 0, err); self.assertIn("6.41169", out)

class TestBrowserServe(CliCase):
    def test_browser_serve_starts_sync_server(self):
        with patch("locamask.browser.launch", return_value=("chromium", ["chromium", "https://example.com"])) as mock_launch, \
             patch("locamask.server.serve") as mock_serve:
            code, out, err = self.run_cli("browser", "--serve", "--url", "https://example.com")
            self.assertEqual(code, 0, err)
            self.assertTrue(mock_launch.called); mock_serve.assert_called_once_with()
    def test_browser_without_serve_does_not_block(self):
        with patch("locamask.browser.launch", return_value=("chromium", ["chromium"])), \
             patch("locamask.server.serve") as mock_serve:
            self.assertEqual(self.run_cli("browser")[0], 0); mock_serve.assert_not_called()

class TestBrowserShorthand(CliCase):
    def test_browser_firefox_shorthand(self):
        with patch("locamask.browser.launch", return_value=("firefox", ["firefox"])) as mock_launch, \
             patch("locamask.server.serve") as mock_serve:
            self.assertEqual(self.run_cli("browser", "firefox")[0], 0)
            self.assertEqual(mock_launch.call_args.kwargs.get("browser_name"), "firefox")
            mock_serve.assert_not_called()
    def test_browser_serve_shorthand_and_combined(self):
        with patch("locamask.browser.launch", return_value=("firefox", ["firefox"])) as mock_launch, \
             patch("locamask.server.serve") as mock_serve:
            self.assertEqual(self.run_cli("browser", "firefox", "serve")[0], 0)
            self.assertEqual(mock_launch.call_args.kwargs.get("browser_name"), "firefox")
            mock_serve.assert_called_once()
    def test_browser_unknown_token_errors_helpfully(self):
        code, _, err = self.run_cli("browser", "netscape")
        self.assertEqual(code, 2); self.assertIn("unknown browser argument", err)
