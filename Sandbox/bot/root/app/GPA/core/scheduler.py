from datetime import datetime, timezone
from .tasks import create_daily_content
from .fallback import THEMES

def choose_theme(state):
    data = state.read()
    index = int(data.get("cycles", 0)) % len(THEMES)
    return THEMES[index]
