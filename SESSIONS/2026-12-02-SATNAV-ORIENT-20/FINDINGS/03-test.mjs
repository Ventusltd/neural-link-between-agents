import assert from 'node:assert/strict';
// Frozen source extract from blob 4a72e94ee1fa07dc69650adafa25b6e3f9eddf2e
const radians = Math.PI / 180;
const normalise = degrees => (degrees % 360 + 360) % 360;

function formatDegrees(degrees) {
  return String(Math.round(normalise(degrees)) % 360).padStart(3, '0') + '°';
}

// Project the screen's top edge onto the horizontal plane using the W3C
// intrinsic Z-X'-Y'' rotation. A vertical top edge has no horizontal heading.
function deviceHeading(event, screenAngle = 0) {
  if (!Number.isFinite(screenAngle)) return null;
  const beta = (Number.isFinite(event.beta) ? event.beta : 0) * radians;
  const gamma = (Number.isFinite(event.gamma) ? event.gamma : 0) * radians;
  const angle = screenAngle * radians;
  const east = Math.cos(gamma) * Math.sin(angle);
  const north = Math.sin(beta) * Math.sin(gamma) * Math.sin(angle) + Math.cos(beta) * Math.cos(angle);
  if (Math.hypot(east, north) < 0.15) return null;
  const screenOffset = Math.atan2(east, north) / radians;

  if (typeof event.webkitCompassHeading === 'number') {
    const heading = event.webkitCompassHeading;
    const accuracy = event.webkitCompassAccuracy;
    if (!Number.isFinite(heading) || heading < 0 || heading > 360) return null;
    if (accuracy != null && (!Number.isFinite(accuracy) || accuracy < 0)) return null;
    // WebKit reports the magnetic bearing of the device's top in portrait.
    // The portrait edge points backwards if the phone is held upside down.
    const portraitOffset = Math.cos(beta) < 0 ? 180 : 0;
    return { degrees: normalise(heading + screenOffset - portraitOffset), reference: 'magnetic' };
  }
  if (!(event.absolute === true || event.type === 'deviceorientationabsolute')) return null;
  if (!Number.isFinite(event.alpha) || event.alpha < 0 || event.alpha > 360) return null;
  return { degrees: normalise(screenOffset - event.alpha), reference: 'sensor' };
}


let count=0, degenerate=0, maxError=0;
for(const alpha of [0,1,45,90,135,180,225,270,315,359]) for(const beta of [-170,-90,-60,-20,0,20,60,90,170]) for(const gamma of [-80,-45,0,45,80]) for(const angle of [0,90,180,270]) {
let x=Math.sin(angle*radians),y=Math.cos(angle*radians),z=0;
[x,z]=[x*Math.cos(gamma*radians)+z*Math.sin(gamma*radians),-x*Math.sin(gamma*radians)+z*Math.cos(gamma*radians)];
[y,z]=[y*Math.cos(beta*radians)-z*Math.sin(beta*radians),y*Math.sin(beta*radians)+z*Math.cos(beta*radians)];
[x,y]=[x*Math.cos(alpha*radians)-y*Math.sin(alpha*radians),x*Math.sin(alpha*radians)+y*Math.cos(alpha*radians)];
const result=deviceHeading({absolute:true,alpha,beta,gamma},angle);
if(Math.hypot(x,y)<0.15){assert.equal(result,null);degenerate++;}else{assert.equal(result.reference,'sensor');const oracle=normalise(Math.atan2(x,y)/radians);const error=Math.abs((result.degrees-oracle+540)%360-180);assert.ok(error<1e-9);maxError=Math.max(maxError,error);}
count++;
}
console.log({count,degenerate,maxError});
const cases=[['relative',{alpha:90,beta:0,gamma:0}],['missing tilt',{absolute:true,alpha:90}],['contradictory absolute',{absolute:false,type:'deviceorientationabsolute',alpha:90,beta:0,gamma:0}],['poor accuracy',{webkitCompassHeading:90,webkitCompassAccuracy:180,beta:0,gamma:0}],['missing accuracy',{webkitCompassHeading:90,beta:0,gamma:0}],['negative accuracy',{webkitCompassHeading:90,webkitCompassAccuracy:-1,beta:0,gamma:0}],['vertical',{absolute:true,alpha:90,beta:90,gamma:0}],['invalid beta',{absolute:true,alpha:90,beta:999,gamma:0}],['invalid gamma',{absolute:true,alpha:90,beta:0,gamma:999}],['stale timestamp',{absolute:true,alpha:90,beta:0,gamma:0,timeStamp:0}]];
for(const [name,event] of cases)console.log(name,JSON.stringify(deviceHeading(event)));
