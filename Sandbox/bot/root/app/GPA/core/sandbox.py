from __future__ import annotations
import json
from pathlib import Path
from .guardrails import safe_relative_path
from .storage import Storage
from .validator import (
    inspect_python_source,
    validate_generated_text
)
class CodeSandbox:
    """
    GPA 惰性程式碼工作區。
    可以檢查及保存 AI 產生的程式碼，
    但絕不執行生成的程式碼。
    """
    def __init__(self, storage: Storage):
        self.storage = storage
    def store_generated_source(
        self,
        relative_path: str,
        source: str
    ):
        relative = safe_relative_path(relative_path)
        if not relative.parts or relative.parts[0] != "generated":
            raise ValueError(
                "Generated source must be stored under generated/"
            )
        source = validate_generated_text(source)
        report = inspect_python_source(source)
        if not report["valid_syntax"]:
            raise ValueError(report["error"])
        self.storage.write_text(
            str(relative),
            source,
            overwrite=False
        )
        report_path = str(relative) + ".inspection.json"
        report_text = json.dumps(
            report,
            ensure_ascii=False,
            indent=2
        ) + "\n"
        self.storage.write_text(
            report_path,
            report_text,
            overwrite=False
        )
        return report
