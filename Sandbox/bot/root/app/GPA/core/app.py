import json
import os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from .guardrails import authorized_root
from .storage import Storage
from .state import StateStore
from .ai import AIClient
from .autonomy import Autonomy
from .daily_log import should_write_daily_log, write_daily_log
from .logger import make_logger
TAIPEI = ZoneInfo("Asia/Taipei")
DEFAULTS = {
    "workspace_relative_root": "Sandbox/bot/root/app/GPA",
    "daily_activity_limit": 45,
    "daily_log_reserve": 1,
    "daily_total_limit": 46,
    "timezone": "Asia/Taipei",
    "daily_log_after": "23:30",
    "model": "openai/gpt-4o-mini",
    "max_new_files_per_run": 30,
    "max_new_dirs_per_run": 20,
    "max_file_bytes": 262144,
    "max_operations_per_run": 10
}
class GPAApp:
    def __init__(self, workspace: Path):
        self.workspace = workspace.resolve()
        self.root = authorized_root(self.workspace)
        self.root.mkdir(parents=True, exist_ok=True)
        self._bootstrap()
        config = json.loads(
            (self.root / "config/settings.json")
            .read_text(encoding="utf-8")
        )
        self.config = {**DEFAULTS, **config}
        if (
            self.config["workspace_relative_root"]
            != DEFAULTS["workspace_relative_root"]
        ):
            raise ValueError("GPA authorized root is immutable")
        self.storage = Storage(
            self.root,
            int(self.config["max_new_files_per_run"]),
            int(self.config["max_new_dirs_per_run"]),
            int(self.config["max_file_bytes"])
        )
        self.state = StateStore(
            self.root / "data/state.json"
        )
        self.ai = AIClient(self.config["model"])
        self.logger = make_logger(
            self.root / "logs/gpa.log"
        )
    def _bootstrap(self):
        folders = [
            "core",
            "config",
            "data",
            "data/events",
            "logs",
            "activities",
            "bulletins",
            "departments",
            "awards",
            "elections",
            "generated",
            "rankings",
            "reports",
            "simulations"
        ]
        for folder in folders:
            (self.root / folder).mkdir(
                parents=True,
                exist_ok=True
            )
        defaults = {
            "config/settings.json": DEFAULTS,
            "config/departments.json": [],
            "config/themes.json": [
                "社區守望日",
                "全球文化交流",
                "科技創意展"
            ],
            "data/officers.json": [],
            "data/statistics.json": {
                "activities": 0,
                "files_created": 0
            }
        }
        for relative, value in defaults.items():
            path = self.root / relative
            if not path.exists():
                path.write_text(
                    json.dumps(
                        value,
                        ensure_ascii=False,
                        indent=2
                    ) + "\n",
                    encoding="utf-8"
                )
    def run_cycle(self):
        # Workflow controls the scheduled execution mode.
        mode = os.getenv(
            "GPA_RUN_MODE",
            "auto"
        ).strip().lower()
        if mode not in {
            "auto",
            "activity",
            "daily_log"
        }:
            raise ValueError(
                f"Unsupported GPA_RUN_MODE: {mode}"
            )
        now = datetime.now(TAIPEI)
        # Dedicated daily log execution.
        # This remains a log run even if GitHub starts late.
        if (
            mode == "daily_log"
            or (
                mode == "auto"
                and should_write_daily_log(now)
            )
        ):
            result = write_daily_log(
                self.storage,
                self.state,
                self.ai,
                self.logger
            )
            self.state.record_cycle()
            return {
                "mode": "daily_log",
                **result,
                "quota": self.state.snapshot()
            }
        # Local fallback when API key is unavailable.
        if not self.ai.available():
            result = Autonomy(
                self.ai,
                self.storage,
                self.logger
            ).fallback("API key unavailable")
            self.state.record_cycle()
            return {
                "mode": "local_fallback",
                **result,
                "quota": self.state.snapshot()
            }
        # Reserve activity quota before making an AI request.
        # Failed AI requests still consume the reserved quota.
        if not self.state.reserve_activity_call():
            self.state.record_cycle()
            return {
                "mode": "idle",
                "reason": (
                    "45 activity AI calls used; "
                    "daily-log reserve protected"
                ),
                "quota": self.state.snapshot()
            }
        autonomy = Autonomy(
            self.ai,
            self.storage,
            self.logger
        )
        try:
            result = autonomy.run()
        except Exception as exc:
            self.logger.exception(
                "Autonomous AI activity failed"
            )
            result = autonomy.fallback(
                f"AI request or validation failed: {exc}"
            )
        self.state.record_cycle()
        return {
            "mode": "activity",
            **result,
            "quota": self.state.snapshot()
        }
