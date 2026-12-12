"""Only an owner-initiated, SHA-pinned Actions run can submit this week."""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from urllib.parse import urlsplit, quote, urlencode
from discovery import Client, TARGETS, pages, resolve, valid_id
from results import normalize

URL = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-week'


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


def collect(get):
    catalog = pages(get, 'leagues', 'leagues')
    leagues, games = [], {}
    for i, target in enumerate(TARGETS):
        league = resolve(catalog, target)
        lid = league['id']
        season = '2026' if i == 15 else '2026/2027'
        leagues.append([lid, league['country_code'].upper(), league['name'], season])
        path = f'leagues/{lid}/matches?' + urlencode(dict(season=season,status='played'))
        for row in pages(get, path, 'matches', (lid,season)):
            result = normalize(row, i)
            if result is None:
                continue
            mid = row['id']
            kickoff = datetime.fromisoformat(row['time_utc'].replace('Z','+00:00')).astimezone(timezone.utc)
            teams = [[row[k]['id'],row[k]['name'].strip()] for k in ('home_team','away_team')]
            if not all(valid_id(t[0]) for t in teams) or teams[0][0]==teams[1][0]:
                raise ValueError
            game = [mid,i,kickoff.strftime('%Y-%m-%dT%H:%M:%SZ'),*teams,*result[-2:],'finished']
            if games.setdefault(mid,game)!=game:
                raise ValueError
    if len({l[0] for l in leagues})!=20 or len(games)!=191:
        raise ValueError
    last = sum(g[2].startswith('2026-12-11') for g in games.values())
    print('Verified',len(leagues),len(games),last)
    if last != 19:
        raise ValueError
    return dict(observed=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                leagues=leagues, games=list(games.values()))


if __name__=='__main__':
    try:
        if (os.environ['GITHUB_REPOSITORY'],os.environ['GITHUB_REF'],os.environ['GITHUB_EVENT_NAME'],
            os.environ['GITHUB_ACTOR'],os.environ['GITHUB_RUN_ATTEMPT']) != (
            'cemeldemir/football-goal-analytics','refs/heads/sprint1/initial-week-v2','push','cemeldemir','1'):
            raise ValueError
        if sys.argv[1:] == ['--preflight']:
            send({},204)
        elif sys.argv[1:] == ['--submit']:
            doc = collect(Client(21).get)
            del os.environ['PITCH_API_KEY']
            send(doc,201)
        else:
            raise ValueError
    except Exception:
        raise SystemExit('Stopped without publishing request details') from None
