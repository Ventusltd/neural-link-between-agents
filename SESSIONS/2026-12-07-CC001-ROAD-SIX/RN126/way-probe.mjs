// Run from work/ in the patched GridAtlas checkout, with preview server on 8873.
import {chromium,webkit} from 'playwright';
import assert from 'node:assert/strict';
const osm='1426439081';
const points=[[-0.12205148749277743,51.50779919539592],[-0.1219735895159035,51.507775324393265],[-0.1219163874927448,51.50775779539589]];
for(const engine of [chromium,webkit]){
 const browser=await engine.launch(engine===chromium?{args:['--enable-unsafe-swiftshader']}:{});
 try{
  const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  await page.addInitScript(()=>Object.defineProperty(navigator,'geolocation',{value:{watchPosition(fn){window.send=fn;return 1;},clearWatch(){}}}));
  await page.goto('http://127.0.0.1:8873/atlas/v/satnav-rn126-moving/',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelector('#satnav-compact')?.satnavMotion&&document.querySelector('#satnav-compact').satnavSurvey.getMap()?.getLayer('l-national_roads'));
  await page.evaluate(at=>{
   window.m=document.querySelector('#satnav-compact').satnavSurvey.getMap();
   document.querySelector('#satnav-location').click();
   window.send({timestamp:Date.now(),coords:{longitude:at[0],latitude:at[1],speed:0,accuracy:2}});
   document.querySelector('#scada-ui-container input[data-layer-id="national_roads"]').click();
   m.jumpTo({center:at,zoom:18});
  },points[1]);
  await page.waitForFunction(()=>window.__RN126_ROADS__?.phase==='ready',null,{timeout:60000});
  for(const side of [0,2]){
   await page.waitForTimeout(1000);
   const hit=await page.evaluate(({osm,points,side})=>{
    const point=points[side].map((x,i)=>(x+points[1][i])/2),p=m.project(point);
    const r=m.getCanvas().getBoundingClientRect();
    for(const i of [0,1,-1,2,-2])for(const j of [0,1,-1,2,-2]){
     const x=Math.round(p.x+i),y=Math.round(p.y+j);
     const f=m.queryRenderedFeatures([x,y],{layers:['l-national_roads']})[0];
     if(String(f?.properties.osm_id)===osm)return {x:x+r.left,y:y+r.top,point};
    }
   },{osm,points,side});
   assert.ok(hit,'crossing geometry absent on side '+side);
   await page.touchscreen.tap(hit.x,hit.y);
   await page.waitForTimeout(500);
   console.log(engine.name(),side,await page.locator('.maplibregl-popup-content').allTextContents());
   await page.waitForFunction(id=>[...document.querySelectorAll('.maplibregl-popup-content')].some(p=>p.textContent.includes('OSM way '+id)),osm,{timeout:4000});
   await page.screenshot({path:'work/rn126-moving/'+engine.name()+'-seam-'+side+'.png'});
   await page.locator('.maplibregl-popup :is(button.close,button.maplibregl-popup-close-button):visible').click();
   await page.waitForSelector('.maplibregl-popup-content',{state:'detached'});
   console.log(engine.name(),osm,side,hit.point,'card PASS');
  }
 }catch(e){console.error(engine.name(),e.message);process.exitCode=1;}
 finally{await browser.close();}
}
