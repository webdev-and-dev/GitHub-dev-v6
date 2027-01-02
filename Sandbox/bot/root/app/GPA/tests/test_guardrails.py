import tempfile, unittest
from pathlib import Path
from core.guardrails import authorized_root, safe_path, BoundaryError

class GuardrailTests(unittest.TestCase):
    def test_expected_root(self):
        with tempfile.TemporaryDirectory() as d:
            root = authorized_root(Path(d))
            self.assertEqual(root, (Path(d)/"Sandbox/bot/root/app/GPA").resolve())

    def test_reject_parent_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            root = authorized_root(Path(d))
            with self.assertRaises(BoundaryError):
                safe_path(root, "../outside.txt")

    def test_reject_absolute(self):
        with tempfile.TemporaryDirectory() as d:
            root = authorized_root(Path(d))
            with self.assertRaises(BoundaryError):
                safe_path(root, "/tmp/outside.txt")

if __name__ == "__main__":
    unittest.main()
