// TF4: Drone View's core and a 1.7 m eye: what happens to a camera put 1.7 m above the ground?
import path from 'node:path'; import { pathToFileURL } from 'node:url';
const theme = path.resolve(process.argv[2]);
const { openPage } = await import(pathToFileURL('/tmp/vk/build/wt/TF4/tools/explore/theme/headless/pilot-headless.mjs').href);
const page = openPage({ theme, reducedMotion: false, url: '?offline=1' });
page.until(() => window.PILOT && PILOT.debug().ready, { what: 'ready' });
page.pose({ lat: 52.2, lon: -1.2, agl: 300, pitch: -0.1, frames: 30 }); page.eval(() => { PILOT.stop(); return 1; }); page.frames(5);
const a = page.eval(() => { const c = PILOT.camLL(); PILOT.cam.z = PILOT.cam.z - c.agl + 1.7; return PILOT.camLL().agl; });
page.frames(1); const b = page.eval(() => PILOT.camLL().agl); page.frames(30); const c = page.eval(() => PILOT.camLL().agl);
page.wait(() => PILOT.flyTo(52.21, -1.2, { alt: 1.7, instant: true }).then(() => true, () => true), { frames: 600 }); page.frames(2); const f = page.eval(() => PILOT.camLL().agl);
console.log(JSON.stringify({ set_to_m: +a.toFixed(2), after_1_frame_m: +b.toFixed(2), after_30_frames_m: +c.toFixed(2), flyTo_alt_1_7_lands_at_m: +f.toFixed(2) }));
