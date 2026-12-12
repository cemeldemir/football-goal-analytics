"""One owner run. Aggregate diagnostics only."""
import json, os, re, time
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlencode

names = [
 ('England','Premier League'),('England','Championship'),('Germany','Bundesliga'),
 ('Germany','2. Bundesliga'),('Spain','La Liga'),('Spain','Segunda División'),
 ('France','Ligue 1'),('France','Ligue 2'),('Italy','Serie A'),('Italy','Serie B'),
 ('Netherlands','Eredivisie'),('Belgium','Jupiler Pro League|Pro League|First Division A'),
 ('Portugal','Primeira Liga'),('Turkey','Süper Lig'),('Denmark','Superliga'),
 ('Norway','Eliteserien'),('Austria','Bundesliga'),('Switzerland','Super League'),
 ('Poland','Ekstraklasa'),('Czech-Republic','Czech Liga|First League|1. Liga')]
calls=0
left=None
stage='start'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def conservative_balance(previous, reported):
    """Never infer extra credits from an observed one-request header discrepancy."""
    require(type(previous) is int and type(reported) is int and
            25 <= reported <= 100 and reported <= previous + 1, 'daily quota')
    remaining = min(previous - 1, reported)
    require(remaining >= 25, 'budget')
    return remaining


def get(path, **args):
    global calls,left,stage
    stage=path
    require(calls<13 and (left is None or left>25),'budget')
    if calls:
        time.sleep(9)
    require(datetime.now(timezone.utc).date().isoformat()=='2026-12-12','date')
    key=os.environ['FGA_API_FOOTBALL_KEY']
    require(bool(key),'configuration')
    conn=HTTPSConnection('v3.football.api-sports.io',timeout=25)
    calls+=1
    conn.request('GET','/'+path+('?' + urlencode(args) if args else ''),headers={'x-apisports-key':key})
    r=conn.getresponse()
    print('AF HTTP',calls,path,r.status,flush=True)
    require(r.status==200,'http')
    data=json.loads(r.read(16000000))
    conn.close()
    if data['errors']:
        msg=str(data['errors']).lower()
        years=sorted(set(re.findall(r'\b20[12][0-9]\b',msg)))
        print('AF error', 'plan' if 'plan' in msg or 'subscription' in msg else
              'quota' if 'limit' in msg else 'provider', 'season' if 'season' in msg else '',
              years if 'season' in msg else [])
        raise ValueError
    result=data['response']
    limit=r.getheader('x-ratelimit-requests-limit')
    balance=r.getheader('x-ratelimit-requests-remaining')
    minute=r.getheader('x-ratelimit-limit')
    available=r.getheader('x-ratelimit-remaining')
    print('AF daily limit remaining minute limit remaining',
          *[int(v) if v and re.fullmatch('[0-9]{1,5}',v) else 'absent' if v is None else 'invalid'
            for v in (limit,balance,minute,available)])
    if path=='status':
        s=result['subscription']
        q=result['requests']
        require(s['active'] is True and s['plan']=='Free' and q['limit_day']==100,'plan')
        left=100-q['current']
        require(25<=left<=95,'budget')
        print('AF active Free 100 remaining',left)
        require((limit,balance) in [(None,None),('100',str(left))],'status quota')
        left=min(left,91)-1
    else:
        checks={'limit':limit=='100','balance-format':bool(balance and balance.isascii() and balance.isdigit())}
        if checks['balance-format']:
            checks.update(reserve=int(balance)>=25,small_discrepancy=int(balance)<=left+1)
        if not all(checks.values()):
            print('AF daily check failed',*[k for k,v in checks.items() if not v])
            raise ValueError('daily quota')
        left=conservative_balance(left,int(balance))
    if (minute,available)!=(None,None):
        require(int(minute)>=8 and 0<int(available)<=int(minute),'minute quota')
    if path!='status':
        require(data['results']==len(result) and data['paging']['current']==args.get('page',1),'paging')
    return result,data.get('paging',{}).get('total',1)


def paired(book,market):
    return any(b['id']==market and b['name']=='Both Teams Score' and
               {'Yes','No'} <= {v['value'] for v in b['values'] if
                 re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',str(v.get('odd'))) and float(v['odd'])>1}
               for b in book['bets'])


def run():
    get('status')
    market=8
    for lid,day in [(39,'2026-12-13'),(78,'2026-12-13'),(135,'2026-12-13'),(140,'2026-12-13')]:
        query=dict(league=lid,season=2026,date=day)
        rows,n=get('fixtures',**query)
        require(n<=1 and all(r['league']['id']==lid and r['league']['season']==2026 for r in rows),'mapping')
        matches={r['fixture']['id']:(lid,r['fixture']['timestamp']) for r in rows
                 if r['fixture']['status']['short']=='NS' and r['fixture']['timestamp']>time.time()
                 and datetime.fromtimestamp(r['fixture']['timestamp'],timezone.utc).date().isoformat()==day}
        fixtures={day:matches}
        print('AF upcoming league date denominator',lid,day,len(matches))
        if not matches:
            continue
        seen=set()
        pairs=set()
        valid=set()
        for page in range(1,3):
            rows,n=get('odds',**query,bet=market,page=page)
            for r in rows:
                f=r['fixture']
                k=f['id']
                if fixtures[day].get(k)!=(r['league']['id'],f['timestamp']):
                    continue
                seen.add(k)
                if any(paired(book,market) for book in r['bookmakers']):
                    pairs.add(k)
                    if r.get('update'):
                        t=datetime.fromisoformat(r['update'].replace('Z','+00:00'))
                        if t.tzinfo and t.timestamp()<=time.time()<f['timestamp']:
                            valid.add(k)
            print('AF cumulative date page total matched paired pregame leagues',day,page,n,
                  len(seen),len(pairs),len(valid),len({fixtures[day][k][0] for k in valid}))
            if page>=n:
                break
if __name__=='__main__':
    try:
        run()
    except Exception as e:
        print('AF stop',stage,type(e).__name__,e.args[0] if type(e)==ValueError and e.args and
              e.args[0] in ('date','configuration','budget','plan','status quota','minute quota',
                             'daily quota','paging','mapping','market','http') else '')
        raise SystemExit(1) from None
    finally:
        print('AF attempts last verified balance',calls,left)
