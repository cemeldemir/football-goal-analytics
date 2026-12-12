import unittest
from dataclasses import replace
from free_odds import Budget,Fixture,dino_request,dino_quotes,coverage,utc,timedelta


class FreeStudy(unittest.TestCase):
    def setUp(self):
        self.now=utc('2026-12-12T10:00:00Z')
        self.f=Fixture('f','test','h','a',self.now+timedelta(hours=1))
        self.cross={'e':('league','x','y',self.f)}
        self.market=dict(key='both_teams_to_score',period='game',line=None,main=True,
                         paused=False,updated_at=self.now,outcomes=[dict(name='Yes',price='2.000'),dict(name='No',price='1.800')])
        self.event=dict(kind='game',sport='soccer',id='e',league='league',home=dict(id='x'),away=dict(id='y'),
                        start_time=self.f.kickoff,status='scheduled',live=False,books=[dict(key='b',markets=[self.market])])
        self.page=dict(as_of=self.now,events=[self.event])

    def quotes(self):
        return list(dino_quotes(self.page,self.cross,self.now))

    def test_denominator(self):
        q,=self.quotes()
        pool=[self.f,replace(self.f,key='g',league='other')]
        self.assertEqual(coverage(pool,[q,q],self.now,True)['rate'],.5)
        self.assertIsNone(coverage(pool,[q],self.now,False)['rate'])
        self.assertIsNone(coverage([],[],self.now,True)['rate'])
        self.assertEqual(coverage(pool,[q,replace(q,event='other')],self.now,True)['paired'],0)
        self.assertEqual(coverage(pool,[q,replace(q,fixture=pool[1])],self.now,True)['paired'],0)
        self.assertEqual(coverage(pool,[q,replace(q,yes=q.no)],self.now,True)['paired'],0)

    def test_time(self):
        q,=self.quotes()
        for bad in [replace(q,captured=self.f.kickoff),replace(q,updated=self.now-timedelta(hours=1))]:
            self.assertEqual(coverage([self.f],[bad],self.now,True)['paired'],0)
        with self.assertRaises(ValueError):
            utc('2026-12-12T10:00:00')

    def test_book_and_status(self):
        for obj,k,v in [(self.market,'period','h1'),(self.market,'paused',True),
                        (self.event,'live',True),(self.event,'home',{'id':'y'}),
                        (self.market['outcomes'][0],'price',None)]:
            old=obj[k];obj[k]=v
            self.assertFalse(self.quotes())
            obj[k]=old
        self.event['books']=[dict(key=str(i),markets=[dict(self.market,outcomes=[x])])
                             for i,x in enumerate(self.market['outcomes'])]
        self.assertFalse(self.quotes())

    def test_cost(self):
        b=Budget('dino',2500,self.now+timedelta(days=1))
        for i in range(4):
            b.reserve(self.now+timedelta(seconds=10*i),5)
            b.reconcile(200,5,2500-5*(i+1))
        with self.assertRaises(ValueError):
            b.reserve(self.now+timedelta(minutes=2),1)
        self.assertEqual(dino_request('epl',self.now,self.f.kickoff)[1]['limit'],5)

    def test_stops(self):
        for source,left in [('dino',500),('odds_api',100),('propline',250)]:
            b=Budget(source,left,self.f.kickoff)
            with self.assertRaises(ValueError):
                b.reserve(self.now,1)
        for status,balance in [(403,999),(429,999),(200,1001),(200,None)]:
            b=Budget('dino',1000,self.f.kickoff)
            b.reserve(self.now,1)
            with self.assertRaises(ValueError):
                b.reconcile(status,1,balance)
            with self.assertRaises(ValueError):
                b.reserve(self.now+timedelta(seconds=30),1)

    def test_headers(self):
        from free_odds import dino_headers
        headers={'x-requests-used':'5','x-requests-remaining':'2495','x-requests-last':'5',
                 'x-ratelimit-limit':'100','x-ratelimit-remaining':'99'}
        b=Budget('dino',2500,self.f.kickoff)
        b.reserve(self.now,5)
        dino_headers(b,200,headers)
        self.assertEqual(b.left,2495)
        for name in headers:
            b=Budget('dino',2500,self.f.kickoff)
            b.reserve(self.now,5)
            with self.assertRaises(ValueError):
                dino_headers(b,200,{k:v for k,v in headers.items() if k!=name})
            self.assertTrue(b.stopped)

    def test_zero_and_unobserved(self):
        self.assertEqual(coverage([self.f],[],self.now,True)['rate'],0)
        self.assertIsNone(coverage([self.f],[],self.now,False)['rate'])
        self.assertFalse(coverage([self.f],[],self.now,False)['complete'])
        b=Budget('dino',2000,self.f.kickoff)
        b.reserve(self.now,0)
        b.reconcile(200,0,2000)
        with self.assertRaises(ValueError):
            b.reserve(self.now+timedelta(seconds=9),5)
