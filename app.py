"""StudyMate student AI Agent demo; Streamlit Community Cloud entrypoint."""
from __future__ import annotations
import os
import uuid
from datetime import date, datetime
import streamlit as st
from study_core import TZ, sample_tasks, priorities, make_plan, export_ics
from agent import demo_reply, gpt_reply

st.set_page_config(page_title='StudyMate｜AI 智慧學習助理',page_icon='🎓',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>.block-container{padding-top:1.5rem;max-width:1200px;}div[data-testid="stMetric"]{background:#eef2ff;border-radius:12px;padding:16px;}h1,h2,h3{letter-spacing:-.02em}</style>''',unsafe_allow_html=True)

@st.cache_data
def default_preferences():
    return {'start_hour':19,'end_hour':22,'study_minutes':50,'break_minutes':10}

if 'tasks' not in st.session_state:st.session_state.tasks=sample_tasks()
if 'preferences' not in st.session_state:st.session_state.preferences=default_preferences()
if 'plan' not in st.session_state:st.session_state.plan=[]
if 'warnings' not in st.session_state:st.session_state.warnings=[]
if 'logs' not in st.session_state:st.session_state.logs=[]
if 'messages' not in st.session_state:st.session_state.messages=[]
if 'plan_confirmed' not in st.session_state:st.session_state.plan_confirmed=False

def log(action,details):st.session_state.logs.insert(0,{'time':datetime.now(TZ).strftime('%m/%d %H:%M'),'action':action,'details':details})
def clear_plan():
    st.session_state.plan=[]
    st.session_state.warnings=[]
    st.session_state.plan_confirmed=False

def setting(name,default=''):
    try:return st.secrets.get(name,os.getenv(name,default))
    except Exception:return os.getenv(name,default)

st.sidebar.title('🎓 StudyMate')
st.sidebar.caption('GPT 智慧學習代理系統')
page=st.sidebar.radio('功能選單',['🏠 學習總覽','📚 作業管理','📅 智慧學習規劃','🤖 AI Agent 助理','⚙️ 學習偏好','📊 Agent 執行紀錄','🎤 成果報告'],label_visibility='collapsed')
st.sidebar.divider()
st.sidebar.info('🧪 Demo 模式：模擬作業資料，並非 Moodle 即時資料。')
if st.sidebar.button('🔄 重設示範資料',use_container_width=True):
    st.session_state.tasks=sample_tasks();clear_plan();st.session_state.logs=[];st.session_state.messages=[];st.rerun()
st.sidebar.caption('🔒 每個瀏覽器工作階段獨立保存；重新整理或平台重啟可能遺失。')

st.title('StudyMate · AI 智慧學習助理')
st.caption('依截止日排序 · 自動拆解學習任務 · GPT 可選用 · 外部寫入需人工確認')
current=datetime.now(TZ)
tasks=st.session_state.tasks
pending=priorities(tasks,current.date())

if page=='🏠 學習總覽':
    st.subheader('今日學習儀表板')
    a,b,c,d=st.columns(4)
    a.metric('待完成作業',len(pending));b.metric('明日內到期',sum(t['days_left']<=1 for t in pending));c.metric('完成率',f"{round(sum(t['done'] for t in tasks)/len(tasks)*100) if tasks else 100}%");d.metric('已安排區塊',len(st.session_state.plan))
    st.subheader('作業優先順序')
    if pending:
        st.dataframe([{'作業':t['title'],'截止日期':t['due'],'剩餘天數':t['days_left'],'優先級':t['priority'],'預估分鐘':t['minutes'],'來源':t.get('source','手動新增')} for t in pending],use_container_width=True,hide_index=True)
        st.info(f"💡 自主決策：優先處理「{pending[0]['title']}」，因為它的截止日期最近（{pending[0]['due']}）。")
    else:st.success('目前沒有未完成作業。')
    st.write('**資料說明：** 初次提供三項虛構範例，可在「作業管理」新增或修改。')

elif page=='📚 作業管理':
    st.subheader('作業管理')
    with st.form('new_task',clear_on_submit=True):
        name=st.text_input('作業名稱',placeholder='例如：資料庫期末報告')
        due=st.date_input('截止日期',value=current.date())
        mins=st.number_input('預估完成時間（分鐘）',min_value=10,max_value=2400,value=100,step=10)
        if st.form_submit_button('➕ 新增作業',type='primary'):
            if not name.strip():st.error('請填寫作業名稱。')
            else:
                tasks.append({'id':uuid.uuid4().hex,'title':name.strip()[:100],'due':due.isoformat(),'minutes':int(mins),'done':False,'source':'手動新增'})
                clear_plan();log('作業管理',f'新增：{name[:100]}');st.rerun()
    for t in list(tasks):
        with st.expander(f"{'✅' if t['done'] else '⬜'} {t['title']} ｜ {t['due']}"):
            with st.form('edit_'+t['id']):
                title=st.text_input('名稱',t['title'])
                new_date=st.date_input('截止日期',value=date.fromisoformat(t['due']))
                new_mins=st.number_input('預估時間（分鐘）',10,2400,int(t['minutes']),10)
                done=st.checkbox('已完成',value=t['done'])
                left,right=st.columns(2)
                save=left.form_submit_button('儲存修改')
                delete=right.form_submit_button('刪除此作業')
                if delete:
                    tasks.remove(t);clear_plan();log('作業管理','刪除作業');st.rerun()
                if save:
                    if not title.strip():st.error('名稱不可留白。')
                    else:
                        t.update(title=title.strip()[:100],due=new_date.isoformat(),minutes=int(new_mins),done=done)
                        clear_plan();log('作業管理',f"更新：{t['title']}");st.rerun()

elif page=='📅 智慧學習規劃':
    st.subheader('自主決策與學習時段')
    st.caption('此版本以本機的作業與偏好進行規則式排程；尚未讀取 Google Calendar 忙碌時段。')
    if st.button('✨ 分析作業並產生計畫',type='primary'):
        st.session_state.plan,st.session_state.warnings=make_plan(tasks,st.session_state.preferences,now=current)
        st.session_state.plan_confirmed=False
        log('Planning',f"分析 {len(pending)} 項作業，產生 {len(st.session_state.plan)} 個學習區塊")
    plan=st.session_state.plan
    if plan:
        st.dataframe([{'日期':p['start'][:10],'開始':p['start'][11:16],'結束':p['end'][11:16],'學習任務':p['title'],'截止日':p['due']} for p in plan],hide_index=True,use_container_width=True)
        st.warning('以下為建議計畫，尚未寫入任何外部行事曆。')
        confirmed=st.checkbox('我已確認這份模擬學習計畫',value=st.session_state.plan_confirmed)
        st.session_state.plan_confirmed=confirmed
        if confirmed:
            st.download_button('📥 下載 ICS 行事曆檔（自行匯入 Google Calendar）',data=export_ics(plan),file_name='studymate_plan.ics',mime='text/calendar')
            st.success('已允許產生下載檔。系統並未自動新增 Google Calendar 事件。')
    else:st.info('點選上方按鈕開始產生學習計畫。')
    for w in st.session_state.warnings:st.warning(w)

elif page=='🤖 AI Agent 助理':
    st.subheader('與 StudyMate 對話')
    key=setting('OPENAI_API_KEY','')
    if key and key!='YOUR_OPENAI_API_KEY':
        mode=st.radio('回覆模式',['Demo 規則式','GPT 真實模型'],horizontal=True)
    else:
        mode='Demo 規則式'
        st.info('目前使用 Demo 規則式回覆。網站管理員於 Streamlit Secrets 設定 OPENAI_API_KEY 後，即可選擇 GPT 模式。')
    for m in st.session_state.messages:st.chat_message(m['role']).write(m['content'])
    question=st.chat_input('例如：今天先做哪項作業？')
    if question:
        st.session_state.messages.append({'role':'user','content':question})
        try:
            answer=gpt_reply(question,tasks,st.session_state.plan,key,setting('OPENAI_MODEL','gpt-5-mini')) if mode=='GPT 真實模型' else demo_reply(question,tasks,st.session_state.plan)
            log('Agent',f'{mode} 回答學習問題')
        except Exception as exc:
            answer=f'GPT 連線失敗（{type(exc).__name__}）。請檢查 API 金鑰、模型權限或使用額度；沒有自動改用模擬答案。'
            log('Agent','GPT 呼叫失敗')
        st.session_state.messages.append({'role':'assistant','content':answer});st.rerun()

elif page=='⚙️ 學習偏好':
    st.subheader('個人化學習設定')
    p=st.session_state.preferences
    with st.form('prefs'):
        start=st.slider('每日開始學習（小時）',0,22,p['start_hour'])
        end=st.slider('每日結束學習（小時）',1,24,p['end_hour'])
        study=st.number_input('每個學習區塊（分鐘）',10,180,p['study_minutes'],10)
        rest=st.number_input('區塊間休息（分鐘）',0,60,p['break_minutes'],5)
        if st.form_submit_button('儲存偏好',type='primary'):
            if start>=end:st.error('結束時間必須晚於開始時間。')
            else:
                st.session_state.preferences={'start_hour':start,'end_hour':end,'study_minutes':int(study),'break_minutes':int(rest)}
                clear_plan();log('Memory','更新個人學習偏好');st.success('偏好已儲存於目前瀏覽器工作階段。')
    st.warning('公開示範版不採用共享 SQLite 儲存個人資料；目前工作階段資料不保證長期保存。')

elif page=='📊 Agent 執行紀錄':
    st.subheader('Agent 可解釋性與操作紀錄')
    st.write('**運作原則**：先檢查資料 → 依期限排序 → 尋找可行時間 → 使用者確認 → 才能匯出。')
    st.dataframe(st.session_state.logs if st.session_state.logs else [{'time':'—','action':'尚未操作','details':'產生規劃或新增作業後顯示紀錄'}],hide_index=True,use_container_width=True)
    st.caption('紀錄僅保存在目前工作階段，不會上傳伺服器資料庫。')

else:
    st.subheader('五分鐘成果報告｜StudyMate AI 智慧學習代理系統')
    sections=[
        ('一、問題與使用者｜30 秒','大學生同時有多門課程，容易漏看截止日，也難以安排讀書時間。StudyMate 以大學生為主要服務對象。'),
        ('二、Agent 設計｜45 秒','LLM 負責自然語言理解；Planning 以規則式排程；Memory 記錄本次工作階段偏好與作業；Tools 目前支援 ICS 行事曆匯出。SKILL.md 約束行為及人機確認。'),
        ('三、運作流程｜45 秒','輸入或取得作業 → 期限排序 → 套用偏好 → 自動拆分 50 分鐘區塊 → 檢查衝突 → 顯示建議 → 使用者確認後下載 ICS。'),
        ('四、系統 Demo｜120 秒','依序展示：作業管理新增任務 → 首頁優先順序 → 智慧學習規劃 → 確認並下載 ICS → AI 助理問答 → 執行紀錄。'),
        ('五、效益與限制｜40 秒','本版已具備作業管理、可解釋排序、時間規劃、GPT 選配與離線 Demo。尚未串接 Moodle，未直接讀取或寫入 Google Calendar。公開展示資料僅供單次工作階段使用。'),
        ('六、結論｜20 秒','StudyMate 展示了 Agent 從資訊整理、目標推理到學習計畫生成的流程。未來將加入 Moodle API、OAuth 行事曆整合、登入權限與持久化資料。'),
    ]
    for title,content in sections:
        with st.expander(title,expanded=True):st.write(content)
    st.info('報告請以實際驗證過的功能為準。Demo 資料不能當成真實 Moodle 成效。')

st.divider()
st.caption('StudyMate v1.0 MVP • 繁體中文 • Asia/Taipei • 模擬作業資料 • 使用者保有最終控制權')
