// TF4: the walk's eye height by look pitch, from MapLibre 4.7.1's own camera formula (Transform.getCameraPosition:
// altitude = cos(pitch) * cameraToCenterDistance / pixelPerMeter + elevation), applied to what walk-fps.js asks of jumpTo.
import { openWalk } from './walkharness.mjs';
const file = process.argv[2];
for (const h of [844, 932, 390]) {
  const row = [];
  for (const pitch of [55, 60, 62, 65, 70, 82, 85]) {
    const p = openWalk({ file, fps: '60', h, w: h === 390 ? 844 : 390, ground: () => 50 });
    p.W().enter(); p.W().set({ pitch }); p.run(500);
    const j = p.jumps[p.jumps.length - 1], c2c = 1.5 * h, lat = j.center[1];
    const mpp = 40075016.686 * Math.cos(lat * Math.PI / 180) / (512 * Math.pow(2, j.zoom));
    const z = Math.min(24, j.zoom), mpp2 = 40075016.686 * Math.cos(lat * Math.PI / 180) / (512 * Math.pow(2, z));
    const alt = Math.cos(j.pitch * Math.PI / 180) * c2c * mpp2 + 50;
    row.push(`${pitch} deg asked: ${Math.abs(j.pitch - pitch) > 0.01 ? 'looks at ' + j.pitch.toFixed(1) + ' deg, ' : ''}eye ${(alt - 50).toFixed(2)} m${j.zoom >= 24 ? ' (zoom held at 24)' : ''}`);
  }
  console.log(`screen height ${h} px: ` + row.join('; '));
}
