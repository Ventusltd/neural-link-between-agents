import sys, json
sys.argv=[sys.argv[0], sys.argv[1], '/dev/null']
exec(open('/tmp/vk/hwy/FLYHERE/repro.py').read().split('\ndef main')[0])
url, srv, tmp = serve()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH)
    for (w,h,touch) in [(390,844,True)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
        page = ctx.new_page(); page.goto(url)
        page.wait_for_function('window.PILOT && PILOT.debug().ready && !PILOT.debug().flight', timeout=30000)
        page.wait_for_timeout(300)
        print('vv', page.evaluate('[innerWidth, innerHeight, visualViewport.width, visualViewport.height, visualViewport.scale, document.documentElement.clientWidth]'))
        page.touchscreen.tap(195, 523)
        for i in range(12):
            print(page.evaluate('''(() => { const b = document.querySelector('.p-goto-chip .p-goto-fly'); if (!b) return null; const r = b.getBoundingClientRect();
              const x = r.left + r.width/2, y = r.top + r.height/2, t = document.elementFromPoint(x, y); return [Math.round(performance.now()), x, y, t && (t.className||t.tagName), document.getElementById('p-hud-bottom').style.bottom]; })()'''))
            page.wait_for_timeout(80)
        print(page.locator('.p-goto-chip .p-goto-fly').bounding_box())
        ctx.close()
    b.close()
srv.shutdown()
