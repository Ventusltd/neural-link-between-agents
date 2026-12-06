import sys, json
sys.argv=[sys.argv[0], sys.argv[1], '/dev/null']
exec(open('/tmp/vk/hwy/FLYHERE/repro.py').read().split('\ndef main')[0])
url, srv, tmp = serve()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH)
    ctx = b.new_context(viewport={'width': 1366, 'height': 768})
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
    page = ctx.new_page(); page.goto(url)
    page.wait_for_function('window.PILOT && PILOT.debug().ready && !PILOT.debug().flight', timeout=30000)
    page.wait_for_timeout(300)
    print(page.evaluate('''(async () => {
      const ev = []; PILOT.on('steer:cancel', d => ev.push('steer:cancel ' + JSON.stringify(d)));
      PILOT.steer(() => ({ hdg: 200, speed: 300, agl: 400 }));      // stands in for SatNav follow
      await new Promise(r => setTimeout(r, 600));
      const c = PILOT.camLL(), t = { lat: c.lat + 0.03, lon: c.lon };
      const pr = PILOT.goto.go({ lat: t.lat, lon: t.lon, label: 'Picked on map', provider: 'overview map pick' });
      await pr; const a = PILOT.camLL(); await new Promise(r => setTimeout(r, 2500)); const b = PILOT.camLL();
      return { ev, arrive: [a.lat, a.lon, a.hdg], after2_5s: [b.lat, b.lon, b.hdg, b.speed], drift_m: PILOT.dist(a.lat, a.lon, b.lat, b.lon) }; })()'''))
    # near-target standoff: tap point 300 m ahead
    print(page.evaluate('''(async () => {
      const c = PILOT.camLL(); const R = 6378137, d = 300, br = c.hdg * Math.PI / 180;
      const t = { lat: c.lat + d * Math.cos(br) / R * 180 / Math.PI, lon: c.lon + d * Math.sin(br) / (R * Math.cos(c.lat * Math.PI / 180)) * 180 / Math.PI };
      await PILOT.goto.go({ lat: t.lat, lon: t.lon, label: 'Tapped point', provider: 'tap on the ground' });
      const a = PILOT.camLL(); return { before_to_target: PILOT.dist(c.lat, c.lon, t.lat, t.lon), after_to_target: PILOT.dist(a.lat, a.lon, t.lat, t.lon), moved_toward: PILOT.dist(c.lat, c.lon, t.lat, t.lon) - PILOT.dist(a.lat, a.lon, t.lat, t.lon) }; })()'''))
    ctx.close(); b.close()
srv.shutdown()
