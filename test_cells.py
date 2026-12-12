import unittest
from cells import Budget, prepare, TODAY
from unittest.mock import patch


class Cells(unittest.TestCase):
    def setUp(self):
        printer=patch('builtins.print')
        printer.start()
        self.addCleanup(printer.stop)

    headers={'Date':'Sat, 12 Dec 2026 10:00:00 GMT','X-Quota-Reset':'50400',
             'X-Quota-Remaining':'14860','X-Quota-Limit':'15000'}
    def test_budget(self):
        b=Budget()
        b.check(self.headers,TODAY.replace(hour=10))
        for k,v in [('Reset','80000'),('Remaining','14860'),('Remaining','1500'),('Limit','0')]:
            with self.assertRaises(ValueError):
                b.check({**self.headers,'X-Quota-'+k:v})
        with self.assertRaises(ValueError):
            b.check({})
        b.calls=17
        with self.assertRaises(ValueError):
            b.get('test')

    @patch('cells.time.sleep')
    @patch('cells.HTTPSConnection')
    def test_no_retry(self,conn,_):
        for status in [403,429]:
            b=Budget()
            conn.return_value.getresponse.return_value.status=status
            with self.assertRaises(ValueError),patch.dict('os.environ',PITCH_API_KEY=''):
                b.get('test')
            self.assertEqual(b.calls,1)

    def test_schedule(self):
        r=dict(id='t',league=dict(id='l'),home_team=dict(id='a',name='A'),
               away_team=dict(id='b',name='B'),status='not_started',time_utc='2026-12-12T21:30:00Z')
        p=prepare([r,r,dict(r,score_home=0),dict(r,league={})],[['l']],40,TODAY)
        self.assertEqual(len(p['games']),1)
        self.assertEqual(p['games'][0][5:7],[None,None])
        r.update(status='finished',time_utc='2026-12-11T21:30:00Z',score_home=0,score_away=0)
        p=prepare([r,dict(r,score_home=None),dict(r,home_team={})],[['l']],0,TODAY)
        self.assertEqual(p['flags'],[1,1,0])
        self.assertEqual(len(p['games']),1)
