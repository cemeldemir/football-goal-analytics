import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlsplit, quote, urlencode
from discovery import valid_id, numeric
from cells import Budget, UTC, stamp


URL = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-strata'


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
    reply = api.getresponse()
    code = reply.status
    result = json.loads(reply.read(16000)) if code==200 else None
    api.close()
    print('Endpoint status',code)
    if code != expected:
        raise ValueError
    return result


MANIFEST = '09e8692cf6caa6f99b121ce10390b715ff91a2ea745956c574571ba314349750'


def classify(data, identity):
    if [data['match_id'],data['home_team']['id'],data['away_team']['id']] != list(identity):
        raise ValueError
    periods=[p for p in data['periods'] if p['period'].lower() in
             ('all','full','fulltime','full_time','match','full match')]
    if len(periods)!=1:
        return [None]*6+['CCCC' if periods else 'MMMM', False]
    items=[i for group in periods[0]['groups'] for i in group['items']]
    values=[]
    flags=[]
    repeated=False
    for j,key in enumerate(('expected_goals','total_shots','ShotsOnTarget','expected_goals_against')):
        found=[i for i in items if i['key']==key]
        repeated |= len(found)>1
        pairs=set()
        for item in found:
            pair=[]
            for side in ('home','away'):
                v=item.get(side)
                if numeric(v,j in (1,2)) and float(v)<=200:
                    pair.append(int(v) if j in (1,2) else float(v))
                else:
                    pair.append(None)
            pairs.add(tuple(pair))
        flag='M' if not pairs else 'C' if len(pairs)>1 else 'I' if None in next(iter(pairs)) else 'P'
        flags.append(flag)
        if j<3:
            values.extend(next(iter(pairs)) if flag=='P' else (None,None))
    if flags[2]=='P' and (flags[1]!='P' or any(values[i+4]>values[i+2] for i in (0,1))):
        flags[2]='C' if flags[1]=='P' else 'I'
        values[4:]=[None,None]
    return values+[''.join(flags),repeated]


def study(b):
    scope=send({},200)
    if len(scope)!=40 or any(len(r)!=3 or not all(map(valid_id,r)) or r[1]==r[2] for r in scope):
        raise ValueError
    ids=[r[0] for r in scope]
    if len(set(ids))!=40 or hashlib.sha256(','.join(ids).encode()).hexdigest()!=MANIFEST:
        raise ValueError
    rows=[]
    for identity in scope:
        mid=identity[0]
        obj=b.get('matches/'+mid+'/stats')
        if obj.get('error') or obj.get('errors'):
            raise ValueError
        rows.append([mid,stamp(datetime.now(UTC)),*classify(obj['data'],identity)])
    send(rows,201)
    print('Pairs xG shots target direct-xGA',*[sum(r[8][i]=='P' for r in rows) for i in range(4)])


if __name__=='__main__':
    b=Budget()
    b.ceiling=40
    b.remaining=14848
    try:
        if (os.getenv('GITHUB_REPOSITORY'),os.getenv('GITHUB_REF'),os.getenv('GITHUB_RUN_ATTEMPT'))!=(
            'cemeldemir/football-goal-analytics','refs/heads/sprint1/strata-1212','1'):
            raise ValueError
        study(b)
    except Exception as e:
        import traceback
        print('Stage lines',[f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__])
        raise SystemExit('Stopped '+type(e).__name__) from None
    finally:
        print('Calls and last validated balance',b.calls,b.remaining)
