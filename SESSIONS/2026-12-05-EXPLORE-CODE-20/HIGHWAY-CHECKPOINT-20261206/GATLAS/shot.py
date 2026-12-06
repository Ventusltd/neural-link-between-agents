import sys, importlib.util
spec = importlib.util.spec_from_file_location('t', '/tmp/vk/hwy/GATLAS/wt/tools/gridnav/gridnav-browser.py'); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
from playwright.sync_api import sync_playwright
srv, origin = t.serve()
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True); t.routes(ctx, origin)
    pg = ctx.new_page(); t.boot(pg, origin + 'atlas/v/202612061500/')
    pg.evaluate("() => window.gridatlas.navigate('sub:sundon-substation-400', {speed:'hyper'})"); pg.wait_for_timeout(2500)
    pg.click('#gridnav-toggle'); pg.wait_for_timeout(500); pg.screenshot(path='/tmp/vk/hwy/GATLAS/shot-390.png'); b.close()
srv.shutdown()
