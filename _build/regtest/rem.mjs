import assert from "node:assert/strict";
import { memoryStore, buildSlots, hold, confirm } from "../../netlify/lib/registration-core.mjs";
import SHOWS from "../../netlify/lib/registration-shows.mjs";
globalThis.__REG_STORE__=memoryStore();
const { dueReminders, reminderEmail, tomorrowInDenver } = await import("../../netlify/functions/registration-reminders.mjs");
const F="little-shop-2027-registration", show=SHOWS[F], s=buildSlots(show);
const h=await hold(__REG_STORE__,F,show,{slotId:s[3].id,email:"r@example.com",name:"Riley"}); await confirm(__REG_STORE__,F,h.regId,{name:"Riley"});
const jan5=new Date("2027-01-06T00:00:00Z"); // 5:00pm Jan 5 in Denver
console.log("cron at", jan5.toISOString(), "-> tomorrow in Denver:", tomorrowInDenver(jan5));
const due=await dueReminders(__REG_STORE__,jan5); assert.equal(due.length,1);
const e=reminderEmail(due[0].show,due[0].r); console.log("reminder:",e.subject); console.log(e.html.replace(/<[^>]+>/g," ").replace(/\s+/g," ").trim().slice(0,400));
assert.equal((await dueReminders(__REG_STORE__,new Date("2027-01-03T00:00:00Z"))).length,0); console.log("no reminder two days early: ok");
