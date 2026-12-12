from eligibility import eligible, History
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import TestCase


class Masks(TestCase):
    def setUp(self):
        self.cut=datetime(2026,12,12,tzinfo=timezone.utc)
        t=self.cut-timedelta(days=1)
        self.row=History('prior',t-timedelta(hours=3),'finished',(0,0),t,t,t,True,True,(0.0,1.0),t,t,True)

    def gate(self,**kw):
        return eligible(replace(self.row,**kw),'target',self.cut,self.cut+timedelta(minutes=5))

    def test_null_and_zero(self):
        self.assertTrue(self.gate().xg)
        for value in [(0,None),(float('nan'),0),(0,-1),(False,1)]:
            m=self.gate(xg=value)
            self.assertTrue(m.score)
            self.assertFalse(m.xg)

    def test_late_stats(self):
        for value in [None,self.cut,self.cut+timedelta(days=1)]:
            m=self.gate(stats_ingested=value)
            self.assertTrue(m.score)
            self.assertFalse(m.xg)

    def test_no_lookahead(self):
        for kw in [dict(identity='target'),dict(clear=False),dict(standard_90=False),dict(status='awarded'),
                   dict(score=(None,1)),dict(identity_known=self.cut),dict(score_ingested=self.cut),
                   dict(score_observed=self.cut.replace(tzinfo=None))]:
            m=self.gate(**kw)
            self.assertFalse(m.score or m.xg)
        with self.assertRaises(ValueError):
            eligible(self.row,'target',self.cut,self.cut)
