
# 🚔 GPA 全球警察總局
### GitHub Global Police Authority

> 全球模擬、娛樂運作、自主管理、智慧行政。

歡迎來到 GPA 全球警察總局！

本專案以 GitHub 原生功能建立一套虛構的全球警察行政與模擬系統。

不需要部署網站，不需要額外伺服器，主要使用 GitHub Actions、Issues、Discussions、Projects、Wiki 與 Repository 檔案運作。

---

## 🌍 一、總局基本資料

| 項目 | 設定 |
|---|---|
| 機關名稱 | 全球警察總局 |
| 英文名稱 | Global Police Authority |
| 縮寫 | GPA |
| 系統性質 | 虛構娛樂及行政模擬 |
| 主要語言 | 繁體中文 |
| 運作平台 | GitHub |
| 自動化引擎 | GitHub Actions |
| AI 服務 | OpenRouter |
| AI 路由 | openrouter/free |
| 時區 | Asia/Taipei |
| 每日 AI 呼叫上限 | 46 次 |
| 網站部署 | 不需要 |

## 🏛️ 二、組織架構

GPA 預設包含以下虛構部門：

1. 全球警察總署
2. 國際刑事模擬局
3. 全球情報分析局
4. 數位科技局
5. AI 智慧行政局
6. 公共關係局
7. 警員人事局
8. 財務管理局
9. 全球活動局
10. 系統安全監督局

所有部門均屬虛構娛樂用途，不代表任何真實政府或執法機關。

## 🤖 三、自主運作

GPA 使用 GitHub Actions 定期啟動。

每次啟動可以執行：

- 全球模擬新聞
- 虛構案件生成
- 部門工作報告
- 警員排行榜
- 每日行政公告
- 系統健康檢查
- 全球警察活動
- 虛構選舉與頒獎典禮
- 隨機娛樂任務
- AI 行政助理工作

## 🧠 四、AI 系統

AI 服務使用 OpenRouter。

環境變數：

`OPENROUTER_API_KEY`

請在 GitHub Repository Settings → Secrets and variables → Actions → Secrets 新增此 Secret。

不得將 API Key 寫入原始碼、設定檔或日誌。

預設模型路由：

`openrouter/free`

AI 使用規則：

- 每個台灣日期最多 46 次 API 呼叫。
- 不允許自動付費。
- API 失敗時改用本地規則式任務。
- 不得以多個 API Key 規避供應商限制。
- 不得執行 AI 生成的 Shell 或 Python 程式碼。

## 🛡️ 五、安全政策

GPA 必須遵守以下限制：

1. 僅在授權目錄內建立或修改檔案。
2. 不修改 `.github/workflows/`。
3. 不修改 Repository Secrets。
4. 不修改 Repository 權限。
5. 不讀取或輸出 API Key。
6. 不執行 AI 生成的程式碼。
7. 不進行真實世界的執法行動。
8. 不將虛構案件描述為真實案件。
9. 不允許任務無限制產生檔案。
10. 不得超過每日 AI 呼叫上限。

## 📁 六、資料夾結構

```text
.github/
└── workflows/
    └── gpa-autonomous.yml

README.md

Sandbox/
└── bot/
    └── root/
        └── app/
            └── GPA/
                ├── main.py
                ├── core/
                │   ├── ai.py
                │   ├── guardrails.py
                │   └── tasks.py
                ├── config/
                │   └── settings.json
                ├── data/
                │   └── state.json
                ├── bulletins/
                ├── departments/
                ├── reports/
                └── logs/
```

## 📊 七、每日運作規則

- 使用台灣時間計算每日額度。
- 每日 AI API 呼叫上限為 46 次。
- 額度不足時自動切換本地模式。
- 每日產生工作紀錄。
- 系統錯誤必須留下紀錄。
- 不得因工作流程重複啟動而無限制消耗額度。

## 🎖️ 八、娛樂活動

GPA 可以自行舉辦：

- 全球警察運動會
- 年度最佳警員選舉
- 全球部門績效競賽
- 虛構城市治安模擬
- 全球警察總長選舉
- 年度行政頒獎典禮
- GPA 特別紀念日
- 隨機全球事件

## 🏁 九、專案目標

建立一個不依賴網站、不需要額外伺服器，以 GitHub 原生功能為核心的全球警察模擬總局。

**GPA：全球模擬，全天運作。**

---

© 2027 GPA Global Police Authority  
This is a fictional entertainment and simulation project.
