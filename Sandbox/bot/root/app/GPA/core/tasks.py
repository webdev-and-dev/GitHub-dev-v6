from __future__ import annotations
from datetime import datetime, timezone
from .fallback import fallback_bulletin

def build_prompt(theme: str) -> str:
    return (
        "為虛構的 GPA 警察局撰寫一份繁體中文公告或短報告。"
        f"今日主題：{theme}。請有標題、發布部門、內容與結語，"
        "清楚標示為虛構模擬，不要冒充真實警方或真實事件。"
    )

def create_daily_content(ai, theme: str):
    if ai and ai.available():
        try:
            return ai.generate(build_prompt(theme))
        except Exception:
            pass
    return fallback_bulletin()
