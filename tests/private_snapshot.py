"""Private build only. Read normalized DB projection from stdin, emit no match details."""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from discovery import TARGETS

def prepare(folder, rows):
    assert len(rows)==191 and len(set(r[0] for r in rows))==191
    clean=[]
    for _,date,country,name,home,away,a,b,kg in rows:
        indices=[i for i,(countries,names) in enumerate(TARGETS)
                 if country in countries.split() and name in names.split('|')]
        assert len(indices)==1
        assert date in {f'2026-12-{n:02d}' for n in range(5,12)}
        assert all(type(n) is int and 0<=n<=99 for n in (a,b))
        assert kg is (a>0 and b>0)
        assert home!=away and all(isinstance(t,str) and t and t.isprintable() for t in (home,away))
        clean.append([date,indices[0],home,away,a,b])
    assert sum(r[0]=='2026-12-11' for r in clean)==19
    assert sum(min(r[-2:])>0 for r in clean)==114
    assert len(set(r[1] for r in clean))==20
    assert len(set(map(tuple,clean)))==191
    p=folder/'results.js'
    data=p.read_text()
    assert data.count('const snapshot = []')==1
    p.write_text(data.replace('const snapshot = []','const snapshot = '+json.dumps(clean,ensure_ascii=True).replace('<',r'\u003c')))
    print('Validated',len(clean))

if __name__=='__main__':
    try:
        path=Path(sys.argv[1]).resolve()
        assert path.parent.parent.parent==Path('/tmp') and path.parent.name=='site' and path.name=='dist'
        assert path.parent.parent.name.startswith('fga-sprint.') and not sys.flags.optimize
        prepare(path,json.load(sys.stdin))
    except Exception:
        raise SystemExit('Projection rejected') from None
