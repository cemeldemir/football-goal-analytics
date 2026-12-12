import unittest
from strata import classify


class Strata(unittest.TestCase):
    def test_flags(self):
        items=[dict(key='expected_goals',home='0',away='0.25'),
               dict(key='total_shots',home=3,away=5),dict(key='ShotsOnTarget',home=3,away=2)]
        d=dict(match_id='t',home_team=dict(id='h'),away_team=dict(id='a'),
               periods=[dict(period='ALL',groups=[dict(items=items)])])
        mid=['t','h','a']
        self.assertEqual(classify(d,mid),[0,0.25,3,5,3,2,'PPPM',False])
        with self.assertRaises(ValueError):
            classify(d,['t','a','h'])
        items[2]['home']=4
        self.assertEqual(classify(d,mid)[4:7],[None,None,'PPCM'])
        items[1]['away']=None
        items.append(dict(items[0],home=2))
        self.assertEqual(classify(d,mid),[None]*6+['CIIM',True])
        d['periods']*=2
        self.assertEqual(classify(d,mid)[6],'CCCC')
        d['periods']=[]
        self.assertEqual(classify(d,mid)[6],'MMMM')
