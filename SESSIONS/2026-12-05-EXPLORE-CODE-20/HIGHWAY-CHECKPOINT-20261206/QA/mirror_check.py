import os, sys, json
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('t', '/tmp/vk/hwy/QA/test_highway_rules.py'); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
from playwright.sync_api import sync_playwright
gen = t._serve(); url = next(gen)
with sync_playwright() as p:
    b = t.launch(p); v = t.new_view(b, url, 1366, 768); t.open_page(v)
    v.pg.evaluate(t.PROBE)
    v.pg.evaluate("() => PILOT.flyTo(51.5079,-0.099,{instant:true})"); v.pg.wait_for_timeout(5000)
    snap = v.pg.evaluate(t.LAYERS, 1500)
    print([(l['id'], l['ops']) for l in snap['layers'] if l['visible']])
    b.close()
