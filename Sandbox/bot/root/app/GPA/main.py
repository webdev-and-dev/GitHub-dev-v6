
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GPA Global Police Authority
全球警察總局主控制中心

Version: 1.0.0
Language: Traditional Chinese
Timezone: Asia/Taipei
"""

import json
import os
import sys
import traceback

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from core.ai import AIClient
from core.guardrails import Guardrails
from core.tasks import TaskEngine


# ============================================================
# 基本設定
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

TIMEZONE = ZoneInfo("Asia/Taipei")

CONFIG_FILE = BASE_DIR / "config" / "settings.json"
STATE_FILE = BASE_DIR / "data" / "state.json"
LOG_DIR = BASE_DIR / "logs"

MAX_DAILY_AI_CALLS = 46

VERSION = "1.0.0"


# ============================================================
# 時間工具
# ============================================================

def current_time():
    return datetime.now(TIMEZONE)


def current_date():
    return current_time().strftime("%Y-%m-%d")


def timestamp():
    return current_time().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# 系統輸出
# ============================================================

def print_banner():
    print("=" * 58)
    print("🚔 GPA 全球警察總局")
    print("GLOBAL POLICE AUTHORITY")
    print("=" * 58)
    print(f"系統版本：{VERSION}")
    print(f"台灣時間：{timestamp()}")
    print("系統狀態：啟動中")
    print("=" * 58)


# ============================================================
# 設定檔
# ============================================================

def load_config():
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"找不到設定檔：{CONFIG_FILE}"
        )

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        config = json.load(file)

    return config


# ============================================================
# 狀態管理
# ============================================================

def default_state():
    return {
        "date": current_date(),
        "ai_calls": 0,
        "total_runs": 0,
        "total_tasks": 0,
        "last_run": None,
        "system_status": "online",
        "history": []
    }


def load_state():
    STATE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not STATE_FILE.exists():
        return default_state()

    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)

        if not isinstance(state, dict):
            raise ValueError("狀態資料格式錯誤")

        if state.get("date") != current_date():
            state = default_state()

        state.setdefault("ai_calls", 0)
        state.setdefault("total_runs", 0)
        state.setdefault("total_tasks", 0)
        state.setdefault("history", [])

        return state

    except (json.JSONDecodeError, ValueError):
        print("⚠️ 狀態檔案異常，建立新狀態。")
        return default_state()


def save_state(state):
    STATE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_file = STATE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            state,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_file.replace(STATE_FILE)


# ============================================================
# 日誌系統
# ============================================================

def write_log(message):
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = LOG_DIR / f"{current_date()}.log"

    with log_file.open("a", encoding="utf-8") as file:
        file.write(
            f"[{timestamp()}] {message}\n"
        )

    print(message)


# ============================================================
# AI 額度控制
# ============================================================

def ai_budget_available(state):
    return (
        state["ai_calls"] < MAX_DAILY_AI_CALLS
    )


def consume_ai_call(state):
    if not ai_budget_available(state):
        return False

    state["ai_calls"] += 1
    save_state(state)

    return True


# ============================================================
# 任務執行
# ============================================================

def execute_gpa():

    print_banner()

    config = load_config()
    state = load_state()

    state["total_runs"] += 1
    state["last_run"] = timestamp()

    save_state(state)

    write_log("GPA 系統成功啟動。")

    guardrails = Guardrails(BASE_DIR, config)

    ai_client = AIClient(
        api_key=os.environ.get("OPENROUTER_API_KEY"),
        model=config.get("ai", {}).get(
            "model",
            "openrouter/free"
        ),
        state=state,
        save_callback=save_state,
        budget_checker=ai_budget_available,
        consume_callback=consume_ai_call
    )

    task_engine = TaskEngine(
        base_dir=BASE_DIR,
        config=config,
        state=state,
        ai_client=ai_client,
        guardrails=guardrails,
        log_callback=write_log
    )

    # 執行前安全檢查
    guardrails.verify_environment()

    # 執行每日任務
    results = task_engine.run_cycle()

    state["total_tasks"] += len(results)

    state["history"].append({
        "time": timestamp(),
        "tasks": len(results),
        "ai_calls": state["ai_calls"]
    })

    # 只保留最近 30 筆紀錄
    state["history"] = state["history"][-30:]

    save_state(state)

    write_log(
        f"本次任務完成：{len(results)} 項"
    )

    write_log(
        f"今日 AI 呼叫：{state['ai_calls']}/{MAX_DAILY_AI_CALLS}"
    )

    write_log("GPA 本次運作結束。")


# ============================================================
# 主程式
# ============================================================

if __name__ == "__main__":

    try:
        execute_gpa()

    except Exception as error:

        LOG_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        error_file = LOG_DIR / f"{current_date()}-error.log"

        with error_file.open("a", encoding="utf-8") as file:
            file.write(
                f"\n[{timestamp()}] {type(error).__name__}: {error}\n"
            )

            file.write(traceback.format_exc())

        print("🚨 GPA 系統發生錯誤。")
        print(f"錯誤類型：{type(error).__name__}")
        print("詳細資料已寫入錯誤日誌。")

        sys.exit(1)
