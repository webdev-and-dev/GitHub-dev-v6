import tempfile, unittest
from pathlib import Path
from core.state import StateStore

class StateTests(unittest.TestCase):
    def test_daily_limit(self):
        with tempfile.TemporaryDirectory() as d:
            s = StateStore(Path(d)/"state.json")
            for _ in range(46):
                self.assertTrue(s.record_ai_call())
            self.assertFalse(s.record_ai_call())
            self.assertEqual(s.remaining(), 0)

if __name__ == "__main__":
    unittest.main()
