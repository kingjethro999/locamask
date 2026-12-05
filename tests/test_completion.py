import unittest
from locamask.completion import BASH_COMPLETION, ZSH_COMPLETION
class TestCompletion(unittest.TestCase):
    def test_scripts_mention_commands(self):
        for script in (BASH_COMPLETION, ZSH_COMPLETION):
            self.assertIn("preset", script); self.assertIn("doctor", script)
if __name__ == "__main__": unittest.main()
