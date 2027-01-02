import json
from datetime import datetime
from zoneinfo import ZoneInfo
from .fallback import fallback_daily_log

TAIPEI = ZoneInfo("Asia/Taipei")

def should_write_daily_log(now=None):
    now = now or datetime.now(TAIPEI)
    return now.hour == 23 and now.minute >= 30

def write_daily_log(storage, state_store, ai, logger):
    day = state_store.today()
    relative = f"logs/{day}.log"
    if storage.resolve(relative).exists():
        return {"status":"already_written","path":relative,"ai_used":False}

    events_path = f"data/events/{day}.jsonl"
    raw = storage.read_text(events_path, "") or ""
    events = []
    for line in raw.splitlines():
        try:
            item = json.loads(line)
            events.append(f"{item.get('at','')}: {item.get('event','')}")
        except json.JSONDecodeError:
            events.append(line[:400])

    state_before = state_store.read()
    text = None
    ai_used = False
    if ai.available() and state_store.reserve_log_call():
        prompt = (
            f"以繁體中文撰寫 GPA 虛構警察局 {day} 每日總結日誌。"
            "只能根據事件紀錄描述已發生事項，不得捏造檔案操作。"
            "包含活動摘要、檔案變更、錯誤、額度使用、未完成事項及明日方向。"
            "清楚標示為虛構模擬。\\n事件紀錄：\\n" + "\\n".join(events)[:12000]
        )
        try:
            text = ai.generate(prompt, max_tokens=2200)
            ai_used = True
        except Exception as exc:
            logger.exception("Daily AI log failed: %s", exc)

    if not text:
        text = fallback_daily_log(day, events, state_store.read())
    storage.write_text(relative, text.rstrip() + "\\n")
    logger.info("Daily log written: %s", relative)
    return {"status":"written","path":relative,"ai_used":ai_used}
