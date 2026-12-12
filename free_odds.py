"""Offline contracts only. No credentials, HTTP transport, persistence or prices in reports."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import re


def utc(t):
    if isinstance(t, str):
        t = datetime.fromisoformat(t.replace('Z', '+00:00'))
    if not isinstance(t, datetime) or t.utcoffset() is None:
        raise ValueError('timezone required')
    return t.astimezone(timezone.utc)


@dataclass(frozen=True)
class Limits:
    calls: int
    credits: int
    reserve: int
    gap: int


# Local study limits, not account entitlements. No scheduled jobs.
LIMITS = {'dino': Limits(5, 20, 500, 10),
          'odds_api': Limits(6, 4, 100, 10),
          'propline': Limits(5, 5, 250, 10)}


class Budget:
    """One verified allowance window. Stop permanently if reconciliation fails."""
    def __init__(self, source, left, expires):
        self.cap = LIMITS[source]
        if type(left) is not int or left < self.cap.reserve:
            raise ValueError('balance')
        self.left, self.expires = left, utc(expires)
        self.calls = self.spent = 0
        self.last = self.pending = None
        self.stopped = False

    def reserve(self, now, worst):
        now = utc(now)
        if (self.stopped or self.pending is not None or self.calls >= self.cap.calls
                or type(worst) is not int or worst < 0 or now+timedelta(minutes=1) >= self.expires
                or self.left-worst < self.cap.reserve or self.spent+worst > self.cap.credits
                or (self.last and (now-self.last).total_seconds() < self.cap.gap)):
            self.stopped = True
            raise ValueError('budget')
        self.calls += 1
        self.last, self.pending = now, worst

    def reconcile(self, status, cost, remaining, *, errors=False):
        if (self.stopped or self.pending is None or status != 200 or errors
                or type(cost) is not int or type(remaining) is not int
                or not 0 <= cost <= self.pending or self.left-cost != remaining):
            self.stopped = True
            raise ValueError('provider stop')
        self.left, self.pending = remaining, None
        self.spent += cost


@dataclass(frozen=True)
class Fixture:
    key: str
    league: str
    home: str
    away: str
    kickoff: datetime


@dataclass(frozen=True)
class Quote:
    source: str
    event: str
    fixture: Fixture
    bookmaker: str
    updated: datetime
    captured: datetime
    yes: Decimal
    no: Decimal


def dino_request(league, start, end, cursor=None):
    if not re.fullmatch('[a-z0-9-]+',league) or not timedelta(0)<utc(end)-utc(start)<=timedelta(days=1):
        raise ValueError('scope')
    query = dict(league=league, markets='both_teams_to_score', status='scheduled',
                 period='game', limit=5, start_after=utc(start).isoformat(), start_before=utc(end).isoformat())
    if cursor:
        query['cursor'] = cursor
    return '/v2/odds', query


def dino_quotes(page, crosswalk, captured):
    """Require a reviewed provider-event crosswalk, including oriented participant IDs."""
    capture = utc(captured)
    as_of = utc(page['as_of'])
    if as_of > capture or page.get('error') or page.get('errors'):
        raise ValueError('snapshot')
    for event in page['events']:
        eid = event['id']
        if eid not in crosswalk:
            continue
        league, home, away, fixture = crosswalk[eid]
        if (event['kind'] != 'game' or event['sport'] != 'soccer'
                or event['status'] != 'scheduled' or event.get('live') is not False
                or not home or not away or home == away
                or (event['league'],(event.get('home') or {}).get('id'),(event.get('away') or {}).get('id'))
                != (league,home,away) or utc(event['start_time']) != utc(fixture.kickoff)):
            continue
        for book in event.get('books',[]):
            for market in book['markets']:
                if (market['key'] != 'both_teams_to_score' or market['period'] != 'game'
                        or market['paused'] is not False or market['main'] is not True
                        or market['line'] is not None or not market.get('updated_at')):
                    continue
                outcomes = market['outcomes']
                if (len(outcomes)!=2 or {x['name'] for x in outcomes}!={'Yes','No'}
                    or any('result' in x or not isinstance(x.get('price'),str)
                           or not re.fullmatch(r'[0-9]+\.\d{3}',x['price']) for x in outcomes)):
                    continue
                prices = {x['name']:Decimal(x['price']) for x in outcomes}
                updated = utc(market['updated_at'])
                if updated <= as_of and min(prices.values())>1 and capture<utc(fixture.kickoff):
                    yield Quote('dino',eid,fixture,book['key'],updated,capture,prices['Yes'],prices['No'])


def coverage(fixtures, quotes, cutoff, complete, freshness=timedelta(minutes=30)):
    """One provider, one capture window. Denominator is frozen before provider matching."""
    cutoff=utc(cutoff)
    pool={f.key:f for f in fixtures}
    if len(pool)!=len(fixtures) or any(f.home==f.away or utc(f.kickoff)<=cutoff for f in fixtures):
        raise ValueError('unfrozen scope')
    sources=set()
    records=defaultdict(set)
    events=defaultdict(set)
    reverse=defaultdict(set)
    for q in quotes:
        sources.add(q.source)
        if (pool.get(q.fixture.key)!=q.fixture or not q.bookmaker or not q.event
                or not utc(q.updated)<=utc(q.captured)<=cutoff or utc(q.captured)>=utc(q.fixture.kickoff)
                or cutoff-utc(q.updated)>freshness or not all(
                    v.is_finite() and v>1 for v in (q.yes,q.no))):
            continue
        events[q.fixture.key].add(q.event)
        reverse[q.event].add(q.fixture.key)
        records[q.fixture.key,q.bookmaker].add((q.yes,q.no,q.updated,q.captured))
    if len(sources)>1:
        raise ValueError('separate providers')
    matched={k for (k,_),v in records.items() if len(v)==1 and len(events[k])==1
             and len(reverse[next(iter(events[k]))])==1}
    return dict(eligible=len(pool),paired=len(matched),eligible_leagues=len({f.league for f in fixtures}),
                paired_leagues=len({pool[k].league for k in matched}),complete=bool(complete),
                rate=len(matched)/len(pool) if complete and pool else None,
                by_league={l:(sum(pool[k].league==l for k in matched),n)
                           for l,n in sorted(Counter(f.league for f in fixtures).items())})


def dino_headers(budget, status, headers, *, errors=False):
    """Offline validation after a reserved request. Never substitute cached credits."""
    if budget.cap != LIMITS['dino']:
        raise ValueError('wrong source')
    try:
        def count(field):
            value=headers.get(field)
            if not isinstance(value,str) or not re.fullmatch('[0-9]{1,10}',value):
                raise ValueError('header')
            return int(value)
        remaining=count('x-requests-remaining')
        used=count('x-requests-used')
        cost=count('x-requests-last')
        rate=count('x-ratelimit-limit')
        minute=count('x-ratelimit-remaining')
        if remaining+used!=2500 or rate!=100 or not 0<minute<=rate:
            raise ValueError('unverified plan or minute reserve')
        budget.reconcile(status,cost,remaining,errors=errors)
    except ValueError:
        budget.stopped=True
        raise
