import sys, time; sys.path.insert(0, '/tmp/vk/review2/T1/bin')
from drv import *
from playwright.sync_api import sync_playwright
srv, tmp, url = serve()
with sync_playwright() as p:
    b, c, pg, errs = phone(p)
    t = time.time(); pg.goto(url, wait_until='load'); print('load s', round(time.time() - t, 1))
    pg.wait_for_timeout(1500); shot(pg, '01-open-1.5s'); show(pg, 'open 1.5s')
    pg.wait_for_timeout(8000); shot(pg, '02-open-10s')
    print('hash', pg.evaluate('location.hash'), 'PILOT keys', pg.evaluate('Object.keys(window.PILOT||{}).join(" ")'))
    print('body text:', pg.evaluate('document.body.innerText').replace('\n', ' | ')[:900])
    for cat in ['go', 'view', 'subs', 'grid', 'more']:
        try:
            pg.locator('#p-cat-' + cat).tap(timeout=3000); pg.wait_for_timeout(900); shot(pg, '03-cat-' + cat); show(pg, 'cat ' + cat)
            print('  text:', pg.evaluate("(document.querySelector('#p-sheet')||document.body).innerText").replace('\n', ' | ')[:700])
            pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        except Exception as e: print('CAT FAIL', cat, str(e)[:200])
    print('ERRS'); [print(' ', e) for e in errs[:40]]
    print('NET'); [print(' ', n) for n in NETLOG if 'tile' not in n[0] and 'arcgis' not in n[0]][:60]
    print('net total', len(NETLOG))
    b.close()
srv.shutdown()
