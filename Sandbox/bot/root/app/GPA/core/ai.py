
# -*- coding: utf-8 -*-

"""
GPA AI Core
OpenRouter AI 大腦
"""

import json
import os
import urllib.request
import urllib.error


class AIClient:

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        api_key,
        model,
        state,
        save_callback,
        budget_checker,
        consume_callback
    ):
        self.api_key = api_key
        self.model = model or "openrouter/free"
        self.state = state
        self.save_callback = save_callback
        self.budget_checker = budget_checker
        self.consume_callback = consume_callback

        self.enabled = bool(api_key)

    # --------------------------------------------------------
    # 狀態
    # --------------------------------------------------------

    def available(self):
        return (
            self.enabled
            and self.budget_checker(self.state)
        )

    # --------------------------------------------------------
    # 呼叫 OpenRouter
    # --------------------------------------------------------

    def generate(
        self,
        system_prompt,
        user_prompt,
        max_tokens=500
    ):

        if not self.api_key:
            return self.fallback(
                "未設定 OpenRouter API Key"
            )

        if not self.budget_checker(self.state):
            return self.fallback(
                "今日 AI 額度已達上限"
            )

        if not self.consume_callback(self.state):
            return self.fallback(
                "無法取得 AI 呼叫額度"
            )

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            "max_tokens": min(
                max(int(max_tokens), 1),
                800
            ),
            "temperature": 0.7
        }

        request = urllib.request.Request(
            self.API_URL,
            data=json.dumps(payload).encode("utf-8"),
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
                timeout=25
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            content = (
                result.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )

            if not isinstance(content, str) or not content.strip():
                return self.fallback(
                    "AI 回傳內容為空"
                )

            return content.strip()

        except urllib.error.HTTPError as error:

            # 不輸出 HTTP request headers，避免洩漏 API Key
            return self.fallback(
                f"OpenRouter HTTP 錯誤：{error.code}"
            )

        except urllib.error.URLError:

            return self.fallback(
                "OpenRouter 網路連線失敗"
            )

        except (TimeoutError, OSError):

            return self.fallback(
                "OpenRouter 連線逾時或網路錯誤"
            )

        except (json.JSONDecodeError, KeyError, IndexError, TypeError):

            return self.fallback(
                "OpenRouter 回應格式錯誤"
            )

    # --------------------------------------------------------
    # 本地備援
    # --------------------------------------------------------

    def fallback(self, reason):

        return (
            "【GPA 本地智慧備援】\n"
            f"原因：{reason}\n"
            "目前使用本地規則式系統繼續工作。\n"
            "GPA 全球警察總局仍正常運作。"
        )
