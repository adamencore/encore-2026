import assert from "node:assert/strict";
import { memoryStore, buildSlots, availability, hold, confirm, change, roster, HOLD_MINUTES } from "../../netlify/lib/registration-core.mjs";
import SHOWS from "../../netlify/lib/registration-shows.mjs";
const F="little-shop-2027-registration", show=SHOWS[F], st=memoryStore(), T0=Date.parse("2026-12-20T17:00:00Z");
const slots=buildSlots(show);
console.log("slots:", slots.length, slots[0].dayLabel, slots[0].time, "to", slots.at(-1).time);
assert.equal(slots.length,36);
// 1) 36 dummy families register and confirm
for(let i=0;i<36;i++){ const h=await hold(st,F,show,{slotId:slots[i].id,email:`fam${i}@example.com`,name:`Artist ${i}`},T0); assert.ok(h.ok); assert.ok((await confirm(st,F,h.regId,{},T0)).ok); }
let av=await availability(st,F,show,T0); assert.equal(av.filter(s=>s.left>0).length,0); console.log("after 36: open =",av.filter(s=>s.left>0).length);
// 2) 37th family: every slot full
const h37=await hold(st,F,show,{slotId:slots[5].id,email:"late@example.com"},T0); assert.equal(h37.reason,"full"); console.log("37th:",h37.reason);
// 3) race: two families submit the same open slot at once
const st2=memoryStore(); const [a,b]=await Promise.all([hold(st2,F,show,{slotId:slots[0].id,email:"a@x.com"},T0),hold(st2,F,show,{slotId:slots[0].id,email:"b@x.com"},T0)]);
assert.equal([a.ok,b.ok].filter(Boolean).length,1); console.log("race: one wins ->",a.ok?"a":"b", "| loser:", (a.ok?b:a).reason);
// 4) abandoned hold is released after HOLD_MINUTES
const st3=memoryStore(); await hold(st3,F,show,{slotId:slots[2].id,email:"gone@x.com"},T0);
assert.equal((await availability(st3,F,show,T0+60000)).find(s=>s.id===slots[2].id).left,0);
assert.equal((await availability(st3,F,show,T0+(HOLD_MINUTES+1)*60000)).find(s=>s.id===slots[2].id).left,1); console.log(`abandoned hold freed after ${HOLD_MINUTES} min: ok`);
// 5) change time via token, old slot reopens
const st4=memoryStore(); const h=await hold(st4,F,show,{slotId:slots[0].id,email:"c@x.com",name:"Cam"},T0); const c=await confirm(st4,F,h.regId,{},T0);
const ch=await change(st4,show,c.reg.token,slots[10].id,T0); assert.ok(ch.ok);
const av4=await availability(st4,F,show,T0); assert.equal(av4[0].left,1); assert.equal(av4[10].left,0); console.log("change time: moved to", ch.slot.time, "and old slot reopened");
const bad=await change(st4,show,"nope",slots[3].id,T0); assert.equal(bad.reason,"bad-token");
// 6) confirm without hold / stolen hold
assert.equal((await confirm(st4,F,"missing",{},T0)).reason,"no-hold");
// 7) roster order
const r=await roster(st,F,show); assert.equal(r.length,36); assert.equal(r[0].slot.time,"6:00pm"); assert.equal(r.at(-1).slot.time,"8:55pm"); console.log("roster:",r.length,"rows,",r[0].slot.time,"to",r.at(-1).slot.time);
console.log("UNIT TESTS PASSED");
