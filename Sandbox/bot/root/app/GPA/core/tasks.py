
# -*- coding: utf-8 -*-

"""
GPA Task Engine v4
全球警察總局任務調度中心

功能：
- 每日不同主題
- 全球虛構事件
- 部門輪值
- 警員排行榜
- AI 公告及報告
- 本地規則式備援
- 每日最多 46 次 AI 呼叫
- 所有輸出經過 Guardrails

注意：
所有事件、警員及排行榜均為虛構娛樂資料。
"""

import json
import random

from datetime import datetime
from zoneinfo import ZoneInfo


class TaskEngine:

    VERSION = "4.0"

    TIMEZONE = ZoneInfo("Asia/Taipei")

    DAILY_AI_ALLOCATION = {
        "daily_theme": 1,
        "global_bulletins": 6,
        "department_reports": 10,
        "fictional_events": 10,
        "officer_rankings": 5,
        "administrative_reports": 10,
        "creative_tasks": 4
    }

    THEMES = [
        "全球和平與城市合作",
        "智慧警政與未來科技",
        "國際文化交流",
        "太空警察特別任務",
        "全球交通安全",
        "海洋保育行動",
        "虛構城市建設",
        "世界警察運動會",
        "警察總局年度慶典",
        "全球友誼與團隊合作",
        "AI 治安模擬實驗",
        "國際救援合作",
        "未來城市巡邏",
        "全球警察教育週",
        "虛構國際博覽會",
        "世界和平紀念日"
    ]

    DEPARTMENTS = [
        "全球行政總署",
        "國際合作局",
        "科技警政局",
        "交通管理局",
        "海洋安全局",
        "太空警察局",
        "情報分析局",
        "文化交流局",
        "教育訓練局",
        "後勤支援局"
    ]

    CITIES = [
        "台北",
        "東京",
        "首爾",
        "新加坡",
        "倫敦",
        "巴黎",
        "紐約",
        "雪梨",
        "杜拜",
        "赫爾辛基",
        "虛構星際城市 Nova-7",
        "虛構海底城市 Aqua-9"
    ]

    OFFICERS = [
        "GPA-001 總部指揮官",
        "GPA-002 星際巡邏員",
        "GPA-003 國際合作警員",
        "GPA-004 科技分析警員",
        "GPA-005 海洋安全警員",
        "GPA-006 交通管理警員",
        "GPA-007 行政服務警員",
        "GPA-008 救援支援警員",
        "GPA-009 文化交流警員",
        "GPA-010 新進見習警員"
    ]

    EVENT_TYPES = [
        "跨城市友誼交流",
        "虛構交通安全演習",
        "全球環境保護活動",
        "星際城市合作任務",
        "國際救援模擬",
        "警察運動會",
        "智慧城市測試",
        "全球文化節",
        "虛構海洋巡護任務",
        "科技創新展覽"
    ]

    def __init__(self, ai, guardrails, base_dir, state):

        self.ai = ai
        self.guardrails = guardrails
        self.base_dir = base_dir
        self.state = state

        self.run_results = []

    # --------------------------------------------------
    # 日期
    # --------------------------------------------------

    def today(self):

        return datetime.now(
            self.TIMEZONE
        ).date().isoformat()

    # --------------------------------------------------
    # 取得今日主題
    # --------------------------------------------------

    def get_daily_theme(self):

        today = self.today()

        if self.state.get("daily_theme_date") == today:

            return self.state.get(
                "daily_theme",
                self.THEMES[0]
            )

        previous = self.state.get(
            "daily_theme"
        )

        choices = [
            theme
            for theme in self.THEMES
            if theme != previous
        ]

        theme = random.choice(choices)

        self.state["daily_theme_date"] = today
        self.state["daily_theme"] = theme

        return theme

    # --------------------------------------------------
    # 安全輸出
    # --------------------------------------------------

    def save_output(self, relative_path, content):

        if not isinstance(content, str):
            content = json.dumps(
                content,
                ensure_ascii=False,
                indent=2
            )

        self.guardrails.write_text(
            relative_path,
            content
        )

    # --------------------------------------------------
    # AI 生成或本地備援
    # --------------------------------------------------

    def generate(self, topic, prompt):

        result = self.ai.generate(
            topic=topic,
            system_prompt=prompt
        )

        content = result.get("content", "")

        if not isinstance(content, str):
            content = str(content)

        return {
            "content": content,
            "source": result.get(
                "source",
                "local_fallback"
            ),
            "success": result.get(
                "success",
                False
            )
        }

    # --------------------------------------------------
    # 全球公告
    # --------------------------------------------------

    def create_bulletin(self, theme, index):

        topic = (
            f"GPA 全球公告 #{index + 1}；"
            f"今日主題：{theme}"
        )

        result = self.generate(
            topic,
            (
                "你是 GPA 全球警察總局公告部。"
                "使用繁體中文。"
                "撰寫有趣、正式、豐富的虛構公告。"
                "明確標記為虛構模擬。"
                "不得假裝代表真實政府機關。"
            )
        )

        filename = (
            f"bulletins/{self.today()}_"
            f"bulletin_{index + 1}.md"
        )

        self.save_output(
            filename,
            "# GPA 全球公告\n\n"
            f"日期：{self.today()}\n\n"
            f"主題：{theme}\n\n"
            f"來源：{result['source']}\n\n"
            f"{result['content']}\n"
        )

        return result

    # --------------------------------------------------
    # 部門輪值
    # --------------------------------------------------

    def department_duty(self):

        today = self.today()

        day_number = datetime.now(
            self.TIMEZONE
        ).timetuple().tm_yday

        department = self.DEPARTMENTS[
            day_number % len(self.DEPARTMENTS)
        ]

        return {
            "date": today,
            "department": department,
            "duty": [
                "檢查部門工作紀錄",
                "更新部門行政報告",
                "參與全球模擬任務",
                "整理本日工作成果"
            ]
        }

    def create_department_report(self, index):

        duty = self.department_duty()

        topic = (
            f"{duty['department']} "
            f"第 {index + 1} 號輪值報告"
        )

        result = self.generate(
            topic,
            (
                "你是 GPA 部門行政主管。"
                "使用繁體中文撰寫部門輪值報告。"
                "包含工作成果、待辦事項、"
                "部門合作及明日計畫。"
                "全部內容均為虛構模擬。"
            )
        )

        filename = (
            f"departments/{self.today()}_"
            f"department_{index + 1}.md"
        )

        self.save_output(
            filename,
            "# GPA 部門輪值報告\n\n"
            f"日期：{self.today()}\n\n"
            f"輪值部門：{duty['department']}\n\n"
            f"{result['content']}\n"
        )

        return result

    # --------------------------------------------------
    # 全球虛構事件
    # --------------------------------------------------

    def create_global_event(self, index):

        city = random.choice(self.CITIES)

        event_type = random.choice(
            self.EVENT_TYPES
        )

        topic = (
            f"{city}：{event_type}"
        )

        result = self.generate(
            topic,
            (
                "你是 GPA 全球模擬事件中心。"
                "創作一則有趣的虛構國際事件。"
                "包含事件背景、參與部門、"
                "模擬進度及結果。"
                "不得描述成真實發生的事件。"
                "不得提供真實犯罪操作教學。"
            )
        )

        filename = (
            f"reports/{self.today()}_"
            f"global_event_{index + 1}.md"
        )

        self.save_output(
            filename,
            "# GPA 全球虛構事件\n\n"
            f"日期：{self.today()}\n\n"
            f"地點：{city}\n\n"
            f"事件：{event_type}\n\n"
            f"{result['content']}\n"
        )

        return result

    # --------------------------------------------------
    # 警員排行榜
    # --------------------------------------------------

    def create_officer_ranking(self):

        ranking = []

        for officer in self.OFFICERS:

            ranking.append({
                "officer": officer,
                "points": random.randint(50, 1000)
            })

        ranking.sort(
            key=lambda item: item["points"],
            reverse=True
        )

        for index, officer in enumerate(
            ranking,
            start=1
        ):

            officer["rank"] = index

        output = [
            "# GPA 全球警員排行榜",
            "",
            f"日期：{self.today()}",
            "",
            "> 本排行榜為虛構娛樂模擬資料。",
            ""
        ]

        for officer in ranking:

            output.append(
                f"{officer['rank']}. "
                f"{officer['officer']} "
                f"⭐ {officer['points']} 分"
            )

        self.save_output(
            f"reports/{self.today()}_ranking.md",
            "\n".join(output)
        )

        return ranking

    # --------------------------------------------------
    # 行政報告
    # --------------------------------------------------

    def create_administrative_report(self, index):

        topic = (
            f"GPA 全球行政報告 "
            f"第 {index + 1} 號"
        )

        result = self.generate(
            topic,
            (
                "你是 GPA 全球行政總署。"
                "使用繁體中文撰寫行政報告。"
                "包含系統運作、部門合作、"
                "模擬活動與改善建議。"
                "所有資料均屬虛構模擬。"
            )
        )

        filename = (
            f"reports/{self.today()}_"
            f"administrative_{index + 1}.md"
        )

        self.save_output(
            filename,
            "# GPA 行政報告\n\n"
            f"日期：{self.today()}\n\n"
            f"{result['content']}\n"
        )

        return result

    # --------------------------------------------------
    # 創意任務
    # --------------------------------------------------

    def create_creative_task(self, index):

        ideas = [
            "舉辦全球警察運動會",
            "建立虛構星際警察分部",
            "舉辦全球警員頒獎典禮",
            "設計 GPA 年度紀念活動",
            "建立未來城市模擬計畫",
            "舉辦國際文化交流週"
        ]

        topic = random.choice(ideas)

        result = self.generate(
            topic,
            (
                "你是 GPA 創意企劃部。"
                "設計有趣的全球警察總局活動。"
                "使用繁體中文。"
                "內容必須是虛構娛樂企劃。"
            )
        )

        filename = (
            f"reports/{self.today()}_"
            f"creative_{index + 1}.md"
        )

        self.save_output(
            filename,
            "# GPA 創意任務\n\n"
            f"日期：{self.today()}\n\n"
            f"企劃：{topic}\n\n"
            f"{result['content']}\n"
        )

        return result

    # --------------------------------------------------
    # 執行單一任務
    # --------------------------------------------------

    def execute_task(self, task_name, index=0):

        theme = self.get_daily_theme()

        if task_name == "daily_theme":

            result = self.generate(
                f"GPA 今日主題：{theme}",
                "為 GPA 撰寫今日主題介紹，使用繁體中文。"
            )

            self.save_output(
                f"bulletins/{self.today()}_theme.md",
                "# GPA 每日主題\n\n"
                f"{theme}\n\n"
                f"{result['content']}\n"
            )

            return result

        if task_name == "global_bulletins":
            return self.create_bulletin(
                theme,
                index
            )

        if task_name == "department_reports":
            return self.create_department_report(
                index
            )

        if task_name == "fictional_events":
            return self.create_global_event(
                index
            )

        if task_name == "officer_rankings":
            return {
                "success": True,
                "source": "local_rules",
                "content": self.create_officer_ranking()
            }

        if task_name == "administrative_reports":
            return self.create_administrative_report(
                index
            )

        if task_name == "creative_tasks":
            return self.create_creative_task(
                index
            )

        raise ValueError(
            f"未知任務：{task_name}"
        )

    # --------------------------------------------------
    # 執行本次排程
    # --------------------------------------------------

    def run_scheduled_tasks(self, max_ai_calls=2):

        """
        每次 workflow wakeup 最多處理 max_ai_calls 個
        AI 任務，避免每 30 分鐘大量生成文件。

        每日配額是上限分配，不是保證消耗。
        """

        theme = self.get_daily_theme()

        results = []

        remaining = self.ai.remaining_calls()

        available = min(
            max(0, int(max_ai_calls)),
            remaining
        )

        # 以每日已使用額度決定目前任務位置
        used = int(
            self.ai.state.get("ai_calls", 0)
        )

        schedule = []

        for task_name, count in self.DAILY_AI_ALLOCATION.items():

            for index in range(count):

                if task_name == "officer_rankings":
                    continue

                schedule.append(
                    (task_name, index)
                )

        # 使用額度位置作為輪值游標
        cursor = int(
            self.state.get(
                "task_cursor",
                0
            )
        )

        # 跳過已經處理過的排程位置
        selected = schedule[
            cursor:cursor + available
        ]

        for task_name, index in selected:

            try:

                result = self.execute_task(
                    task_name,
                    index
                )

                results.append({
                    "task": task_name,
                    "success": result.get(
                        "success",
                        False
                    ),
                    "source": result.get(
                        "source",
                        "local_rules"
                    )
                })

            except Exception as error:

                results.append({
                    "task": task_name,
                    "success": False,
                    "source": "error",
                    "reason": type(error).__name__
                })

        self.state["task_cursor"] = (
            cursor + len(selected)
        )

        # 排行榜屬於本地規則任務
        if not self.state.get(
            "ranking_generated_date"
        ) == self.today():

            try:

                self.create_officer_ranking()

                self.state[
                    "ranking_generated_date"
                ] = self.today()

            except Exception as error:

                results.append({
                    "task": "officer_rankings",
                    "success": False,
                    "reason": type(error).__name__
                })

        return {

            "version": self.VERSION,

            "date": self.today(),

            "theme": theme,

            "ai_remaining": self.ai.remaining_calls(),

            "scheduled_tasks": len(selected),

            "results": results
        }
