import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from study_core import sample_tasks, priorities, make_plan, export_ics

class TestPlan(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,17,22,37,tzinfo=ZoneInfo('Asia/Taipei'))
        self.p={'start_hour':19,'end_hour':22,'study_minutes':50,'break_minutes':10}
    def test_priorities(self):
        self.assertEqual(priorities(sample_tasks(self.now.date()),self.now.date())[0]['title'],'人工智慧報告')
    def test_schedule(self):
        plan,warnings=make_plan(sample_tasks(self.now.date()),self.p,self.now)
        self.assertEqual(len(plan),5)
        self.assertFalse(warnings)
        for event in plan:self.assertLessEqual(event['start'][:10],event['due'])
    def test_busy(self):
        now=self.now
        busy=[(datetime(2026,12,18,19,tzinfo=now.tzinfo),datetime(2026,12,18,19,50,tzinfo=now.tzinfo))]
        plan,_=make_plan(sample_tasks(now.date())[:1],self.p,now,busy)
        self.assertEqual(len(plan),2)
        self.assertNotIn('T19:00',plan[0]['start'])
    def test_ics(self):
        plan,_=make_plan(sample_tasks(self.now.date()),self.p,self.now)
        self.assertEqual(export_ics(plan).count(b'BEGIN:VEVENT'),5)
    def test_overdue(self):
        tasks=sample_tasks(self.now.date())
        plan,w=make_plan(tasks,self.p,self.now+timedelta(days=10))
        self.assertFalse(plan)
        self.assertEqual(len(w),3)
if __name__=='__main__':unittest.main()
