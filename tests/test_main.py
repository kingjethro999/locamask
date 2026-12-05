import os, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class TestPythonModuleEntry(unittest.TestCase):
    def test_python_m_locamask_version_and_status(self):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ); env["LOCAMASK_HOME"] = d
            v = subprocess.run([sys.executable, "-m", "locamask", "--version"], cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(v.returncode, 0); self.assertIn("locamask", v.stdout)
            s = subprocess.run([sys.executable, "-m", "locamask", "preset", "use", "school-gate"], cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(s.returncode, 0, s.stderr)
            self.assertIn("school-gate", s.stdout)
if __name__ == "__main__": unittest.main()
