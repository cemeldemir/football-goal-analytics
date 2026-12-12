from sample import normalized
import unittest


class Sample(unittest.TestCase):
    def test_normalization(self):
        items=[dict(key='expected_goals',home='0.0',away='1.25'),
               dict(key='total_shots',home=0,away=4)]
        d=dict(match_id='test',periods=[dict(period='ALL',groups=[dict(items=items)])])
        self.assertEqual(normalized(d,'test'),[0,1.25,0,4,None,None])
        with self.assertRaises(ValueError):
            normalized(d,'other')
        items.append(dict(key='ShotsOnTarget',home=1,away=0))
        with self.assertRaises(ValueError):
            normalized(d,'test')
        items[-1]['home']=None
        with self.assertRaises(ValueError):
            normalized(d,'test')
        d['periods'][0]['period']='half'
        with self.assertRaises(ValueError):
            normalized(d,'test')
