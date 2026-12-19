/*
  netlify/lib/registration-core.mjs

  Audition time slots without Calendly. Pure logic over a small key-value store
  (Netlify Blobs in production, an in-memory map in tests), so it can be tested
  with dummy data and no network.

  Keys (one store, "registrations"):
    slot/<form>/<slotId>#<n>   one claim of seat n in a slot. Written with
                               onlyIfNew, so two families can never get the same
                               seat even if they submit in the same instant.
    reg/<form>/<regId>         the registration record: name, email, slot,
                               status (held | confirmed), token, times.
    tok/<token>                token -> {form, regId}, for the change-time link.

  A hold is made when the family presses Submit, before the Netlify Form posts.
  submission-created confirms it. A hold that is never confirmed (the form post
  failed or the tab closed) is released after HOLD_MINUTES.
*/

import { randomBytes } from "node:crypto";

export const HOLD_MINUTES = 20;

const pad = (n) => String(n).padStart(2, "0");
const toMin = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };
const fmtTime = (min) => { const h = Math.floor(min / 60), m = min % 60; return `${((h + 11) % 12) + 1}:${pad(m)}${h < 12 ? "am" : "pm"}`; };

/** Every slot for a show, from its `slots` blocks (generated from the source of truth). */
export function buildSlots(show) {
  const out = [];
  for (const b of show.slots || []) {
    for (let t = toMin(b.start); t + b.minutes <= toMin(b.end); t += b.minutes) {
      const id = `${b.date}T${pad(Math.floor(t / 60))}${pad(t % 60)}`;
      out.push({ id, date: b.date, label: b.label, dayLabel: b.dayLabel, time: fmtTime(t), capacity: b.capacity,
                 start: `${b.date}T${pad(Math.floor(t / 60))}:${pad(t % 60)}:00${b.tz}` });
    }
  }
  return out;
}

const newId = (n = 12) => randomBytes(n).toString("base64url");

async function claimsFor(store, form) {
  const { blobs } = await store.list({ prefix: `slot/${form}/` });
  const claims = {};
  for (const { key } of blobs) {
    const v = await store.get(key, { type: "json" });
    if (v) claims[key] = v;
  }
  return claims;
}

function live(claim, now) {
  return claim.status === "confirmed" || now - claim.at < HOLD_MINUTES * 60000;
}

/** Slots with seats left, for the form. Releases expired holds as it goes. */
export async function availability(store, form, show, now = Date.now()) {
  const claims = await claimsFor(store, form);
  const taken = {};
  for (const [key, c] of Object.entries(claims)) {
    if (!live(c, now)) { await store.delete(key); continue; }
    const slotId = key.slice(`slot/${form}/`.length).split("#")[0];
    taken[slotId] = (taken[slotId] || 0) + 1;
  }
  return buildSlots(show).map((s) => ({ ...s, left: Math.max(0, s.capacity - (taken[s.id] || 0)) }));
}

/** Claim a seat. Returns {ok, regId, token} or {ok:false, reason}. */
export async function hold(store, form, show, { slotId, email, name }, now = Date.now()) {
  const slot = buildSlots(show).find((s) => s.id === slotId);
  if (!slot) return { ok: false, reason: "unknown-slot" };
  if (!email) return { ok: false, reason: "missing-email" };
  const regId = newId(9), token = newId(18);
  for (let n = 0; n < slot.capacity; n++) {
    const key = `slot/${form}/${slotId}#${n}`;
    let res = await store.setJSON(key, { regId, status: "held", at: now }, { onlyIfNew: true });
    if (!res.modified) {
      const cur = await store.get(key, { type: "json" });
      if (cur && !live(cur, now)) {           // stale hold: free it and try this seat again
        await store.delete(key);
        res = await store.setJSON(key, { regId, status: "held", at: now }, { onlyIfNew: true });
      }
    }
    if (res.modified) {
      await store.setJSON(`reg/${form}/${regId}`, { regId, form, slotId, seat: n, email: String(email).toLowerCase(), name: name || "",
                                                    status: "held", token, heldAt: now });
      await store.setJSON(`tok/${token}`, { form, regId });
      return { ok: true, regId, token, slot };
    }
  }
  return { ok: false, reason: "full" };
}

/** Called from submission-created once the Netlify Form has saved. */
export async function confirm(store, form, regId, extra = {}, now = Date.now()) {
  const reg = await store.get(`reg/${form}/${regId}`, { type: "json" });
  if (!reg) return { ok: false, reason: "no-hold" };
  const key = `slot/${form}/${reg.slotId}#${reg.seat}`;
  const claim = await store.get(key, { type: "json" });
  if (!claim || claim.regId !== regId) return { ok: false, reason: "hold-lost", reg };
  await store.setJSON(key, { ...claim, status: "confirmed" });
  const done = { ...reg, ...extra, status: "confirmed", confirmedAt: now };
  await store.setJSON(`reg/${form}/${regId}`, done);
  return { ok: true, reg: done };
}

/** Move a confirmed registration to another open slot, from the email link. */
export async function change(store, show, token, newSlotId, now = Date.now()) {
  const t = await store.get(`tok/${token}`, { type: "json" });
  if (!t) return { ok: false, reason: "bad-token" };
  const reg = await store.get(`reg/${t.form}/${t.regId}`, { type: "json" });
  if (!reg || reg.status !== "confirmed") return { ok: false, reason: "not-confirmed" };
  if (newSlotId === reg.slotId) return { ok: true, reg };
  const slot = buildSlots(show).find((s) => s.id === newSlotId);
  if (!slot) return { ok: false, reason: "unknown-slot" };
  for (let n = 0; n < slot.capacity; n++) {
    const key = `slot/${t.form}/${newSlotId}#${n}`;
    const res = await store.setJSON(key, { regId: reg.regId, status: "confirmed", at: now }, { onlyIfNew: true });
    if (res.modified) {
      await store.delete(`slot/${t.form}/${reg.slotId}#${reg.seat}`);
      const moved = { ...reg, slotId: newSlotId, seat: n, changedAt: now };
      await store.setJSON(`reg/${t.form}/${reg.regId}`, moved);
      return { ok: true, reg: moved, slot };
    }
  }
  return { ok: false, reason: "full" };
}

export async function lookup(store, token) {
  const t = await store.get(`tok/${token}`, { type: "json" });
  if (!t) return null;
  return store.get(`reg/${t.form}/${t.regId}`, { type: "json" });
}

/** Confirmed registrations in audition order, for the sign-in sheet. */
export async function roster(store, form, show) {
  const { blobs } = await store.list({ prefix: `reg/${form}/` });
  const slots = Object.fromEntries(buildSlots(show).map((s) => [s.id, s]));
  const rows = [];
  for (const { key } of blobs) {
    const r = await store.get(key, { type: "json" });
    if (r && r.status === "confirmed") rows.push({ ...r, slot: slots[r.slotId] });
  }
  return rows.sort((a, b) => (a.slotId + a.seat).localeCompare(b.slotId + b.seat));
}

export function slotText(slot) {
  return slot ? `${slot.dayLabel} at ${slot.time}` : "";
}

/** In-memory store with the same surface as Netlify Blobs, for tests. */
export function memoryStore() {
  const m = new Map();
  return {
    async get(k) { return m.has(k) ? JSON.parse(m.get(k)) : null; },
    async setJSON(k, v, o = {}) { if (o.onlyIfNew && m.has(k)) return { modified: false }; m.set(k, JSON.stringify(v)); return { modified: true }; },
    async delete(k) { m.delete(k); },
    async list({ prefix = "" } = {}) { return { blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }; },
    _map: m,
  };
}
