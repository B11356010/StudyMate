from pathlib import Path
import json

def demo_reply(message,tasks,plan):
    pending=sorted((t for t in tasks if not t['done']),key=lambda x:x['due'])
    if not pending:return '目前沒有未完成的作業。'
    top=pending[0]
    if any(x in message for x in ('安排','規劃','計畫')):return f"目前有 {len(pending)} 項作業，建議先完成「{top['title']}」。請前往「學習規劃」產生時段。"
    return f"最優先是「{top['title']}」（截止 {top['due']}）。目前剩下 {len(pending)} 項任務。Demo 回覆採規則式邏輯，並未呼叫 GPT。"

def gpt_reply(message,tasks,plan,key,model='gpt-5-mini'):
    from openai import OpenAI
    instructions=Path(__file__).with_name('SKILL.md').read_text(encoding='utf-8')
    payload=json.dumps({'question':message,'tasks':tasks,'proposed_plan':plan[:40]},ensure_ascii=False)
    client=OpenAI(api_key=key,timeout=25,max_retries=1)
    response=client.responses.create(model=model,instructions=instructions+'\n不得聲稱已連結 Moodle、Google Calendar 或執行任何工具。本次只能給建議。',input=payload,max_output_tokens=600,store=False)
    return response.output_text or '沒有收到模型回應。'
