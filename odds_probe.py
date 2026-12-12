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


def get(path, **args):
    global calls,left,stage
    stage=path
    require(calls<25 and (left is None or left>25),'budget')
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
    if path=='status':
        s=result['subscription']
        q=result['requests']
        require(s['active'] is True and s['plan']=='Free' and q['limit_day']==100,'plan')
        left=100-q['current']
        require(25<=left<=100,'budget')
        print('AF active Free 100 remaining',left)
        require((limit,balance) in [(None,None),('100',str(left))],'status quota')
    else:
        checks={'limit':limit=='100','balance-format':bool(balance and balance.isascii() and balance.isdigit())}
        if checks['balance-format']:
            checks.update(reserve=int(balance)>=25,decrease=int(balance)<left)
        if not all(checks.values()):
            print('AF daily check failed',*[k for k,v in checks.items() if not v])
            raise ValueError('daily quota')
        left=int(balance)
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
    bets,n=get('odds/bets')
    require(n==1,'paging')
    market,=[b['id'] for b in bets if b['name']=='Both Teams Score']
    require(type(market)==int,'market')
    print('AF BTTS id',market)
    catalog,n=get('leagues')
    require(n==1,'paging')
    ids={}
    flags=0
    for i,(country,league) in enumerate(names):
        found=[r for r in catalog if r['country']['name']==country and
               r['league']['name'] in league.split('|') and r['league']['type']=='League']
        if len(found)!=1:
            print('AF unresolved index',i)
            continue
        r=found[0]
        seasons=[s for s in r['seasons'] if s['year']==2026]
        lid=r['league']['id']
        require(type(lid)==int and lid not in ids,'mapping')
        ids[lid]=i
        flags+=int(bool(seasons and seasons[0]['coverage'].get('odds')))
        print('AF mapped index id season',i,lid,len(seasons))
    print('AF mapped metadata',len(ids),flags)
    require(len(ids)>0,'mapping')
    days=['2026-12-12','2026-12-13']
    fixtures={}
    for day in days:
        rows,n=get('fixtures',date=day)
        require(n<=1,'paging')
        matches={r['fixture']['id']:(r['league']['id'],r['fixture']['timestamp'])
                 for r in rows if r['league']['id'] in ids and r['league']['season']==2026
                 and r['fixture']['status']['short']=='NS' and r['fixture']['timestamp']>time.time()}
        fixtures[day]=matches
        print('AF upcoming',day,len(matches),len({v[0] for v in matches.values()}))
    for day in days:
        seen=set()
        pairs=set()
        valid=set()
        for page in range(1,10):
            rows,n=get('odds',date=day,bet=market,page=page)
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
    get('fixtures',league=next(iter(ids)),season=2026,next=1)
    print('AF explicit season request accepted')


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
