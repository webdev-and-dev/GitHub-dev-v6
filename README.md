
# 🌐 GPA Global Police Authority
## 全球警察總局

![GPA](https://img.shields.io/badge/GPA-Global%20Police%20Authority-163A70?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-4.0-blue?style=for-the-badge)
![Language](https://img.shields.io/badge/Language-Traditional%20Chinese-red?style=for-the-badge)
![Automation](https://img.shields.io/badge/Automation-Autonomous-success?style=for-the-badge)

> 全球模擬、國際合作、娛樂活動及高度自動化的虛構警察組織。

---

## 🏛️ 一、總部介紹

GPA（GitHub Global Police Authority）
是建立於 GitHub Repository 的全球虛構警察總局。

本系統以 GitHub 原生功能為主要運作平台。

不需要另外部署網站。

所有事件、警員、國家、城市、部門及排行榜，
均屬娛樂性虛構模擬。

GPA 不代表任何真實政府或執法機關。

---

## 🌍 二、組織架構

### 總部

- 全球警察總長辦公室
- 全球行政總署
- 國際合作局
- 科技警政局
- 情報分析局
- 交通管理局
- 海洋安全局
- 太空警察局
- 教育訓練局
- 後勤支援局
- 文化交流局

### 特別單位

- 全球事件模擬中心
- AI 中央情報中心
- Sandbox 安全實驗室
- 全球警員排行榜中心
- GPA 自動化監督中心

---

## 🧠 三、AI 中央系統

AI 服務供應商：

OpenRouter

模型：

`openrouter/free`

Secret 名稱：

`OPENROUTER_API_KEY`

### 每日 AI 額度

| 項目 | 限制 |
|---|---:|
| 每日最大呼叫次數 | 46 |
| 每次 Actions 喚醒 | 最多 2 次 |
| 自動付費模型切換 | 禁止 |
| 自動重試 | 禁止 |
| API 故障備援 | 本地規則引擎 |

46 次是 GPA 程式設定的每日上限，
不是 OpenRouter 保證提供的免費額度。

實際可用次數仍取決於供應商政策、
免費模型供應情況及帳戶限制。

### AI 工作內容

- 全球公告
- 每日主題
- 部門工作報告
- 全球虛構事件
- 行政報告
- 創意企劃
- 活動設計

---

## 🚔 四、全球模擬系統

### 每日主題

每天從主題資料庫選擇不同主題。

### 全球虛構事件

隨機生成：

- 虛構國際合作活動
- 未來城市建設
- 全球文化交流
- 太空警察任務
- 虛構交通安全演習
- 全球警察運動會

### 部門輪值

每日輪換負責部門。

### 警員排行榜

由本地規則引擎生成虛構積分及排名。

### 創意活動

- 全球警察選舉
- 年度頒獎典禮
- 全球運動會
- 國際交流週
- GPA 紀念日

---

## 🔐 五、安全監督制度

### 檔案限制

| 項目 | 限制 |
|---|---:|
| 單檔最大容量 | 1 GiB |
| 每次新增檔案 | 100 個 |
| 每次新增資料夾 | 100 個 |
| 多層資料夾 | 允許 |

### 路徑安全

- 禁止 `../` 路徑穿越
- 禁止絕對路徑逃逸
- 禁止符號連結逃逸
- 禁止存取 GPA 授權目錄以外的路徑

### Sandbox

以下檔案只能在：

`sandbox/`

建立：

- Python
- YAML
- Shell
- 二進位檔
- 其他可執行實驗檔案

AI 生成的程式碼不得直接在 GitHub Runner 主機執行。

必須使用真正隔離的執行環境。

### 禁止事項

- 讀取或修改 GitHub Secrets
- 修改 Repository 權限
- 修改正式 GitHub Actions workflow
- 自行擴大授權範圍
- 執行未經隔離的 AI 生成程式碼

---

## 📁 六、目錄架構

```text
GitHub-Dev-v6/
│
├── .github/
│   └── workflows/
│       └── gpa-autonomous.yml
│
├── README.md
│
└── Sandbox/
    └── bot/
        └── root/
            └── app/
                └── GPA/
                    │
                    ├── main.py
                    │
                    ├── core/
                    │   ├── ai.py
                    │   ├── tasks.py
                    │   ├── guardrails.py
                    │   └── sandbox.py
                    │
                    ├── config/
                    │   └── settings.json
                    │
                    ├── data/
                    │   ├── state.json
                    │   └── latest_status.json
                    │
                    ├── bulletins/
                    │
                    ├── departments/
                    │
                    ├── reports/
                    │
                    ├── logs/
                    │
                    └── sandbox/
```

---

## ⚙️ 七、自動化運作

GitHub Actions 預計每 30 分鐘喚醒一次。

每日理論排程：

48 次喚醒。

AI 呼叫上限：

46 次。

其餘喚醒可執行本地任務、
安全檢查及系統紀錄。

注意：

GitHub Actions schedule 可能延遲或漏掉，
不能保證精確每 30 分鐘執行。

---

## 🧪 八、Sandbox 實驗室

Sandbox 是 GPA 的程式碼實驗區。

允許建立：

- Python 檔案
- YAML 檔案
- 二進位檔
- 多層資料夾
- 實驗程式及測試資料

預計採用容器隔離：

- 禁止網路
- 不提供 Secrets
- 不掛載 Repository 其他路徑
- 限制記憶體及 CPU
- 限制執行時間
- 禁止 privileged 模式

Sandbox 執行器必須經過實際測試，
未完成隔離前不得執行不可信程式碼。

---

## 💬 九、GitHub 原生互動

GPA 可以逐步使用：

- Issues：虛構案件與任務
- Discussions：全球警察論壇
- Projects：部門工作管理
- Wiki：組織百科
- Releases：版本及活動紀錄
- Actions：自動化排程
- Labels：部門及案件分類
- Milestones：年度活動
- Templates：公告與報告模板

不需要部署外部網站。

---

## 📊 十、系統版本

| 版本 | 說明 |
|---|---|
| GPA v1 | 初始構想 |
| GPA v2 | 全球組織架構 |
| GPA v3 | AI 自動化規劃 |
| GPA v4 | Guardrails、安全與任務中心整合 |

---

## 🏅 十一、總部宣言

GPA 的任務：

1. 建立全球虛構警察組織。
2. 推動跨部門合作。
3. 創造有趣的全球模擬活動。
4. 維持安全且受控的 AI 自動化。
5. 讓 GitHub 成為 GPA 的全球總部。

**GLOBAL POLICE AUTHORITY**

**全球警察總局，正式運作準備中。**

🌐 🚔 🏛️
