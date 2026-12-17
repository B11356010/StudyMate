# StudyMate v1.0
ChatGPT 指令式 Agent 原型，非獨立 Python 應用程式。
## 使用方式
解壓縮後將 SKILL.md、preferences.json、assignments.json、progress.json 上傳至同一個 ChatGPT 對話，要求依 Skill 執行。若使用環境支援安裝 Skill，也可依該環境規則安裝；上傳檔案本身不會增加工具權限。
依 DEMO.md 操作。Google Calendar 需要連接及授權，排程需另行建立。JSON 為模擬資料，偏好為可修改的示範預設值。相對截止日以示範當天為基準，截止時間由 Demo 明確指定。
## 驗收
- 正確區分未完成及已繳交；缺少期限時詢問。
- 急迫作業優先且行程不重疊。
- 行事曆新增須經確認，並有工具成功回傳。
- 臨時事件後能提出合理的新計畫。
- 無權限或工具失敗時誠實回報。
## 限制
尚未實作 Moodle 登入、Playwright、SQLite 持久化或獨立網頁；未執行端到端測試。排程不會因 Skill 自動啟動。
