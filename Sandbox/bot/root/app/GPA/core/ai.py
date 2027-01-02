import os
import requests
class AIClient:
    """OpenRouter AI client for the fictional GPA simulator."""
    API_URL = "https://openrouter.ai/api/v1/chat/completions"
    def __init__(self, model="openai/gpt-4o-mini", timeout=35):
        self.model = (
            os.getenv("OPENROUTER_MODEL", "").strip()
            or model
        )
        self.timeout = max(5, int(timeout))
        self.api_key = os.getenv(
            "OPENROUTER_API_KEY", ""
        ).strip()
        self.session = requests.Session()
    def available(self):
        return bool(self.api_key)
    def generate(self, prompt, max_tokens=1600):
        if not self.available():
            raise RuntimeError(
                "OpenRouter API key is not configured"
            )
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string")
        max_tokens = int(max_tokens)
        if max_tokens < 1:
            raise ValueError("max_tokens must be greater than zero")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/webdev-and-dev/GitHub-Dev-v6",
            "X-Title": "GPA Autonomous Police Department",
        }
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "你是 GPA 虛構全球警察局模擬器的 AI 核心。"
                        "所有人物、事件、機構及行動均屬虛構模擬。"
                        "不得宣稱虛構事件是真實新聞。"
                        "不得要求、輸出或保存任何 API 金鑰、"
                        "密碼、Token 或其他機密資料。"
                        "不得要求存取授權工作區以外的檔案。"
                        "不得要求執行外部程式或任意系統指令。"
                        "當使用者要求 JSON 時，只回傳有效 JSON。"
                        "使用繁體中文回答。"
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "max_tokens": max_tokens,
            "temperature": 0.95,
        }
        try:
            response = self.session.post(
                self.API_URL,
                headers=headers,
                json=payload,
                timeout=self.timeout,
            )
        except requests.Timeout as exc:
            raise RuntimeError(
                "OpenRouter request timed out"
            ) from exc
        except requests.RequestException as exc:
            raise RuntimeError(
                "OpenRouter network request failed"
            ) from exc
        if response.status_code >= 400:
            raise RuntimeError(
                "OpenRouter returned HTTP "
                f"{response.status_code}"
            )
        try:
            data = response.json()
        except ValueError as exc:
            raise RuntimeError(
                "OpenRouter returned invalid JSON"
            ) from exc
        if not isinstance(data, dict):
            raise RuntimeError(
                "OpenRouter response has an invalid structure"
            )
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise RuntimeError(
                "OpenRouter response contains no choices"
            )
        message = choices[0].get("message", {})
        if not isinstance(message, dict):
            raise RuntimeError(
                "OpenRouter response message is invalid"
            )
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError(
                "OpenRouter returned empty AI content"
            )
        return content.strip()
