import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlsplit, quote, urlencode
from discovery import valid_id, numeric
from cells import Budget, UTC, stamp


URL = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-sample'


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
    result = json.loads(reply.read(4096)) if code==200 else None
    api.close()
    print('Endpoint status',code)
    if code != expected:
        raise ValueError
    return result


def normalized(data, mid):
    if data['match_id'] != mid:
        raise ValueError
    period, = [p for p in data['periods'] if p['period'].lower() in
               ('all','full','fulltime','full_time','match','full match')]
    items = [i for group in period['groups'] for i in group['items']]
    values = []
    for key in ('expected_goals','total_shots','ShotsOnTarget'):
        found = [i for i in items if i['key']==key]
        if not found:
            values += [None,None]
            continue
        # Keys may repeat across full-match groups. Require numeric agreement.
        pairs=set()
        for item in found:
            pair=[]
            for side in ['home','away']:
                v=item.get(side)
                if v is None:
                    pair.append(None)
                elif numeric(v,key!='expected_goals') and float(v)<=200:
                    pair.append(float(v) if key=='expected_goals' else int(v))
                else:
                    raise ValueError
            pairs.add(tuple(pair))
        if len(pairs)!=1:
            raise ValueError
        values.extend(pairs.pop())
        if (values[-2] is None)!=(values[-1] is None):
            raise ValueError
    if values[0] is None and values[2] is None:
        raise ValueError
    for i in (0,1):
        if values[4+i] is not None and (values[2+i] is None or values[4+i]>values[2+i]):
            raise ValueError
    return values


def study(b):
    scope=send({},200)
    ids=scope['sample']
    gaps=scope['gaps']
    if len(ids)!=6 or len(set(ids))!=6 or not all(map(valid_id,ids)) or len(gaps)!=3:
        raise ValueError
    for i,day in enumerate(('2025-11-22','2025-07-20','2026-02-08')):
        data=b.get('date/'+day+'?status=all')['data']
        if data['date']!=day or not isinstance(data['matches'],list):
            raise ValueError
        matches=[m for m in data['matches'] if
                 [m['league']['id'],m['home_team']['id'],m['away_team']['id']] in gaps]
        finals=[m for m in matches if m.get('status')=='finished' and valid_id(m.get('id'))
                and all(type(m.get(k)) is int and 0<=m[k]<=99 for k in ('score_home','score_away'))]
        print('Gap index matched final',i,len(matches),len(finals))
    rows=[]
    for mid in ids:
        data=b.get('matches/'+mid+'/stats')['data']
        rows.append([mid,stamp(datetime.now(UTC)),*normalized(data,mid)])
    send(rows,201)
    print('Full pairs xG shots target',*[sum(r[i] is not None for r in rows) for i in (2,4,6)])


if __name__=='__main__':
    b=Budget()
    b.ceiling=9
    b.remaining=14857
    try:
        if (os.getenv('GITHUB_REPOSITORY'),os.getenv('GITHUB_REF'),os.getenv('GITHUB_RUN_ATTEMPT'))!=(
            'cemeldemir/football-goal-analytics','refs/heads/sprint1/sample-fix-1212','1'):
            raise ValueError
        study(b)
    except Exception as e:
        import traceback
        lines=[f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__]
        print('Stage lines',lines)
        raise SystemExit('Stopped '+type(e).__name__) from None
    finally:
        print('Calls and last validated balance',b.calls,b.remaining)
