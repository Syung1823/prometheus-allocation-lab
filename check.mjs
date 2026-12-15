import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {bounds} from './bound.mjs';
const p = JSON.parse(readFileSync(new URL('./cases.json', import.meta.url)));
const run = patch => bounds({...p, ...patch});
const first = run({}), replay = run({observed:51});
assert.deepEqual(first, {decision:'HOLD', allocations:91,
  min:{irisPremium:0,reedPremium:90,irisCents:300,reedCents:750,review:false},
  max:{irisPremium:90,reedPremium:0,irisCents:750,reedCents:300,review:true}});
assert.equal(run({observed:50}).decision,'CLEAR');
assert.equal(replay.decision,'REVIEW');
assert.equal(replay.min.irisCents,555);
assert.equal(run({limit:299}).decision,'REVIEW');
assert.equal(run({limit:750}).decision,'CLEAR');
for (const patch of [{observed:91},{observed:1.5},{total:1049},{premium:201,total:1605}])
  assert.throws(()=>run(patch));
// Independent oracle for asymmetric team sizes, including an empty team.
for (const [iris,reed,premium] of [[9,2,7],[0,5,3],[3,7,10],[31,67,80]]) {
  const charges = [];
  for(let a=0;a<=iris;a++) for(let b=0;b<=reed;b++) if(a+b===premium)
    charges.push((iris-a)*3 + a*8);
  const r = run({iris,reed,premium,total:8*premium+3*(iris+reed-premium)});
  assert.equal(charges.length,r.allocations);
  assert.equal(charges[0],r.min.irisCents);
  assert.equal(charges.at(-1),r.max.irisCents);
}
console.log(JSON.stringify({first,replay},null,2));
