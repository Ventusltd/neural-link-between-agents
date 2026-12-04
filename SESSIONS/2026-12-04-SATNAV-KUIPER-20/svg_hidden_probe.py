"""CC-001: isolate SVG hidden property from HTML hidden attribute."""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox'])
    page = browser.new_page()
    page.set_content('''<style>#arrow[hidden]{display:none!important} #arrow{width:46px;height:46px}</style><svg id="arrow" viewBox="0 0 48 48" hidden><path d="M24 3 43 43 24 33 5 43Z"/></svg>''')
    arrow = page.locator('#arrow')
    assert not arrow.is_visible()
    original = arrow.evaluate('el => {el.hidden=false;return {property:el.hidden,attribute:el.hasAttribute("hidden"),display:getComputedStyle(el).display}}')
    assert original == {'property': False, 'attribute': True, 'display': 'none'}, original
    assert not arrow.is_visible()
    arrow.evaluate('el => el.toggleAttribute("hidden", false)')
    assert arrow.is_visible()
    arrow.evaluate('el => el.toggleAttribute("hidden", true)')
    assert not arrow.is_visible()
    print('Chromium: 5 assertions passed; original='+str(original))
    browser.close()
