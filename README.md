# 🎓 StudyMate v1.0 — GPT 智慧學習代理系統

Streamlit 網頁專題：作業管理、期限優先順序、自動讀書規劃、可選 GPT 回應、ICS 匯出與五分鐘成果報告。

## ✅ 已實作
- 繁體中文介面與 Dashboard
- 新增、修改、刪除、完成作業
- 截止日排序、學習時段生成、避免同一計畫中時間重疊
- 偏好設定及操作紀錄（限目前工作階段）
- **人工確認後才能下載** ICS 行事曆檔；不會直接寫入 Google Calendar
- 免費 Demo（規則式）及有 API Key 才能啟用的 GPT 模式
- 網站內建五分鐘成果報告
- unittest 核心測試

## ⚠️ 尚未實作
- Moodle 登入與真實作業同步
- Google Calendar OAuth、即時空閒查詢與直接新增事件
- 長期背景提醒、多人帳號登入、雲端持久化資料

**重要：這是公開展示用 MVP，不要輸入真實敏感資料。** 每個瀏覽器工作階段的資料以 Streamlit Session State 儲存，重新開啟或重啟可能消失。

## 💻 Windows 本地執行
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --timeout 300 --retries 10
.\.venv\Scripts\python.exe -m streamlit run app.py
```
瀏覽 http://localhost:8501

## 🧪 測試
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## 🌐 Streamlit Community Cloud 公開 HTTPS 部署
1. 將所有檔案上傳至 GitHub `B11356010/StudyMate` 的 `main` 分支。
2. 前往 https://share.streamlit.io/ 登入 GitHub，點選 **Create app** / **Deploy**。
3. Repository 選 `B11356010/StudyMate`，Branch 選 `main`，Main file path 選 `app.py`。
4. Deploy 完成後平台產生實際的 `https://...streamlit.app` 網址；請勿把推測網址視為已上線。
5. 若要啟用 GPT，於雲端 App settings → Secrets 輸入 `OPENAI_API_KEY="..."` 與 `OPENAI_MODEL="gpt-5-mini"`（模型可依帳號權限調整）。**絕對不要提交真正 secrets.toml 或 API Key 到 GitHub。**
6. 公開 App 的 API 請求可能產生費用，建議只在私下測試時開啟金鑰，公開展示保留 Demo 模式。

## 架構
`app.py` (Streamlit) → `study_core.py` (deterministic planner) → `agent.py` (Demo or GPT) → `SKILL.md` (規則)。

## Demo 步驟（5 分鐘）
1. 首頁：看三筆模擬作業與優先順序。
2. 作業管理：新增或完成一個作業。
3. 智慧學習規劃：按「產生計畫」，查看拆分時段。
4. 使用者確認後才下載 ICS；告知未實際同步 Google Calendar。
5. AI 助理：詢問「先做哪項作業？」。
6. 切換成果報告頁，說明架構、效益與限制。

## 下一階段
導入 OAuth、Moodle 官方可用 API 或授權自動化、背景工作排程，及具備身分驗證與獨立資料儲存的正式服務。
