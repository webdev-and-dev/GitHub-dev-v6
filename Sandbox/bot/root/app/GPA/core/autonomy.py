import json
from datetime import datetime
from zoneinfo import ZoneInfo
from .fallback import fallback_activity
from .guardrails import validate_operation
TAIPEI = ZoneInfo("Asia/Taipei")
class Autonomy:
    def __init__(self, ai, storage, logger):
        self.ai = ai
        self.storage = storage
        self.logger = logger
    def _prompt(self, idea):
        return (
            "替虛構 GPA 警察局規劃一個有趣、無害的自主活動。"
            f"靈感：{idea}\n"
            '只回傳 JSON：{"summary":"繁體中文摘要","operations":[...]}。'
            "operations 最多 10 個。action 只能是 create/update/move/delete/mkdir。"
            "path 是相對於 GPA 根目錄的路徑；move 需要 destination；create/update 需要 content。"
            "只能操作一般文字檔與資料夾。不得觸碰安全設定、secrets、workflow 或根目錄外路徑。"
            "程式碼只能作為文字保存，絕對不可執行。不要產生真實個資。"
        )
    def run(self):
        idea = fallback_activity()
        raw = self.ai.generate(self._prompt(idea))
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("AI response must be an object")
        summary = str(data.get("summary", idea))[:500]
        operations = data.get("operations", [])
        if not isinstance(operations, list) or len(operations) > 10:
            raise ValueError("Invalid operations list")
        applied = []
        for item in operations:
            op = validate_operation(item)
            action = op["action"]
            path = op["path"]
            if action == "mkdir":
                self.storage.mkdir(path)
            elif action == "create":
                self.storage.write_text(
                    path, op["content"], overwrite=False
                )
            elif action == "update":
                self.storage.write_text(
                    path, op["content"], overwrite=True
                )
            elif action == "move":
                self.storage.move(path, op["destination"])
            elif action == "delete":
                self.storage.delete(path)
            applied.append(f"{action}: {path}")
        self._append_event(
            f"AI 自主活動：{summary}；檔案操作：{applied}"
        )
        return {
            "kind": "ai",
            "summary": summary,
            "operations": applied
        }
    def fallback(self, reason):
        idea = fallback_activity()
        day = datetime.now(TAIPEI).strftime("%Y%m%d")
        rel = f"activities/{day}_local_activity.md"
        old = self.storage.read_text(rel, "") or ""
        content = (
            old
            + f"- {idea}（備援原因：{reason[:160]}）\n"
        )
        if old:
            self.storage.write_text(
                rel, content, overwrite=True
            )
        else:
            self.storage.write_text(
                rel,
                f"# {day} 本地自主活動\n\n{content}"
            )
        self._append_event(
            f"本地備援活動：{idea}；原因：{reason[:160]}"
        )
        return {
            "kind": "fallback",
            "summary": idea
        }
    def _append_event(self, event):
        day = datetime.now(TAIPEI).strftime("%Y%m%d")
        rel = f"data/events/{day}.jsonl"
        self.storage.mkdir("data/events")
        old = self.storage.read_text(rel, "") or ""
        row = json.dumps(
            {
                "at": datetime.now(TAIPEI).isoformat(),
                "event": event
            },
            ensure_ascii=False
        )
        self.storage.write_text(
            rel,
            old + row + "\n",
            overwrite=True
        )
