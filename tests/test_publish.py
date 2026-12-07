import os, subprocess, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class TestManualPublishing(unittest.TestCase):
    def test_env_is_gitignored_and_example_safe(self):
        ignore = (ROOT/".gitignore").read_text(encoding="utf-8")
        self.assertIn("\n.env\n", "\n"+ignore)
        self.assertIn("!.env.example", ignore)
        example = (ROOT/".env.example").read_text(encoding="utf-8")
        self.assertIn("PYPI_API_TOKEN=pypi-...", example)
        self.assertNotIn("AgEI", example)  # no real token material committed
    def test_publish_script_is_manual_and_token_from_env(self):
        script = (ROOT/"scripts"/"publish-pypi.sh").read_text(encoding="utf-8")
        self.assertIn("PYPI_API_TOKEN", script)
        self.assertIn("twine", script); self.assertIn("upload", script)
        self.assertIn("--dry-run", script)
        if os.name == "posix":  # Windows checkouts don't preserve exec bits
            self.assertTrue((ROOT/"scripts"/"publish-pypi.sh").stat().st_mode & 0o111)
        if __import__("shutil").which("sh"):
            r = subprocess.run(["sh", "-n", str(ROOT/"scripts"/"publish-pypi.sh")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
    def test_no_automated_pypi_workflow(self):
        self.assertFalse((ROOT/".github"/"workflows"/"pypi.yml").exists())
if __name__ == "__main__": unittest.main()
