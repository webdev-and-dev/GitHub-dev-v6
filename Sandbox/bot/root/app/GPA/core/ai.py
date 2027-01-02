from __future__ import annotations
import os
import requests

class AIClient:
    def __init__(self, state, model="openai/gpt-4o-mini", timeout=45):
        self.state, self.model, self.timeout = state, model, timeout
        self.api_key = os.getenv("OPENROUTER_API_KEY", "")

    def available(self):
        return bool(self.api_key)

    def generate(self, prompt: str, max_tokens=1200) -> str:
        if not self.available():
            raise RuntimeError("OPENROUTER_API_KEY is not configured")
        if not self.state.record_ai_call(46):
            raise RuntimeError("Daily AI request limit (46) reached")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}",
                     "Content-Type": "application/json",
                     "HTTP-Referer": "https://github.com/"},
            json={"model": self.model,
                  "messages":[{"role":"system","content":
                    "You write clearly labeled fictional police-department content. "
                    "Never claim fictional events are real. Do not provide operational "
                    "instructions for violence, evasion, weapons, or wrongdoing."},
                    {"role":"user","content":prompt}],
                  "max_tokens": max_tokens, "temperature": 0.85},
            timeout=self.timeout
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
