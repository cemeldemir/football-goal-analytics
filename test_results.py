import unittest
from results import unique


class Results(unittest.TestCase):
    def row(self, **overrides):
        return dict(dict(id="test", status="finished", time_utc="2026-12-11T19:00:00Z",
                         home_team={"name":"A"}, away_team={"name":"B"},
                         score_home=0, score_away=0), **overrides)

    def test_zero(self):
        for a,b in [(0,0),(1,0),(0,2),(1,1)]:
            self.assertEqual(unique([(0,self.row(score_home=a,score_away=b))])[0][-2:],[a,b])

    def test_reject(self):
        for args in [dict(score_home=None),dict(score_away=False),dict(score_home=-1),
                     dict(status="live"),dict(id=None),dict(home_team={}),
                     dict(time_utc="2026-12-05T01:00:00+03:00"),dict(time_utc=None)]:
            self.assertFalse(unique([(0,self.row(**args))]))

    def test_duplicate(self):
        entries = [(0,self.row())]*2
        self.assertEqual(len(unique(entries)),1)
        self.assertFalse(unique(entries+[(0,self.row(score_away=1))]))

    def test_utc(self):
        self.assertEqual(unique([(0,self.row(time_utc="2026-12-12T01:00:00+03:00"))])[0][0],"2026-12-11")
