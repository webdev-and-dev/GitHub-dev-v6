# GPA v4

授權根目錄：`Sandbox/bot/root/app/GPA/`

- 每日 45 次自主活動 AI 呼叫。
- 每日保留 1 次日終 AI 日誌呼叫。
- 每日總上限 46 次，依 `Asia/Taipei` 自然日重置。
- 發出 API 請求前預留額度；失敗也計入，不重試。
- 23:30 後產生 `logs/YYYYMMDD.log`。
- 無 API Key 或額度耗盡時使用本地備援。
- AI 生成程式碼只保存為文字，不執行。
- 檔案操作只能在 GPA 授權根目錄內進行。
