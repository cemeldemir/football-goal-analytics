"""Read a transient public results page and private JSON via stdin. Output counts only."""
import collections, datetime, html, re, json, sys
from zoneinfo import ZoneInfo


def official(page):
    for tr in re.findall(r'<tr class="schedule__match schedule__match--played.*?</tr>',page,re.S):
        source=re.search(r'kamp\?id=(\d+)',tr).group(1)
        text=' '.join(html.unescape(re.sub('<[^>]*>',' ',tr)).split())
        r=re.match(r'#(\d+) (.+?) - (.+?) \((\d+)-(\d+)\) (\d+)-(\d+) (\d+\.\d+\. 2026 \d+:\d+)',text)
        if not r or (r[4],r[5]) != (r[6],r[7]):
            raise ValueError('invalid result')
        k=datetime.datetime.strptime(r[8],'%d.%m. %Y %H:%M').replace(tzinfo=ZoneInfo('Europe/Oslo'))
        yield source, int(r[1]),r[2],r[3],int(k.timestamp()),int(r[4]),int(r[5])


def audit(page,stored):
    games=list(official(page))
    assert len(games)==len({r[0] for r in games})==232
    assert len({(r[2],r[3]) for r in games})==232
    assert len(stored)==192
    # Infer identities only from repeated unique kickoff, score and orientation evidence.
    db=collections.defaultdict(list)
    for r in stored:
        db[(r['k'],r['x'],r['y'])].append((r['h'],r['a']))
    freqs=collections.Counter(r[4:] for r in games)
    links=collections.defaultdict(collections.Counter)
    for _,_,h,a,*key in games:
        cand=db[tuple(key)]
        if len(cand)==freqs[tuple(key)]==1:
            for club,tid in zip((h,a),cand[0]):
                links[club][tid]+=1
    print('inferred',len(links),'minimum anchors',min(max(c.values()) for c in links.values()),'contradictions',sum(len(c)>1 for c in links.values()))
    assert len(links)==16 and all(len(v)==1 and sum(v.values())>=3 for v in links.values())
    mapping={k:next(iter(v)) for k,v in links.items()}
    assert len(set(mapping.values()))==16
    pairs={(r['h'],r['a']):(r['k'],r['x'],r['y']) for r in stored}
    assert len(pairs)==len(stored)
    missing=[]; diffs=collections.Counter(); offsets=collections.Counter()
    for source,rd,h,a,k,x,y in games:
        key=(mapping[h],mapping[a])
        if key not in pairs:
            missing.append((source,rd,h,a,k,x,y))
            continue
        ts,hg,ag=pairs.pop(key)
        if ts!=k: offsets[ts-k]+=1
        diffs['kickoff']+=int(ts!=k)
        diffs['score']+=int((hg,ag)!=(x,y))
    print('unmatched DB',len(pairs),'differences',dict(diffs),'official only',len(missing))
    assert not pairs and len(missing)==40
    print('missing months',dict(collections.Counter(datetime.datetime.fromtimestamp(r[4],datetime.timezone.utc).month for r in missing)))
    print('rounds',dict(sorted(collections.Counter(r[1] for r in missing).items())))
    print('provider minus official seconds',dict(offsets))
    assert not diffs['score']
    assert all(h!=a and 1<=rd<=29 and 0<=x<=99 and 0<=y<=99 and
               datetime.datetime.fromtimestamp(k,datetime.timezone.utc).month in (7,8)
               for _,rd,h,a,k,x,y in missing)
    assert len({(k,t) for _,_,h,a,k,_,_ in missing for t in (h,a)})==80
    import hashlib
    fingerprint=hashlib.sha256('\n'.join(sorted(r[0] for r in missing)).encode()).hexdigest()
    print('official-only set digest',fingerprint)


if __name__=='__main__':
    try:
        audit(open(sys.argv[1]).read(),json.loads(sys.stdin.readline()))
    except Exception as exc:
        raise SystemExit(type(exc).__name__) from None
