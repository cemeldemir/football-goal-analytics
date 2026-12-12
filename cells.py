"""Only an owner-initiated, SHA-pinned Actions run can submit this week."""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlsplit, quote, urlencode
from discovery import Client, TARGETS, pages, resolve, valid_id


URL = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-cells'


def send(doc, expected):
    body = json.dumps(doc, separators=(',', ':')).encode()
    audience = URL + '#' + hashlib.sha256(body).hexdigest()
    url = urlsplit(os.environ['ACTIONS_ID_TOKEN_REQUEST_URL'])
    if url.scheme != 'https' or not url.hostname.endswith('.actions.githubusercontent.com'):
        raise ValueError
    oidc = HTTPSConnection(url.hostname, timeout=20)
    oidc.request('GET', url.path + '?' + url.query + '&audience=' + quote(audience, safe=''),
                 headers={'Authorization': 'Bearer ' + os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']})
    response = oidc.getresponse()
    if response.status != 200:
        print('Identity status',response.status)
        raise ValueError
    token = json.loads(response.read(32000))['value']
    oidc.close()
    target = urlsplit(URL)
    api = HTTPSConnection(target.hostname, timeout=40)
    api.request('POST', target.path, body, {'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    code = api.getresponse().status
    api.close()
    print('Endpoint status',code)
    if code != expected:
        raise ValueError


import time
from datetime import timedelta
from email.utils import parsedate_to_datetime

UTC=timezone.utc
TODAY=datetime(2026,12,12,tzinfo=UTC)


class Budget:
    def __init__(self):
        self.calls=0
        self.remaining=None
        self.ceiling=39
        self.boundary=TODAY+timedelta(days=1)
        self.reported=None
        self.previous=None

    def check(self, headers, clock=None):
        values=[]
        for k in ('Limit','Remaining','Reset'):
            field=headers.get('X-Quota-'+k)
            if field is None or not field.isascii() or not field.isdigit():
                print('Quota field',k,'missing' if field is None else 'noninteger')
                raise ValueError
            values.append(int(field))
        limit,left,reset=values
        try:
            now=parsedate_to_datetime(headers['Date']).astimezone(UTC)
        except (ValueError,TypeError,KeyError,AttributeError):
            print('Invalid server date')
            raise ValueError from None
        midnight=TODAY+timedelta(days=1)
        clock=clock or datetime.now(UTC)
        reported=now+timedelta(seconds=reset)
        delta=(reported-midnight).total_seconds()
        conditions={'plan':limit==15000,'balance':0<=left<limit,
                    'day':now.date()==TODAY.date()==clock.date(),
                    'fresh':abs((clock-now).total_seconds())<=30,
                    'countdown':0<reset<=86400,
                    'reset':abs(delta)<=2 or abs(delta-3599)<=2,
                    'stable':self.reported is None or abs((reported-self.reported).total_seconds())<=2,
                    'clock':self.previous is None or now>=self.previous,
                    'window':max(clock,now)+timedelta(seconds=60)<min(self.boundary,reported),
                    'monotonic':left<(14914 if self.remaining is None else self.remaining)}
        if not all(conditions.values()):
            print('Inconsistent quota',*[k for k,v in conditions.items() if not v])
            raise ValueError
        self.boundary=min(self.boundary,reported)
        self.reported=self.reported or reported
        self.previous=now
        self.remaining=left
        if self.calls==1:
            print('ALLOWANCE',limit,left,limit-left,reset,flush=True)
        if left < max(500,limit//10)+self.ceiling-self.calls:
            raise ValueError

    def get(self,path):
        if datetime.now(UTC)+timedelta(seconds=60)>=self.boundary or self.calls>=self.ceiling or (self.remaining is not None and self.remaining<=1500):
            raise ValueError
        self.calls+=1
        time.sleep(.35)
        conn=HTTPSConnection('api.pitchapi.dev',timeout=18)
        try:
            conn.request('GET','/v1/'+path,headers={'X-API-KEY':os.environ['PITCH_API_KEY']})
            res=conn.getresponse()
            if res.status!=200:
                print('Provider status',res.status)
                raise ValueError
            self.check(res.headers)
            if res.getheader('Link'):
                raise ValueError
            obj=json.loads(res.read(4000000))
            for part in (obj,obj['data']):
                if any(k in part for k in ('has_more','cursor','next','next_page')):
                    raise ValueError
                meta=part.get('pagination')
                if meta and (meta.get('page')!=1 or meta.get('total_pages')!=1):
                    raise ValueError
            return obj
        finally:
            conn.close()


def stamp(t):
    return t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def prepare(rows,leagues,cell,now):
    scheduled=cell>=40
    ids={r[0]:i for i,r in enumerate(leagues)}
    flags=[0,0,0]
    items={}
    for r in rows:
        idx=ids.get((r.get('league') or {}).get('id')) if scheduled else cell%20
        if idx is None:
            continue
        if r.get('status')!=('not_started' if scheduled else 'finished'):
            flags[2]+=1
            continue
        key=r.get('id')
        try:
            kickoff=datetime.fromisoformat(r['time_utc'].replace('Z','+00:00'))
            if not valid_id(key) or kickoff.utcoffset() is None or kickoff.microsecond:
                raise ValueError
            kickoff=kickoff.astimezone(UTC)
            if scheduled and (kickoff<=now or kickoff.date()!=(TODAY+timedelta(days=cell-40)).date()):
                raise ValueError
            if not scheduled and kickoff>now:
                raise ValueError
        except (ValueError,KeyError,TypeError,AttributeError):
            flags[2]+=1
            continue
        teams=[r.get(k) or {} for k in ('home_team','away_team')]
        if not all(valid_id(t.get('id')) and isinstance(t.get('name'),str) and
                   t['name'].strip() and t['name'].isprintable() and len(t['name'])<=150
                   for t in teams) or teams[0]['id']==teams[1]['id']:
            flags[0]+=1
            continue
        scores=[r.get('score_home'),r.get('score_away')]
        if scheduled and scores!=[None,None]:
            flags[2]+=1
            continue
        if not scheduled and not all(type(n) is int and 0<=n<=99 for n in scores):
            flags[1]+=1
            continue
        item=[key,idx,stamp(kickoff),*[[t['id'],t['name'].strip()] for t in teams],*scores,r['status']]
        if key in items:
            if items[key]!=item:
                raise ValueError
            flags[2]+=1
        items[key]=item
    return dict(cell=cell,observed=stamp(now),flags=flags,leagues=leagues,games=list(items.values()))


def run(budget):
    catalog=pages(budget.get,'leagues','leagues')
    resolved=[resolve(catalog,t) for t in TARGETS]
    leagues=[[l['id'],l['country_code'].upper(),l['name']] for l in resolved]
    if len(set(l[0] for l in leagues))!=20:
        raise ValueError
    for i in range(8):
        day=(TODAY+timedelta(days=i)).date().isoformat()
        data=budget.get('date/'+day+'?status=upcoming')['data']
        if data['date']!=day or not isinstance(data['matches'],list):
            raise ValueError
        doc=prepare(data['matches'],leagues,40+i,datetime.now(UTC))
        if any(not valid_id((r.get('league') or {}).get('id')) for r in data['matches']):
            raise ValueError
        send(doc,201)
        print('DAY',i,len(doc['games']),*doc['flags'],flush=True)
    for c in [1,0,*range(2,30)]:
        i=c%20
        lid=leagues[i][0]
        year=2026-c//20
        season=str(year) if i==15 else f'{year}/{year+1}'
        if season not in resolved[i]['seasons']:
            raise ValueError
        path=f'leagues/{lid}/matches?'+urlencode(dict(season=season,status='played'))
        rows=pages(budget.get,path,'matches',(lid,season))
        doc=prepare(rows,leagues,c,datetime.now(UTC))
        if not doc['games']:
            raise ValueError
        send(doc,201)
        print('CELL',c,len(doc['games']),*doc['flags'],flush=True)


if __name__=='__main__':
    budget=Budget()
    try:
        if (os.environ['GITHUB_REPOSITORY'],os.environ['GITHUB_REF'],os.environ['GITHUB_EVENT_NAME'],
            os.environ['GITHUB_ACTOR'],os.environ['GITHUB_RUN_ATTEMPT']) != (
            'cemeldemir/football-goal-analytics','refs/heads/sprint1/calendar-1212','push','cemeldemir','1'):
            raise ValueError
        if sys.argv[1:]==['--preflight']:
            send({},204)
        elif sys.argv[1:]==['--submit']:
            run(budget)
        else:
            raise ValueError
    except Exception:
        raise SystemExit('Bounded phase stopped') from None
    finally:
        print('REQUESTS',budget.calls,budget.remaining)
