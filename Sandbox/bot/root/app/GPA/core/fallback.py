from datetime import datetime, timezone
import random

THEMES = ["社區守望", "失物協尋", "交通安全", "警民合作", "城市文化", "榮譽表揚"]
DEPARTMENTS = ["社區警務部", "交通管理部", "公共關係部", "案件紀錄部", "訓練與發展部"]

def fallback_bulletin():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    theme = random.choice(THEMES)
    dept = random.choice(DEPARTMENTS)
    return (f"# GPA 虛構警局公告｜{now}\\n\\n"
            f"**主題：{theme}**\\n**發布單位：{dept}**\\n\\n"
            "本公告屬於 GPA 虛構模擬世界。請各部門持續更新內部紀錄，"
            "並以尊重、透明及社區合作為原則。")
