from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json
from .guardrails import authorized_root
from .storage import Storage
from .state import StateStore
from .ai import AIClient
from .scheduler import choose_theme
from .tasks import create_daily_content
from .logger import make_logger

DEFAULTS = {
    "workspace_relative_root": "Sandbox/bot/root/app/GPA",
    "daily_ai_limit": 46,
    "max_new_files_per_run": 100,
    "max_new_dirs_per_run": 100,
    "model": "openai/gpt-4o-mini"
}

class GPAApp:
    def __init__(self, workspace: Path, offline=False):
        self.workspace = workspace.resolve()
        self.root = authorized_root(self.workspace)
        self.root.mkdir(parents=True, exist_ok=True)
        self.storage = Storage(self.root, 100, 100)
        self._bootstrap()
        cfg = json.loads(self.storage.read_text("config/settings.json", "{}"))
        self.config = {**DEFAULTS, **cfg}
        if self.config["workspace_relative_root"] != DEFAULTS["workspace_relative_root"]:
            raise ValueError("workspace_relative_root is fixed by the safety boundary")
        self.state = StateStore(self.root / "data/state.json")
        self.ai = None if offline else AIClient(self.state, self.config["model"])
        self.logger = make_logger(self.root / "logs/gpa.log")

    def _bootstrap(self):
        for folder in ["core", "config", "data", "bulletins", "departments", "reports",
                       "logs", "rankings", "elections", "awards", "simulations",
                       "activities", "generated"]:
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        settings = self.root / "config/settings.json"
        if not settings.exists():
            settings.write_text(json.dumps(DEFAULTS, ensure_ascii=False, indent=2), encoding="utf-8")
        for name, value in {
            "departments.json": [{"name":"社區警務部","status":"active"},
                                 {"name":"交通管理部","status":"active"},
                                 {"name":"公共關係部","status":"active"}],
            "themes.json": ["社區守望","失物協尋","交通安全","警民合作","城市文化","榮譽表揚"],
            "officers.json": [],
            "statistics.json": {"announcements":0,"reports":0}
        }.items():
            p = self.root / "data" / name
            if not p.exists():
                p.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")

    def run_cycle(self):
        theme = choose_theme(self.state)
        content = create_daily_content(self.ai, theme)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        rel = f"bulletins/{stamp}-bulletin.md"
        self.storage.write_text(rel, content + "\n")
        stats_path = self.root / "data/statistics.json"
        stats = json.loads(stats_path.read_text(encoding="utf-8"))
        stats["announcements"] = int(stats.get("announcements", 0)) + 1
        stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
        self.state.record_cycle()
        self.logger.info("Cycle completed; theme=%s; output=%s", theme, rel)
        return {"status":"ok","theme":theme,"output":rel,
                "ai_calls_remaining":self.state.remaining(46),
                "authorized_root":str(self.root)}
