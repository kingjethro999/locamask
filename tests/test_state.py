import tempfile, unittest
from pathlib import Path
from locamask.models import Profile
from locamask.state import StateStore
class TestState(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); d = Path(self.tmp.name)
        self.store = StateStore(d/"state.json", d/"history.json")
    def tearDown(self): self.tmp.cleanup()
    def test_default_disabled(self): self.assertFalse(self.store.load().enabled)
    def test_activate_toggle_history(self):
        p = Profile("school-gate", 8.84979, 7.87825)
        self.store.activate(p); self.assertTrue(self.store.load().enabled)
        self.store.toggle(); self.assertFalse(self.store.load().enabled)
        self.store.toggle(); self.assertTrue(self.store.load().enabled)  # re-uses last profile
        actions = [h["action"] for h in self.store.history(10)]
        self.assertEqual(actions[0], "activate"); self.assertIn("deactivate", actions)
    def test_toggle_with_nothing_set_raises(self):
        with self.assertRaises(Exception): self.store.toggle()
    def test_reset(self):
        self.store.activate_coordinates(8.85, 7.91); self.store.reset()
        self.assertFalse(self.store.load().enabled)
if __name__ == "__main__": unittest.main()
