import tempfile, unittest
from pathlib import Path
from core.guardrails import safe_relative_path, validate_text
from core.storage import Storage

class GuardrailTests(unittest.TestCase):
    def test_parent_traversal_rejected(self):
        with self.assertRaises(ValueError): safe_relative_path("../outside")
    def test_absolute_path_rejected(self):
        with self.assertRaises(ValueError): safe_relative_path("/tmp/outside")
    def test_secret_like_content_rejected(self):
        with self.assertRaises(ValueError): validate_text("ghp_exampletoken")
    def test_storage_write_and_read(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Storage(Path(folder))
            store.write_text("notes/test.txt","hello")
            self.assertEqual(store.read_text("notes/test.txt"),"hello")

if __name__ == "__main__": unittest.main()
