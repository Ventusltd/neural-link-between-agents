// SHELL-2 probe: list PILOT.cartridges() (id, title, stopped) on a theme after N frames, optionally after a fly-down.
// node carts_probe.mjs <theme dir> [frames]
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const theme = path.resolve(process.argv[2]); const frames = +(process.argv[3] || 300);
const HL = path.join(theme, 'headless');
const { openPage } = await import(pathToFileURL(path.join(HL, 'pilot-headless.mjs')).href);
const page = openPage({ theme, url: '?offline=1' });
page.until(() => PILOT.debug().ready, { what: 'core ready' });
page.frames(frames);
const c = page.eval(() => PILOT.cartridges ? PILOT.cartridges() : null);
const lod = page.eval(() => [PILOT.debug().lod, PILOT.camLL ? PILOT.camLL() : null]);
console.log(JSON.stringify({ lod, n: c && c.length, stopped: c && c.filter(x => x.stopped), titles: c && c.map(x => x.id + '=' + x.title) }));
