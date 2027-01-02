from __future__ import annotations
import json, os, tempfile
from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager

class StateStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _day(self):
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def read(self):
        if not self.path.exists():
            return {"date": self._day(), "ai_calls": 0, "cycles": 0}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        if data.get("date") != self._day():
            data = {"date": self._day(), "ai_calls": 0, "cycles": 0}
        data.setdefault("ai_calls", 0)
        data.setdefault("cycles", 0)
        return data

    def write(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".state-", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def remaining(self, limit=46):
        return max(0, limit - int(self.read().get("ai_calls", 0)))

    def record_ai_call(self, limit=46):
        data = self.read()
        if int(data.get("ai_calls", 0)) >= limit:
            return False
        data["ai_calls"] = int(data.get("ai_calls", 0)) + 1
        self.write(data)
        return True

    def record_cycle(self):
        data = self.read()
        data["cycles"] = int(data.get("cycles", 0)) + 1
        self.write(data)
