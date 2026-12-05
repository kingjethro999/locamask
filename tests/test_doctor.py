import tempfile, unittest
from pathlib import Path
from locamask.doctor import format_report, run_checks
from locamask.state import StateStore
class TestDoctor(unittest.TestCase):
    def test_checks_shape(self):
        with tempfile.TemporaryDirectory() as d:
            checks = run_checks(StateStore(Path(d)/"s.json", Path(d)/"h.json"))
            names = {c["name"] for c in checks}
            self.assertTrue({"python", "state", "extension", "browser"} <= names)
            self.assertIn("IP-based", format_report(checks))
if __name__ == "__main__": unittest.main()
