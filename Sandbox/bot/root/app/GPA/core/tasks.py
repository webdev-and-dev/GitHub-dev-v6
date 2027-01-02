from __future__ import annotations
from .fallback import fallback_activity
def build_prompt(theme: str) -> str:
    return (
        "為虛構的 GPA 警察局撰寫一份繁體中文公告或短報告。"
        f"今日主題：{theme}。"
        "請包含標題、發布部門、內容與結語。"
        "清楚標示為虛構模擬，不要冒充真實警方或真實事件。"
        "不得產生真實個人資料或機密資訊。"
    )
def create_daily_content(ai, theme: str):
    if ai and ai.available():
        try:
            return ai.generate(
                build_prompt(theme),
                max_tokens=1600
            )
        except Exception:
            pass
    return (
        "# GPA 虛構警察局活動公告\n\n"
        f"**今日主題：** {theme}\n\n"
        f"**活動內容：** {fallback_activity()}\n\n"
        "本公告為虛構模擬內容。\n"
    )
