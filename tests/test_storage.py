import os, stat, tempfile, unittest
from pathlib import Path
from locamask.storage import read_json, write_json
class TestStorage(unittest.TestCase):
    def test_round_trip_default_and_perms(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"sub"/"x.json"
            self.assertEqual(read_json(p, default={}), {})
            write_json(p, {"a": 1})
            self.assertEqual(read_json(p), {"a": 1})
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(os.stat(p).st_mode), 0o600)
    def test_corrupt_json_raises(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"x.json"; p.write_text("not json", encoding="utf-8")
            with self.assertRaises(Exception): read_json(p)
if __name__ == "__main__": unittest.main()
