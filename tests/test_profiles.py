import tempfile, unittest
from pathlib import Path
from locamask.models import Profile
from locamask import profiles
class TestProfiles(unittest.TestCase):
    def test_brief_presets_exist(self):
        names = {p.name for p in profiles.list_profiles(Path("/nonexistent/profiles.json"))}
        self.assertIn("school-gate", names); self.assertIn("brothers-school", names)
        sg = profiles.get_profile("school-gate", Path("/nonexistent/profiles.json"))
        self.assertEqual((sg.latitude, sg.longitude), (8.84979, 7.87825))
    def test_user_crud(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/"profiles.json"
            profiles.save_user_profile(Profile("My Place", 8.85, 7.91, "home"), path=f)
            self.assertEqual(profiles.get_profile("my place", path=f).note, "home")
            profiles.remove_user_profile("my place", path=f)
            with self.assertRaises(Exception): profiles.get_profile("my place", path=f)
    def test_cannot_remove_builtin_or_bad_name(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/"profiles.json"
            with self.assertRaises(Exception): profiles.remove_user_profile("school-gate", path=f)
            with self.assertRaises(Exception): profiles.normalize_name("bad!!name")
if __name__ == "__main__": unittest.main()
