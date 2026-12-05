import os, unittest
from pathlib import Path
from unittest.mock import patch
from locamask import paths
class TestPaths(unittest.TestCase):
    def test_locamask_home_override(self):
        with patch.dict(os.environ, {"LOCAMASK_HOME": "/tmp/lm-test"}):
            self.assertEqual(paths.config_dir(), Path("/tmp/lm-test"))
            self.assertEqual(paths.profiles_path(), Path("/tmp/lm-test/profiles.json"))
            self.assertEqual(paths.state_path(), Path("/tmp/lm-test/state.json"))
    def test_xdg_config(self):
        env = {k:v for k,v in os.environ.items() if k != "LOCAMASK_HOME"}
        env["XDG_CONFIG_HOME"] = "/tmp/xdg"
        with patch.dict(os.environ, env, clear=True):
            if os.name != "nt": self.assertEqual(paths.config_dir(), Path("/tmp/xdg/locamask"))
if __name__ == "__main__": unittest.main()
