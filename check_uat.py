"""Run with Playwright and Chromium, without credentials."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8844'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    for width in (390, 1440):
        page = browser.new_page(viewport=dict(width=width, height=950))
        errors = []
        page.on('pageerror', lambda exc: errors.append(exc))
        page.goto(url)
        def fit():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate("""[...document.querySelectorAll('nav button, .tag, h2, .brand')].every(e =>
              e.scrollWidth <= e.clientWidth+1 && e.offsetHeight < 2*parseFloat(getComputedStyle(e).lineHeight)+18)""")
        fit()
        assert page.locator('.hero strong').inner_text()=='18'
        assert "league totals only" in page.locator("#results").inner_text()
        assert page.locator(".fixture").count() == 0
        page.screenshot(path=f'../screen{width}.png')
        page.get_by_label("Previous day").press("Enter")
        assert page.locator('.hero strong').inner_text()=='0'
        page.get_by_label("Next day").click()
        page.locator('select').select_option('0')
        assert 'No finished' in page.inner_text('main')
        page.locator('#health').click()
        assert page.locator('.track').count()==5
        fit()
        page.get_by_text('League Explorer',exact=True).click()
        assert page.locator('article').count()==20
        fit()
        page.locator('select').select_option('Germany')
        assert page.locator('article').count()==2
        page.locator('input').fill('2.')
        assert page.locator('article').count()==1
        page.locator('input').fill('xyz')
        assert page.locator('article').count()==0
        page.get_by_text('Model Lab',exact=True).press('Enter')
        assert page.locator('.tag').count()==5
        fit()
        assert not errors
        print(width,'passed')
    browser.close()
