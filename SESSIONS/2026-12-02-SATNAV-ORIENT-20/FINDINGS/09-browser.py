from pathlib import Path
from playwright.sync_api import sync_playwright
import json, math
root=Path(__file__).parent
counts={}
def check(group, ok):
    assert ok, group
    counts[group]=counts.get(group,0)+1
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(320,568),(390,844),(844,390),(1280,720)]:
      page=browser.new_page(viewport={'width':w,'height':h})
      page.set_content((root/'09-arrow.html').read_text())
      for safe in [0,24]:
        page.evaluate('(s)=>{for(const k of ["top","left","right","bottom"])document.documentElement.style.setProperty("--safe-"+k,s+"px")}',safe)
        box=page.locator('.dock').bounding_box(); b=page.locator('#toggle').bounding_box()
        check('geometry',box['x']>=safe+7 and box['y']>=safe+7)
        check('geometry',box['x']+box['width']<=w-safe-7 and box['y']+box['height']<=h-safe-7)
        check('geometry',b['width']>=44 and b['height']>=44)
        check('geometry',page.evaluate('document.documentElement.scrollWidth===innerWidth'))
      for angle in range(-180,180):
        label=['ahead','right','behind','left'][((angle+45)%360)//90]
        page.evaluate('(s)=>render(s)',dict(angle=angle,label=label,ambiguity=False,reason=None,distance=123,distanceValid=True))
        check('angle',page.locator('#arrow').is_visible())
        check('angle',page.locator('#arrow').evaluate('(e)=>e.style.transform')==f'rotate({angle}deg)')
        check('angle',page.locator('#instruction').inner_text()==dict(ahead='Straight ahead',right='Turn right',behind='Behind you',left='Turn left')[label])
      valid=dict(angle=90,label='right',ambiguity=False,reason=None,distance=123,distanceValid=True)
      for change in [dict(reason='age'),dict(reason='quality'),dict(reason='denied'),dict(reason='stopped'),dict(reason='target'),dict(reason='reference-or-state'),dict(ambiguity=True),dict(angle=None),dict(angle=180),dict(label='invalid'),dict(distanceValid=False),dict(distance=0,reason='coincident')]:
        page.evaluate('(s)=>render(s)',valid|change)
        check('unavailable',not page.locator('#arrow').is_visible())
        check('unavailable',page.locator('#arrow').evaluate('(e)=>e.style.transform')=='')
        check('unavailable',page.locator('#instruction').inner_text()!='Turn right')
      page.evaluate('(s)=>render(s)',valid)
      check('distance',page.locator('#distance').inner_text()=='123 m straight line')
      page.evaluate('(s)=>render(s)',valid|dict(distance=1000000,reason='age'))
      check('distance',page.locator('#distance').inner_text()=='1000.00 km straight line')
      page.evaluate('(s)=>render(s)',valid)
      page.get_by_role('button',name='Show SatNav panel').click()
      check('panel',page.locator('#panel').is_visible() and page.locator('#arrow').is_visible())
      page.get_by_role('button',name='Hide SatNav panel').click()
      check('panel',not page.locator('#panel').is_visible() and page.locator('#arrow').is_visible())
      check('accessibility',page.get_by_role('status').inner_text()=='Turn right')
      check('accessibility',page.locator('#arrow').get_attribute('aria-hidden')=='true')
      check('accessibility',page.locator('#toggle').get_attribute('aria-expanded')=='false')
      check('accessibility',page.locator('#toggle').get_attribute('aria-controls')=='panel')
      page.keyboard.press('Tab'); page.keyboard.press('Shift+Tab')
      check('accessibility',page.locator('#toggle').evaluate('(e)=>e===document.activeElement'))
      if w==390: page.screenshot(path=str(root/'09-preview.png'))
      page.close()
    browser.close()
def lum(rgb):
    x=[v/255 for v in rgb];return sum(k*(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4) for k,v in zip([.2126,.7152,.0722],x))
ratio=(1.05)/(lum([16,24,32])+.05)
check('contrast',ratio>=4.5)
print(json.dumps(dict(assertions=sum(counts.values()),groups=counts,contrastRatio=ratio,viewports=4,safeAreaFixtures=8,engine='Chromium',limitations='synthetic background and safe-area overrides; no actual Safari, screen reader, or field test'),indent=2))
