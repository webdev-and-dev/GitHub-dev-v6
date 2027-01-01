
# -*- coding: utf-8 -*-

"""
GPA Global Police Authority v4
全球警察總局主程式

總指揮入口：
- AI 中央系統
- 任務調度中心
- Guardrails 安全監督
- 每日 AI 額度管理
- 狀態保存
- 系統日誌
"""

import json
import os
import sys
import fcntl
import tempfile
import traceback

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


# --------------------------------------------------
# GPA 路徑
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

CORE_DIR = BASE_DIR / "core"
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

STATE_FILE = DATA_DIR / "state.json"
SETTINGS_FILE = CONFIG_DIR / "settings.json"

TIMEZONE = ZoneInfo("Asia/Taipei")


# --------------------------------------------------
# 載入核心模組
# --------------------------------------------------

sys.path.insert(
    0,
    str(BASE_DIR)
)

from core.guardrails import Guardrails
from core.ai import AIClient
from core.tasks import TaskEngine


# --------------------------------------------------
# 時間工具
# --------------------------------------------------

def now():

    return datetime.now(TIMEZONE)


def today():

    return now().date().isoformat()


# --------------------------------------------------
# 預設設定
# --------------------------------------------------

DEFAULT_SETTINGS = {

    "system": {
        "name": "GPA Global Police Authority",
        "version": "4.0",
        "language": "zh-TW",
        "timezone": "Asia/Taipei"
    },

    "ai": {
        "provider": "OpenRouter",
        "model": "openrouter/free",
        "daily_limit": 46,
        "max_calls_per_run": 2,
        "automatic_paid_fallback": False,
        "automatic_retry": False
    },

    "guardrails": {
        "max_file_size": 1073741824,
        "max_files_per_run": 100,
        "max_directories_per_run": 100
    },

    "tasks": {
        "enabled": True,
        "daily_theme": True,
        "global_bulletins": True,
        "department_reports": True,
        "fictional_events": True,
        "officer_rankings": True,
        "administrative_reports": True,
        "creative_tasks": True
    }
}


# --------------------------------------------------
# 原子寫入 JSON
# --------------------------------------------------

def atomic_write_json(path, data):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fd, temp_name = tempfile.mkstemp(
        prefix=".gpa-",
        suffix=".tmp",
        dir=str(path.parent)
    )

    try:

        with os.fdopen(
            fd,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2
            )

            file.flush()

            os.fsync(file.fileno())

        os.replace(
            temp_name,
            path
        )

    except Exception:

        try:
            os.unlink(temp_name)
        except OSError:
            pass

        raise


# --------------------------------------------------
# JSON 讀取
# --------------------------------------------------

def read_json(path, default):

    path = Path(path)

    if not path.exists():
        return default.copy()

    try:

        with path.open(
            "r",
            encoding="utf-8"
        ) as file:

            result = json.load(file)

        if not isinstance(result, dict):
            raise ValueError("JSON 根節點必須是物件")

        return result

    except Exception:

        backup = path.with_suffix(
            ".corrupted.json"
        )

        if not backup.exists():

            try:
                path.replace(backup)
            except OSError:
                pass

        return default.copy()


# --------------------------------------------------
# 預設狀態
# --------------------------------------------------

DEFAULT_STATE = {

    "ai_date": "",

    "ai_calls": 0,

    "task_cursor": 0,

    "daily_theme_date": "",

    "daily_theme": "",

    "ranking_generated_date": "",

    "last_run": "",

    "total_runs": 0,

    "history": []
}


# --------------------------------------------------
# 系統日誌
# --------------------------------------------------

def log(message, level="INFO"):

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    line = (
        f"[{now().isoformat()}] "
        f"[{level}] "
        f"{message}\n"
    )

    log_file = LOG_DIR / "gpa.log"

    with log_file.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(line)

    print(line, end="")


# --------------------------------------------------
# 設定載入
# --------------------------------------------------

def load_settings():

    settings = read_json(
        SETTINGS_FILE,
        DEFAULT_SETTINGS
    )

    # 重要限制不能被設定檔放寬
    settings.setdefault("ai", {})

    settings["ai"]["daily_limit"] = 46

    settings["ai"]["model"] = "openrouter/free"

    settings["ai"]["automatic_paid_fallback"] = False

    settings["ai"]["automatic_retry"] = False

    settings["ai"]["max_calls_per_run"] = min(
        2,
        max(
            0,
            int(
                settings["ai"].get(
                    "max_calls_per_run",
                    2
                )
            )
        )
    )

    return settings


# --------------------------------------------------
# 狀態保存
# --------------------------------------------------

def save_state(state):

    atomic_write_json(
        STATE_FILE,
        state
    )


# --------------------------------------------------
# 每日狀態初始化
# --------------------------------------------------

def initialize_daily_state(state):

    current_date = today()

    if state.get("ai_date") != current_date:

        state["ai_date"] = current_date

        state["ai_calls"] = 0

        state["task_cursor"] = 0

        state["daily_theme_date"] = ""

        state["daily_theme"] = ""

        state["ranking_generated_date"] = ""

        log(
            "新的一天，AI 每日額度重設為 46 次"
        )

    calls = int(
        state.get("ai_calls", 0)
    )

    state["ai_calls"] = min(
        46,
        max(0, calls)
    )

    return state


# --------------------------------------------------
# 系統狀態摘要
# --------------------------------------------------

def create_status(
    ai,
    guardrails,
    task_result
):

    return {

        "system": "GPA",

        "version": "4.0",

        "timestamp": now().isoformat(),

        "date": today(),

        "ai": ai.status(),

        "guardrails": guardrails.status(),

        "tasks": task_result

    }


# --------------------------------------------------
# 執行 GPA
# --------------------------------------------------

def run_gpa():

    log("GPA 全球警察總局啟動")

    # 初始化資料夾
    for directory in [
        CORE_DIR,
        CONFIG_DIR,
        DATA_DIR,
        LOG_DIR,
        BASE_DIR / "bulletins",
        BASE_DIR / "departments",
        BASE_DIR / "reports",
        BASE_DIR / "sandbox"
    ]:

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

    # Guardrails
    guardrails = Guardrails(
        BASE_DIR,
        {}
    )

    guardrails.verify_environment()

    # 設定
    settings = load_settings()

    # 狀態
    state = read_json(
        STATE_FILE,
        DEFAULT_STATE
    )

    state = initialize_daily_state(
        state
    )

    save_state(state)

    # AI
    ai = AIClient(
        state=state,
        save_state=save_state
    )

    # 任務中心
    tasks = TaskEngine(
        ai=ai,
        guardrails=guardrails,
        base_dir=BASE_DIR,
        state=state
    )

    if not settings.get(
        "tasks", {}
    ).get("enabled", True):

        log(
            "任務系統已停用"
        )

        return

    # 執行排程
    max_calls = settings["ai"][
        "max_calls_per_run"
    ]

    log(
        f"AI 剩餘額度：{ai.remaining_calls()}/46"
    )

    result = tasks.run_scheduled_tasks(
        max_ai_calls=max_calls
    )

    # 保存任務狀態
    state["last_run"] = now().isoformat()

    state["total_runs"] = int(
        state.get("total_runs", 0)
    ) + 1

    history = state.get(
        "history",
        []
    )

    history.append({

        "timestamp": now().isoformat(),

        "scheduled_tasks": result.get(
            "scheduled_tasks",
            0
        ),

        "ai_remaining": ai.remaining_calls()

    })

    state["history"] = history[-100:]

    save_state(state)

    # 系統狀態報告
    status = create_status(
        ai,
        guardrails,
        result
    )

    atomic_write_json(
        DATA_DIR / "latest_status.json",
        status
    )

    log(
        "GPA 本次任務完成"
    )

    log(
        f"AI 已使用：{ai.status()['used']}/46"
    )

    log(
        f"AI 剩餘：{ai.remaining_calls()}"
    )

    log(
        f"本次任務數：{result['scheduled_tasks']}"
    )

    return status


# --------------------------------------------------
# 主入口
# --------------------------------------------------

def main():

    lock_path = DATA_DIR / "gpa.lock"

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with lock_path.open("w") as lock_file:

        try:

            fcntl.flock(
                lock_file.fileno(),
                fcntl.LOCK_EX | fcntl.LOCK_NB
            )

        except BlockingIOError:

            print(
                "GPA 已有另一個程序執行，本次停止。"
            )

            return 0

        try:

            run_gpa()

            return 0

        except Exception as error:

            log(
                f"系統執行失敗：{type(error).__name__}",
                "ERROR"
            )

            log(
                traceback.format_exc(),
                "ERROR"
            )

            return 1

        finally:

            fcntl.flock(
                lock_file.fileno(),
                fcntl.LOCK_UN
            )


if __name__ == "__main__":

    sys.exit(main())
