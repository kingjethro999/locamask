import json, unittest
from pathlib import Path
from locamask.models import Profile
ROOT = Path(__file__).resolve().parent.parent
class TestExamples(unittest.TestCase):
    def test_example_profiles_valid(self):
        data = json.loads((ROOT/"examples"/"profiles.json").read_text(encoding="utf-8"))
        self.assertEqual(data["format"], "locamask-export")
        for item in data["profiles"]:
            Profile.from_dict(item)
        self.assertGreaterEqual(len(data["profiles"]), 2)
if __name__ == "__main__": unittest.main()
