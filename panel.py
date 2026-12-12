import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlsplit, quote, urlencode
from discovery import valid_id, numeric
from cells import Budget, UTC, stamp


URL = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-panel'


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
    result = json.loads(reply.read(32000)) if code==200 else None
    api.close()
    print('Endpoint status',code)
    if code != expected:
        raise ValueError
    return result


from strata import classify

MANIFEST = '08316dc83e7e5e8f353d15ac5b3dece56171bca5ca810c2a9a49c25b732ee4c8'

def study(b):
    scope=send({},200)
    if len(scope)!=100 or any(len(r)!=3 or not all(map(valid_id,r)) or r[1]==r[2] for r in scope):
        raise ValueError
    ids=[r[0] for r in scope]
    if len(set(ids))!=100 or hashlib.sha256(','.join(ids).encode()).hexdigest()!=MANIFEST:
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
    b.ceiling=100
    b.remaining=14808
    try:
        if (os.getenv('GITHUB_REPOSITORY'),os.getenv('GITHUB_REF'),os.getenv('GITHUB_RUN_ATTEMPT'))!=(
            'cemeldemir/football-goal-analytics','refs/heads/sprint1/panel-1212','1'):
            raise ValueError
        study(b)
    except Exception as e:
        import traceback
        print('Stage lines',[f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__])
        raise SystemExit('Stopped '+type(e).__name__) from None
    finally:
        print('Calls and last validated balance',b.calls,b.remaining)
