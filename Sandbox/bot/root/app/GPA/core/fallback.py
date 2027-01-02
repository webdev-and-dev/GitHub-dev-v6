import random
def fallback_activity():
    choices = [
        "整理虛構部門活動資料與索引。",
        "建立一份社區友善活動企劃。",
        "更新虛構警員表揚紀錄。",
        "規劃跨部門文化交流活動。",
        "整理模擬事件的非敏感摘要。",
        "建立城市公共安全宣導文案。",
        "為虛構警察局設計一個主題日。"
    ]
    return random.choice(choices)
def fallback_daily_log(day, events, state):
    lines = [
        f"GPA 每日自主行動日誌 | {day}",
        "本日誌由本地備援引擎產生。",
        "",
        f"自主活動 AI 呼叫：{state.get('activity_calls', 0)}/45",
        f"日誌 AI 額度已預留：{bool(state.get('log_call_used'))}",
        f"本日排程循環：{state.get('cycles', 0)}",
        "",
        "## 今日活動紀錄"
    ]
    lines.extend(
        [f"- {event}" for event in events]
        if events
        else ["- 沒有可用活動紀錄。"]
    )
    lines += [
        "",
        "## 備註",
        "- 所有內容均為虛構模擬。",
        ""
    ]
    return "\n".join(lines)
