"""Offline browser regression for the private distribution. No web server, screenshots or data output."""
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

def run():
    root=Path(sys.argv[1]).resolve()
    rows=json.loads((root/'results.js').read_text().split('const snapshot = ')[1].splitlines()[0])
    leagues=json.loads((root/'counts.js').read_text().partition('=')[2].strip().rstrip(';'))
    calendar=json.loads((root/'app.js').read_text().split('const scheduleDays = ')[1].splitlines()[0])
    assert len(rows)==191 and len(leagues)==20
    with sync_playwright() as pl:
        browser=pl.chromium.launch(executable_path='/usr/bin/chromium')
        for width in [390,1440]:
            page=browser.new_page(viewport={'width':width,'height':950})
            errors=[]
            page.on('pageerror',lambda _: errors.append(1))
            def intercept(route):
                path=route.request.url.replace('http://127.0.0.1:8844/','')
                if path in {'index.html','app.js','results.js','counts.js','style.css'}:
                    route.fulfill(path=root/path)
                else:
                    route.abort()
            page.route('**/*',intercept)
            page.goto('http://127.0.0.1:8844/index.html')
            page.set_default_timeout(3000)
            def fit():
                assert page.evaluate("""document.documentElement.scrollWidth<=innerWidth &&
                  [...document.querySelectorAll('.fixture,.teams,.tag,nav button,.stat')].every(
                    e=>e.scrollWidth<=e.clientWidth+1)""")
            def check(expected):
                fit()
                assert page.locator('.hero strong').inner_text()==str(len(expected))
                assert page.locator('#results p').count()
                assert page.locator('.fixture').evaluate_all("""nodes=>nodes.map(n=>[
                   n.querySelector('small').textContent,...[...n.querySelectorAll('.teams span')].map(s=>s.textContent),
                   n.querySelector('strong').textContent,n.querySelector('.tag').textContent])""")==[
                    [leagues[i]['name'],h,a,f'{x} – {y}','KG VAR' if x and y else 'KG YOK']
                    for _,i,h,a,x,y in expected]
                yes=sum(min(r[-2:])>0 for r in expected)
                assert page.locator('aside .stat strong').all_text_contents()==[str(yes),str(len(expected)-yes)]
            for day in range(11,4,-1):
                if day<11:
                    page.get_by_label('Previous day').press('Enter')
                expected=[r for r in rows if r[0]==f'2026-12-{day:02d}']
                check(expected)
                for i in range(20):
                    page.locator('select').select_option(str(i))
                    check([r for r in expected if r[1]==i])
                page.locator('select').select_option('-1')
            assert page.get_by_label('Previous day').is_disabled()
            page.get_by_label('Next day').click()
            page.get_by_label('11 December').click()
            assert page.get_by_label('Next day').is_disabled()
            page.get_by_role('button',name='Upcoming',exact=True).press('Enter')
            for d in range(12,20):
                page.get_by_label(f'{d} December').click()
                feed=calendar.get(f'2026-12-{d}')
                if feed:
                    assert sum(row[4] for row in feed['rows'])==feed['inserted']
                    if feed['rows']:
                        page.locator('summary').first.press('Enter')
                        assert page.locator('details[open] .formline').count()==4
                        for index,(n,gf,ga,kg) in enumerate(feed['rows'][0][5]):
                            value=page.locator('details[open] .formline').nth(index).inner_text()
                            assert (f'{kg}/{n}' in value and f'{gf} for / {ga} against' in value) if n else 'No recorded' in value
                        fit()
                    from datetime import datetime
                    from zoneinfo import ZoneInfo
                    assert feed['observed'] in page.inner_text('main')
                    for league in range(-1,20):
                        page.locator('select').select_option(str(league))
                        expected=[]
                        for stamp,i,h,a,raw,form in feed['rows']:
                            if league not in (-1,i):
                                continue
                            local=datetime.fromisoformat(stamp.replace('Z','+00:00')).astimezone(ZoneInfo('Europe/Istanbul'))
                            expected.append([leagues[i]['name']+' · '+local.strftime('%-d %b, %H:%M TSİ'),h,'vs',a])
                        assert page.locator('.fixture').evaluate_all('nodes=>nodes.map(n=>[...n.querySelectorAll("small,span")].map(s=>s.textContent))')==expected
                        assert not page.locator('.fixture strong,.fixture .tag').count()
                        assert page.locator('.hero h2').inner_text()==f'{len(expected)} upcoming'
                        fit()
                    page.locator('select').select_option('-1')
                else:
                    assert 'Schedule unverified' in page.inner_text('main')
                    assert page.locator('.fixture').count()==0
                    fit()
            assert page.evaluate("timeInTurkey('2026-12-12T21:30:00Z')").startswith('13 Dec, 00:30')
            page.locator('select').select_option('1')
            page.get_by_role('button',name='Results',exact=True).click()
            check([r for r in rows if r[0]=='2026-12-11' and r[1]==1])
            page.locator('#health').click()
            assert '191 finished' in page.inner_text('main')
            for value in ('146 / 9,188','145 / 146','0 / 146','100 / 100','292 team records'):
                assert value in page.inner_text('main')
            fit()
            page.get_by_text('League Explorer',exact=True).click()
            assert page.locator('article').count()==20
            fit()
            page.locator('select').select_option('Germany')
            assert page.locator('article').count()==2
            page.locator('input').fill('2.')
            assert page.locator('article').count()==1
            page.get_by_text('Model Lab',exact=True).press('Enter')
            assert page.locator('.tag').count()==5
            fit()
            assert not errors
            print('PASS',width,'191 rows, 147 selections',flush=True)
            page.close()
        browser.close()

if __name__=='__main__':
    try:
        run()
    except Exception as exc:
        import traceback
        print(type(exc).__name__,[f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename==__file__])
        sys.exit(1)
