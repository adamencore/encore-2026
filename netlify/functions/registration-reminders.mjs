/*
  netlify/functions/registration-reminders.mjs

  Scheduled every evening at 5:00pm Mountain (00:00 UTC). Emails a reminder to
  every family with a confirmed audition time tomorrow (Mountain time), with a
  link to change it. Needs RESEND_API_KEY; logs and exits without it.
*/
import SHOWS from "../lib/registration-shows.mjs";
import { roster, slotText } from "../lib/registration-core.mjs";
import { usesSheet, markReminded } from "../lib/registration-sheet.mjs";
import { regStore } from "../lib/registration-store.mjs";

const SITE = () => (process.env.CONTEXT && process.env.CONTEXT !== "production" && (process.env.DEPLOY_PRIME_URL || process.env.DEPLOY_URL)) || process.env.URL || "https://www.encorepa.org";

export function tomorrowInDenver(now = new Date()) {
  const d = new Date(now.toLocaleString("en-US", { timeZone: "America/Denver" }));
  d.setDate(d.getDate() + 1);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

export async function dueReminders(store, now = new Date()) {
  const day = tomorrowInDenver(now);
  const out = [];
  for (const [form, show] of Object.entries(SHOWS)) {
    if (!show.slots) continue;
    for (const r of await roster(store, form, show)) {
      if (r.slot && r.slot.date === day && !r.remindedFor) out.push({ form, show, r });
    }
  }
  return out;
}

export function reminderEmail(show, r) {
  const change = `${SITE()}/${show.page || show.slug + "-registration"}?change=${r.token}`;
  return {
    subject: `Tomorrow: ${show.show} audition at ${r.slot.time}`,
    html: `<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.5;color:#222;max-width:600px">
<p>Hello,</p><p>A reminder that <b>${r.name || "your Young Artist"}</b> auditions for <b>${show.show}</b> tomorrow, <b>${slotText(r.slot)}</b>, at ${show.location}.</p>
<p>Please arrive 10 minutes early to check in, with ${show.prepare.map((p) => p.charAt(0).toLowerCase() + p.slice(1)).join("; ")}.</p>
<p>Can't make it? <a href="${change}">Choose another open time</a>, or reply to this email.</p><p>See you tomorrow!<br>The Encore Team</p></div>`,
  };
}

export default async () => {
  const store = await regStore();
  const due = await dueReminders(store);
  if (!process.env.RESEND_API_KEY) { console.log(`[reminders] ${due.length} due; RESEND_API_KEY not set, none sent`); return; }
  for (const { form, show, r } of due) {
    const { subject: s0, html } = reminderEmail(show, r);
    const subject = (show.test ? "[TEST] " : "") + s0;
    const res = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { authorization: `Bearer ${process.env.RESEND_API_KEY}`, "content-type": "application/json" },
      body: JSON.stringify({ from: process.env.REGISTRATION_FROM || "Encore Performing Arts <hello@encorepa.org>", to: [r.email], subject, html, reply_to: "hello@encorepa.org" }),
    });
    if (res.ok) {
      await store.setJSON(`reg/${form}/${r.regId}`, { ...r, slot: undefined, remindedFor: r.slot.date });
      if (usesSheet(show)) { try { await markReminded(show, r.regId); } catch (e) { console.error("[reminders] sheet", e.message); } }
    }
    else console.error("[reminders]", r.email, res.status);
  }
};

export const config = { schedule: "0 0 * * *" };
