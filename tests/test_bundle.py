import json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class TestBundleExtension(unittest.TestCase):
    def test_both_zips_build_with_correct_manifests(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(ROOT/"scripts"/"bundle-extension.py"), "all", "--outdir", d],
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            version = (ROOT/"VERSION").read_text(encoding="utf-8").strip()
            with zipfile.ZipFile(Path(d)/"locamask-chrome.zip") as chrome, \
                 zipfile.ZipFile(Path(d)/"locamask-firefox.zip") as firefox:
                cm = json.loads(chrome.read("manifest.json")); fm = json.loads(firefox.read("manifest.json"))
                self.assertEqual(cm["background"], {"service_worker": "background.js"})
                self.assertEqual(fm["background"], {"scripts": ["background.js"]})
                self.assertEqual(cm["version"], version); self.assertEqual(fm["version"], version)
                for z in (chrome, firefox):
                    self.assertEqual(z.namelist().count("manifest.json"), 1)
                    self.assertNotIn("manifest.firefox.json", z.namelist())
                    self.assertIn("page.js", z.namelist()); self.assertIn("popup.html", z.namelist())

class TestReleaseWorkflowAssets(unittest.TestCase):
    def test_release_workflow_bundles_extensions(self):
        wf = (ROOT/".github"/"workflows"/"release.yml").read_text(encoding="utf-8")
        self.assertIn("bundle-extension.py all", wf)
        self.assertIn("dist-extension/*.zip", wf)
