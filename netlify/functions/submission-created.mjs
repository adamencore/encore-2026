/*
  netlify/functions/submission-created.mjs

  Netlify runs this automatically after every verified Netlify Forms submission
  (the function name "submission-created" is what subscribes it to that event).

  For audition registration forms listed in netlify/lib/registration-shows.mjs it:
    1. emails the family a confirmation (show recap, when and where, what to
       prepare, the audition time link, the "if cast" commitment), following
       claude/elfsight-registration-email-template.md in the project
    2. emails the team a copy with every answer and links to the uploaded files

  Every other form (sensory list, ASL list) is ignored here.

  Environment variables (Netlify > Site configuration > Environment variables):
    RESEND_API_KEY        Resend API key. Required to send; without it the
                          submission is still saved in Netlify Forms and this
                          function only logs.
    REGISTRATION_FROM     optional, default "Encore Performing Arts <hello@encorepa.org>".
                          The domain must be verified in Resend.
    REGISTRATION_NOTIFY   optional, default "hello@encorepa.org". Team copy.

  Show details live in netlify/lib/registration-shows.mjs, which
  _build/season_2027.py writes from the source of truth sheet. Edit the sheet
  data there and re-run the script; never edit the generated file by hand.
*/

import SHOWS from "../lib/registration-shows.mjs";
import { confirm, buildSlots, slotText } from "../lib/registration-core.mjs";
import { regStore } from "../lib/registration-store.mjs";
import { usesSheet, recordRegistration } from "../lib/registration-sheet.mjs";

// On a deploy preview, links in emails point back at the preview, not the live site.
const SITE = () => (process.env.CONTEXT && process.env.CONTEXT !== "production" && (process.env.DEPLOY_PRIME_URL || process.env.DEPLOY_URL)) || process.env.URL || "https://www.encorepa.org";

const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function fileUrl(v) {
  if (!v) return "";
  if (typeof v === "string") return v;
  return v.url || "";
}

function familyEmail(show, d, booking) {
  const name = d.artist_first ? esc(d.artist_first) : "your Young Artist";
  const list = (rows) => rows.map(([a, b]) => `<li><b>${esc(a)}:</b> ${esc(b)}</li>`).join("");
  const step = booking && booking.time
    ? `<p style="font-size:18px"><b>Your vocal audition time: ${esc(booking.time)}</b></p>
       <p>Need a different time? <a href="${esc(booking.changeUrl)}">Choose another open time here</a>. The link is just for your family, so please don't share it.</p>`
    : show.calendly
    ? `<p><b>IMPORTANT: Your next step is to sign up for a vocal audition time.</b><br>
       Reserve your spot here: <a href="${esc(show.calendly)}">${esc(show.calendly)}</a><br>
       Spots are first come, first served, so please book today.</p>`
    : `<p><b>IMPORTANT: Watch your inbox for your audition time link.</b> We will email it to you shortly, and spots are first come, first served.</p>`;
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.5;color:#222;max-width:600px">
<p>Hello,</p>
<p>Thank you for registering ${name} for <b>${esc(show.show)}</b> auditions with Encore Performing Arts. We received your registration, headshot and resume.</p>
${step}
<h3 style="margin:24px 0 6px">Audition details</h3>
<ul style="padding-left:18px;margin:0">${list(show.auditions)}<li><b>Location:</b> ${esc(show.location)}</li></ul>
<p>Please arrive 10 minutes before your time to check in.</p>
<h3 style="margin:24px 0 6px">Come ready</h3>
<ul style="padding-left:18px;margin:0">${show.prepare.map((p) => `<li>${esc(p)}</li>`).join("")}</ul>
${show.virtual ? `<p>${esc(show.virtual)}</p>` : ""}
<h3 style="margin:24px 0 6px">If cast</h3>
<ul style="padding-left:18px;margin:0">${list(show.cast)}</ul>
<p>Need to change your time, or have a question? Just reply to this email and we'll help.</p>
<p>We can't wait to see your young artist shine on stage.</p>
<p>The Encore Team<br>Encore Performing Arts &middot; (435) 414-0049 &middot; <a href="https://www.encorepa.org/${esc(show.slug)}">encorepa.org/${esc(show.slug)}</a></p>
</div>`;
  const subject = booking && booking.time
    ? `You're registered: ${show.show} audition ${booking.time}`
    : show.calendly
    ? `Action needed: reserve your ${show.show} audition time`
    : `You're registered for ${show.show} auditions`;
  return { subject, html };
}

function teamEmail(show, d, formName, booking, saved) {
  const skip = new Set(["form-name", "bot-field", "ip", "user_agent", "referrer"]);
  const rows = Object.entries(d)
    .filter(([k]) => !skip.has(k))
    .map(([k, v]) => {
      const drive = saved && saved.files[k];
      if (drive) return `<tr><td style="padding:4px 10px 4px 0;vertical-align:top"><b>${esc(k)}</b></td><td style="padding:4px 0"><a href="${esc(drive.url)}">${esc(drive.name)}</a> (Drive)</td></tr>`;
      const url = fileUrl(v);
      const val = url && /^https?:/.test(url) ? `<a href="${esc(url)}">open file</a>` : esc(typeof v === "object" ? JSON.stringify(v) : v);
      return `<tr><td style="padding:4px 10px 4px 0;vertical-align:top"><b>${esc(k)}</b></td><td style="padding:4px 0">${val}</td></tr>`;
    })
    .join("");
  return {
    subject: `New ${show.show} registration: ${d.artist_first || ""} ${d.artist_last || ""}`.trim(),
    html: `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px"><p>New registration from the <b>${esc(formName)}</b> form.${booking && booking.time ? ` Audition time: <b>${esc(booking.time)}</b>.` : booking && booking.problem ? ` <b style="color:#a00">Time slot problem: ${esc(booking.problem)}. Please contact the family.</b>` : ""} ${saved ? (saved.errors.length ? ` <b style="color:#a00">Could not save everything to Google: ${esc(saved.errors.join("; "))}.</b>` : " Saved to the show's registration sheet and Drive folder.") : ""} All submissions are also in Netlify, under Forms.</p><table>${rows}</table></div>`,
  };
}

async function send(to, { subject, html }, replyTo, test) {
  if (test) subject = "[TEST] " + subject;
  const key = process.env.RESEND_API_KEY;
  const from = process.env.REGISTRATION_FROM || "Encore Performing Arts <hello@encorepa.org>";
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
    body: JSON.stringify({ from, to: [to], subject, html, reply_to: replyTo || "hello@encorepa.org" }),
  });
  if (!res.ok) throw new Error(`Resend ${res.status}: ${await res.text()}`);
}

export const handler = async (event) => {
  let payload;
  try {
    payload = JSON.parse(event.body).payload;
  } catch {
    return { statusCode: 400, body: "bad payload" };
  }
  const formName = payload.form_name || payload.data?.["form-name"];
  const show = SHOWS[formName];
  if (!show) return { statusCode: 200, body: "not a registration form" };

  const d = payload.data || {};

  // Confirm the audition time the family picked (held when they pressed Submit).
  let booking = null;
  if (show.slots && show.slots.length) {
    if (!d.hold_id) booking = { problem: "no time was chosen" };
    else {
      const store = await regStore();
      const r = await confirm(store, formName, d.hold_id, {
        name: `${d.artist_first || ""} ${d.artist_last || ""}`.trim(), parent: `${d.parent_first || ""} ${d.parent_last || ""}`.trim() || d.parent_name || "", phone: d.parent_phone || "",
        dob: d.artist_dob || "", email: String(d.email || "").toLowerCase(),
      });
      if (r.ok) {
        const slot = buildSlots(show).find((s) => s.id === r.reg.slotId);
        booking = { time: slotText(slot), slot, regId: r.reg.regId, changeUrl: `${SITE()}/${show.page || show.slug + "-registration"}?change=${r.reg.token}` };
      } else booking = { problem: r.reason };
    }
  }

  // Files into the show's Drive folders, one row onto its sheet.
  let saved = null;
  if (usesSheet(show)) {
    saved = await recordRegistration(show, d, { regId: (booking && booking.regId) || "", slot: booking && booking.slot });
    if (saved.errors.length) console.error("[registration] google", formName, saved.errors.join(" | "));
  }

  if (!process.env.RESEND_API_KEY) {
    console.log(`[registration] ${formName}: saved in Netlify Forms; RESEND_API_KEY not set, no emails sent`);
    return { statusCode: 200, body: JSON.stringify({ saved: true, email: "not configured", booking, google: saved && { files: saved.files, errors: saved.errors } }) };
  }
  const notify = process.env.REGISTRATION_NOTIFY || "hello@encorepa.org";
  const errors = [];
  if (d.email) {
    try { await send(d.email, familyEmail(show, d, booking), undefined, show.test); } catch (e) { errors.push("family: " + e.message); }
  }
  try { await send(notify, teamEmail(show, d, formName, booking, saved), d.email, show.test); } catch (e) { errors.push("team: " + e.message); }
  if (errors.length) console.error("[registration]", formName, errors.join(" | "));
  return { statusCode: 200, body: JSON.stringify({ sent: !errors.length, errors, booking }) };
};
