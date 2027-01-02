import tempfile, unittest
from pathlib import Path
from core.state import StateStore

class StateTests(unittest.TestCase):
    def test_activity_limit_is_45(self):
        with tempfile.TemporaryDirectory() as folder:
            state = StateStore(Path(folder)/"state.json")
            for _ in range(45):
                self.assertTrue(state.reserve_activity_call())
            self.assertFalse(state.reserve_activity_call())
    def test_daily_log_reserve_only_once(self):
        with tempfile.TemporaryDirectory() as folder:
            state = StateStore(Path(folder)/"state.json")
            self.assertTrue(state.reserve_log_call())
            self.assertFalse(state.reserve_log_call())

if __name__ == "__main__": unittest.main()
