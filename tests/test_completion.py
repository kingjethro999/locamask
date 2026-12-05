import unittest
from locamask.completion import BASH_COMPLETION, ZSH_COMPLETION
class TestCompletion(unittest.TestCase):
    def test_scripts_mention_commands(self):
        for script in (BASH_COMPLETION, ZSH_COMPLETION):
            self.assertIn("preset", script); self.assertIn("doctor", script)
if __name__ == "__main__": unittest.main()

class TestPowerShellCompletion(unittest.TestCase):
    def test_powershell_script(self):
        from locamask.completion import POWERSHELL_COMPLETION
        self.assertIn("Register-ArgumentCompleter", POWERSHELL_COMPLETION)
        self.assertIn("locamask", POWERSHELL_COMPLETION)
