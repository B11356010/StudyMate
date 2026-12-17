from __future__ import annotations
import math, uuid
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
TZ = ZoneInfo('Asia/Taipei')

def sample_tasks(today=None):
    today=today or datetime.now(TZ).date()
    return [{'id':uuid.uuid4().hex,'title':name,'due':(today+timedelta(days=delta)).isoformat(),'minutes':mins,'done':False,'source':'模擬資料'} for name,delta,mins in [('人工智慧報告',1,100),('供應鏈管理簡報',4,100),('英文練習',7,50)]]

def priorities(tasks,today=None):
    today=today or datetime.now(TZ).date()
    out=[]
    for t in tasks:
        if t.get('done'):continue
        days=(date.fromisoformat(t['due'])-today).days
        out.append({**t,'days_left':days,'priority':'逾期' if days<0 else '高' if days<=1 else '中' if days<=4 else '低'})
    return sorted(out,key=lambda t:(t['due'],-int(t['minutes']),t['title']))

def make_plan(tasks,preferences,now=None,busy=None,horizon_days=14):
    now=(now or datetime.now(TZ)).astimezone(TZ)
    busy=list(busy or [])
    start_hour=int(preferences.get('start_hour',19));end_hour=int(preferences.get('end_hour',22))
    block=int(preferences.get('study_minutes',50));rest=int(preferences.get('break_minutes',10))
    if not (0<=start_hour<end_hour<=24 and 10<=block<=180 and 0<=rest<=60):raise ValueError('Invalid preferences')
    plan=[];warnings=[]
    for t in priorities(tasks,now.date()):
        deadline=date.fromisoformat(t['due'])
        if deadline<now.date():
            warnings.append(f"{t['title']} 已逾期，無法安排在截止前。")
            continue
        needed=math.ceil(max(1,int(t['minutes']))/block);placed=0
        day=now.date()
        while day<=min(deadline,now.date()+timedelta(days=horizon_days)) and placed<needed:
            minute=start_hour*60
            while minute+block<=end_hour*60 and placed<needed:
                start=datetime.combine(day,time.min,TZ)+timedelta(minutes=minute)
                end=start+timedelta(minutes=block)
                if start>now and not any(start<b and end>a for a,b in busy):
                    plan.append({'task_id':t['id'],'title':t['title'],'start':start.isoformat(),'end':end.isoformat(),'due':t['due']})
                    busy.append((start,end));placed+=1
                minute+=block+rest
            day+=timedelta(days=1)
        if placed<needed:warnings.append(f"{t['title']} 還有 {needed-placed} 個學習時段無法於期限前排入。")
    return sorted(plan,key=lambda x:x['start']),warnings

def export_ics(plan):
    def esc(s):return str(s).replace('\\','\\\\').replace('\n','\\n').replace(',','\\,').replace(';','\\;')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//StudyMate//ZH-TW','CALSCALE:GREGORIAN','METHOD:PUBLISH']
    for e in plan:
        start=datetime.fromisoformat(e['start']).astimezone(timezone.utc)
        end=datetime.fromisoformat(e['end']).astimezone(timezone.utc)
        lines+=['BEGIN:VEVENT',f"UID:{uuid.uuid4().hex}@studymate.local",f'DTSTAMP:{stamp}',f"DTSTART:{start.strftime('%Y%m%dT%H%M%SZ')}",f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}",f"SUMMARY:{esc('[StudyMate] '+e['title'])}",'DESCRIPTION:StudyMate 規劃，匯入前請自行確認。','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:學習提醒','TRIGGER:-PT10M','END:VALARM','END:VEVENT']
    return ('\r\n'.join(lines+['END:VCALENDAR',''])).encode('utf-8')
