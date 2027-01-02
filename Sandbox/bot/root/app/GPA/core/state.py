import json, os, tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TAIPEI = ZoneInfo("Asia/Taipei")

class StateStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def today(self):
        return datetime.now(TAIPEI).strftime("%Y%m%d")

    def _fresh(self, day):
        return {"date": day, "activity_calls": 0, "log_call_used": False,
                "cycles": 0, "last_activity_at": None}

    def read(self):
        day = self.today()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Invalid state")
        except (OSError, ValueError, json.JSONDecodeError):
            data = self._fresh(day)
        if data.get("date") != day:
            data = self._fresh(day)
        data.setdefault("activity_calls", 0)
        data.setdefault("log_call_used", False)
        data.setdefault("cycles", 0)
        return data

    def write(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=".state-", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, self.path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def reserve_activity_call(self):
        data = self.read()
        if int(data["activity_calls"]) >= 45:
            return False
        data["activity_calls"] += 1
        data["last_activity_at"] = datetime.now(TAIPEI).isoformat()
        self.write(data)
        return True

    def reserve_log_call(self):
        data = self.read()
        if data["log_call_used"]:
            return False
        data["log_call_used"] = True
        self.write(data)
        return True

    def record_cycle(self):
        data = self.read()
        data["cycles"] = int(data.get("cycles", 0)) + 1
        self.write(data)

    def remaining_activity(self):
        return max(0, 45 - int(self.read()["activity_calls"]))

    def snapshot(self):
        data = self.read()
        used = int(data["activity_calls"]) + int(bool(data["log_call_used"]))
        return {**data, "total_reserved": used, "remaining_total": max(0, 46-used)}
