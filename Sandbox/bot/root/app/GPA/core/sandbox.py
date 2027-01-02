from __future__ import annotations
from pathlib import Path
from .storage import Storage
from .validator import inspect_python_source, validate_generated_text

class CodeSandbox:
    """Inert-code workspace. Generated programs are inspected and stored, never run."""
    def __init__(self, storage: Storage):
        self.storage = storage

    def store_generated_source(self, relative_path: str, source: str):
        source = validate_generated_text(source)
        report = inspect_python_source(source)
        if not report["valid_syntax"]:
            raise ValueError(report["error"])
        if not relative_path.startswith("generated/"):
            raise ValueError("Generated source must be stored under generated/")
        self.storage.write_text(relative_path, source)
        self.storage.write_json(relative_path + ".inspection.json", report)
        return report
