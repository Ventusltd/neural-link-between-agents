import sys, json
sys.argv=[sys.argv[0], sys.argv[1], '/dev/null']
exec(open('/tmp/vk/hwy/FLYHERE/repro.py').read().split('\ndef main')[0])
url, srv, tmp = serve()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH)
    for (w,h,touch) in [(390,844,True),(1366,768,False)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
        page = ctx.new_page(); page.goto(url)
        page.wait_for_function('window.PILOT && PILOT.debug().ready && !PILOT.debug().flight', timeout=30000)
        page.wait_for_timeout(300)
        page.evaluate("PILOT._tap(innerWidth/2, innerHeight*0.62)")
        page.wait_for_timeout(200)
        print(w, json.dumps(page.evaluate('''(() => { const b = document.querySelector('.p-goto-chip .p-goto-fly'); const r = b.getBoundingClientRect();
          const x = r.left + r.width/2, y = r.top + r.height/2, t = document.elementFromPoint(x, y);
          const slot = document.getElementById('p-hud-bottom'); const cs = getComputedStyle(slot);
          const st = [...document.querySelectorAll('#p-bl, #card, #p-sheet-dock, .p-hud-bottom')].map(e => [e.id||e.className, JSON.stringify(e.getBoundingClientRect()), getComputedStyle(e).zIndex, getComputedStyle(e).pointerEvents]);
          return { btn: [x, y, r.width, r.height], hit: t && (t.id || t.className || t.tagName), slot: [cs.bottom, cs.zIndex, cs.display, cs.visibility], st }; })()'''), indent=0))
        ctx.close()
    b.close()
srv.shutdown()
