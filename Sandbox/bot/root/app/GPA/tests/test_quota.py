import tempfile
import unittest
from pathlib import Path
from core.state import StateStore
class QuotaTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.state_path = Path(self.temp_dir.name) / "state.json"
        self.store = StateStore(self.state_path)
    def tearDown(self):
        self.temp_dir.cleanup()
    def test_activity_quota_is_limited_to_45(self):
        for _ in range(45):
            self.assertTrue(self.store.reserve_activity_call())
        self.assertFalse(self.store.reserve_activity_call())
        self.assertEqual(self.store.remaining_activity(), 0)
    def test_daily_log_can_only_be_reserved_once(self):
        self.assertTrue(self.store.reserve_log_call())
        self.assertFalse(self.store.reserve_log_call())
    def test_total_quota_is_46(self):
        for _ in range(45):
            self.assertTrue(self.store.reserve_activity_call())
        self.assertTrue(self.store.reserve_log_call())
        snapshot = self.store.snapshot()
        self.assertEqual(snapshot["total_reserved"], 46)
        self.assertEqual(snapshot["remaining_total"], 0)
    def test_activity_and_log_quotas_are_independent(self):
        self.assertTrue(self.store.reserve_log_call())
        for _ in range(45):
            self.assertTrue(self.store.reserve_activity_call())
        self.assertFalse(self.store.reserve_log_call())
        self.assertFalse(self.store.reserve_activity_call())
        snapshot = self.store.snapshot()
        self.assertEqual(snapshot["activity_calls"], 45)
        self.assertTrue(snapshot["log_call_used"])
        self.assertEqual(snapshot["total_reserved"], 46)
    def test_quota_resets_on_new_day(self):
        self.store.today = lambda: "20270102"
        for _ in range(45):
            self.assertTrue(self.store.reserve_activity_call())
        self.assertTrue(self.store.reserve_log_call())
        self.store.today = lambda: "20270103"
        snapshot = self.store.snapshot()
        self.assertEqual(snapshot["activity_calls"], 0)
        self.assertFalse(snapshot["log_call_used"])
        self.assertEqual(snapshot["total_reserved"], 0)
        self.assertEqual(snapshot["remaining_total"], 46)
    def test_failed_reservation_does_not_increase_quota(self):
        for _ in range(45):
            self.store.reserve_activity_call()
        before = self.store.snapshot()
        self.assertFalse(self.store.reserve_activity_call())
        after = self.store.snapshot()
        self.assertEqual(
            before["activity_calls"],
            after["activity_calls"]
        )
        self.assertEqual(
            before["total_reserved"],
            after["total_reserved"]
        )
if __name__ == "__main__":
    unittest.main()
