# GPA — Global Police Authority

GPA 是一個虛構警察局自主模擬專案。公告、人物、部門、事件及報告均為虛構內容，不代表真實執法機關。

## 每日自主運作：45 + 1

- GitHub Actions 每 30 分鐘喚醒一次（每天最多 48 次排程喚醒）。
- 每個喚醒最多執行一個自主活動 AI 請求。
- 每個台灣時間自然日最多 45 次自主活動 AI 請求。
- 每日保留 1 次 AI 請求，用來撰寫當日總結日誌。
- 每日 AI 請求總上限為 46 次；未使用額度不累積。
- 發出請求前先預留額度；請求失敗也計入額度，不自動重試。
- 沒有 API Key 或額度耗盡時，使用本地規則式備援，不呼叫 AI。
- 每日 23:30（Asia/Taipei）後產生 `Sandbox/bot/root/app/GPA/logs/YYYYMMDD.log`。

AI 自主活動會先留下本地事件紀錄，日終日誌根據事件紀錄整理，避免只依賴模型記憶。

## 安裝與設定

1. 在 GitHub Repository → Settings → Secrets and variables → Actions → Secrets，新增 `OPENROUTER_API_KEY`。
2. 預設模型為 `openai/gpt-4o-mini`，可在 `Sandbox/bot/root/app/GPA/config/settings.json` 修改。
3. 啟用 GitHub Actions，並允許 Workflow 寫入 repository contents。
4. 以 `workflow_dispatch` 可手動觸發；手動觸發同樣受每日額度限制。

## 授權範圍

GPA 的固定授權根目錄為：

`Sandbox/bot/root/app/GPA/`

GPA 可以在此目錄內建立、修改、移動及刪除檔案，並由外層 Workflow 將 GPA 目錄內變更提交到 `main`。GPA 程式不會取得 GitHub token，也不會自行執行 Git 指令。

Workflow 只 stage GPA 路徑，並在 commit 前檢查 staged paths。注意：GitHub `contents: write` 權限本身是 repository 範圍，不是原生目錄級權限。若要抵禦 Workflow 被竄改或惡意 Runner 程式，仍需搭配 branch protection / rulesets 及管理員權限控制。

## 安全限制

- 拒絕絕對路徑、`..` 路徑穿越、符號連結逃逸及 GPA 根目錄外寫入。
- 不讀取 Secrets，不讀取 GPA 以外的 repository 檔案。
- 不修改 Workflow、README、Secrets、Repository 權限或 GPA 目錄以外檔案。
- AI 產生的程式碼只會當作文字保存，不會在 Runner 執行。
- AI 輸出必須符合 JSON schema，並經過路徑與內容檢查。
- 每個 Actions 執行序列化，避免兩個 Runner 同時消耗相同額度。

## 主要目錄

```text
.github/workflows/1.yml
README.md
Sandbox/bot/root/app/GPA/
  main.py
  config/
  core/
  data/
  logs/
  activities/
  bulletins/
  departments/
  awards/
  elections/
  generated/
  rankings/
  reports/
  simulations/
  tests/
```

## 本機測試

```bash
python -m pip install -r Sandbox/bot/root/app/GPA/requirements.txt
python -m unittest discover -s Sandbox/bot/root/app/GPA/tests
python Sandbox/bot/root/app/GPA/main.py
```
