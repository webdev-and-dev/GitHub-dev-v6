
# -*- coding: utf-8 -*-

"""
GPA AI Central Intelligence v4

功能：
1. OpenRouter API
2. openrouter/free 模型
3. 每日最多 46 次 AI 呼叫
4. 呼叫前先消耗額度
5. 不自動重試
6. 不輸出 API Key
7. API 失敗時使用本地備援
8. 不允許自動付費模型切換
"""

import json
import os
import urllib.request
import urllib.error

from datetime import datetime
from zoneinfo import ZoneInfo


class AIClient:

    VERSION = "4.0"

    MODEL = "openrouter/free"

    DAILY_LIMIT = 46

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    TIMEZONE = ZoneInfo("Asia/Taipei")

    def __init__(self, state, save_state=None):

        self.state = state
        self.save_state = save_state

        self.api_key = os.environ.get(
            "OPENROUTER_API_KEY", ""
        )

        self.fallback_enabled = True

    # --------------------------------------------------
    # 日期
    # --------------------------------------------------

    def today(self):

        return datetime.now(
            self.TIMEZONE
        ).date().isoformat()

    # --------------------------------------------------
    # 初始化額度
    # --------------------------------------------------

    def _initialize_budget(self):

        today = self.today()

        if self.state.get("ai_date") != today:

            self.state["ai_date"] = today
            self.state["ai_calls"] = 0

            if self.save_state:
                self.save_state(self.state)

        self.state.setdefault("ai_calls", 0)

    # --------------------------------------------------
    # 額度檢查
    # --------------------------------------------------

    def remaining_calls(self):

        self._initialize_budget()

        return max(
            0,
            self.DAILY_LIMIT -
            int(self.state.get("ai_calls", 0))
        )

    # --------------------------------------------------
    # 消耗額度
    # --------------------------------------------------

    def consume_budget(self):

        self._initialize_budget()

        calls = int(
            self.state.get("ai_calls", 0)
        )

        if calls >= self.DAILY_LIMIT:
            return False

        # 先消耗，再呼叫 API
        self.state["ai_calls"] = calls + 1

        if self.save_state:
            self.save_state(self.state)

        return True

    # --------------------------------------------------
    # 本地備援
    # --------------------------------------------------

    def local_fallback(self, topic):

        messages = [

            f"GPA 全球警察總局今日專題：{topic}。"
            "各部門應持續提升行政效率。",

            f"全球模擬觀察：{topic}。"
            "目前維持正常虛構演練狀態。",

            f"GPA 行政公告：{topic}。"
            "本日資料由本地規則引擎產生。",

            f"GPA 情報分析：{topic}。"
            "建議各部門持續更新工作紀錄。",

            f"GPA 總部通知：{topic}。"
            "請各單位依照輪值制度執行任務。"
        ]

        index = sum(
            ord(char) for char in topic
        ) % len(messages)

        return messages[index]

    # --------------------------------------------------
    # AI 生成
    # --------------------------------------------------

    def generate(
        self,
        topic,
        system_prompt=None,
        max_tokens=800
    ):

        if not self.api_key:

            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": "API Key 未設定"
            }

        if self.remaining_calls() <= 0:

            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": "每日 AI 額度已用完"
            }

        if not self.consume_budget():

            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": "無法取得 AI 額度"
            }

        if system_prompt is None:

            system_prompt = (
                "你是全球警察總局 GPA 的 AI 助理。"
                "使用繁體中文。"
                "所有事件均為虛構娛樂模擬。"
                "不得宣稱虛構事件是真實新聞。"
                "不得要求或輸出任何 Secrets。"
                "不得修改正式 GitHub Actions workflow。"
            )

        payload = {

            "model": self.MODEL,

            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": str(topic)
                }
            ],

            "max_tokens": max_tokens,

            "temperature": 0.85
        }

        request = urllib.request.Request(

            self.API_URL,

            data=json.dumps(
                payload,
                ensure_ascii=False
            ).encode("utf-8"),

            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com",
                "X-Title": "GPA Global Police Authority"
            },

            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=45
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            content = result[
                "choices"
            ][0][
                "message"
            ][
                "content"
            ]

            if not isinstance(content, str):
                raise ValueError("AI 回傳內容格式錯誤")

            if not content.strip():
                raise ValueError("AI 回傳空白內容")

            return {
                "success": True,
                "source": "openrouter",
                "model": self.MODEL,
                "content": content.strip(),
                "remaining": self.remaining_calls()
            }

        except urllib.error.HTTPError as error:

            # 不輸出完整請求標頭或 API Key
            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": f"HTTP {error.code}"
            }

        except urllib.error.URLError:

            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": "網路連線失敗"
            }

        except Exception as error:

            return {
                "success": False,
                "source": "local_fallback",
                "content": self.local_fallback(topic),
                "reason": type(error).__name__
            }

    # --------------------------------------------------
    # 系統狀態
    # --------------------------------------------------

    def status(self):

        self._initialize_budget()

        return {

            "version": self.VERSION,

            "provider": "OpenRouter",

            "model": self.MODEL,

            "daily_limit": self.DAILY_LIMIT,

            "used": self.state.get(
                "ai_calls", 0
            ),

            "remaining": self.remaining_calls(),

            "api_key_configured": bool(
                self.api_key
            ),

            "fallback_enabled": True,

            "automatic_paid_fallback": False,

            "automatic_retry": False
        }
