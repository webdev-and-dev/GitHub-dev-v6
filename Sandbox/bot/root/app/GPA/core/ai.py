import os
import requests

class AIClient:
    def __init__(self, model="openai/gpt-4o-mini", timeout=35):
        self.model = model
        self.timeout = timeout
        self.api_key = os.getenv("OPENROUTER_API_KEY", "")

    def available(self):
        return bool(self.api_key)

    def generate(self, prompt, max_tokens=1600):
        if not self.available():
            raise RuntimeError("OPENROUTER_API_KEY is not configured")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/"
            },
            json={
                "model": self.model,
                "messages": [
                    {"role":"system","content":
                     "You are the creative engine of a fictional police department simulator. "
                     "All events are fictional and harmless. Return only valid JSON when JSON is requested. "
                     "Never request secrets, external paths, or execution of code."},
                    {"role":"user","content":prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.95
            },
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
