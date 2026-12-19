/*
  netlify/functions/registration-api.mjs

  Public:
    GET  /api/registration/slots?form=<form>          open audition times
    POST /api/registration/hold   {form, slotId, email, name}
                                                       claims a seat just before
                                                       the Netlify Form posts
    GET  /api/registration/me?token=<t>               the family's booking
    POST /api/registration/change {token, slotId}      move to another open time
  Team (inside the Team Hub gate, /team/api/*):
    GET  /team/api/registrations?form=<form>[&format=csv]
                                                       sign-in sheet in audition order
*/
import SHOWS from "../lib/registration-shows.mjs";
import { availability, hold, change, lookup, roster, buildSlots, slotText } from "../lib/registration-core.mjs";
import { usesSheet, updateTime } from "../lib/registration-sheet.mjs";
import { regStore } from "../lib/registration-store.mjs";

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

const csvCell = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;

export default async (req) => {
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/+$/, "");
  const store = await regStore();

  if (path === "/team/api/registrations") {
    const form = url.searchParams.get("form");
    const show = SHOWS[form];
    if (!show) return json({ error: "unknown form" }, 404);
    const rows = await roster(store, form, show);
    if (url.searchParams.get("format") === "csv") {
      const head = ["Time", "Young Artist", "Parent", "Email", "Phone", "Date of birth", "Registered"];
      const lines = rows.map((r) => [slotText(r.slot), r.name, r.parent, r.email, r.phone, r.dob, new Date(r.confirmedAt).toISOString()].map(csvCell).join(","));
      return new Response([head.map(csvCell).join(","), ...lines].join("\n"), {
        headers: { "content-type": "text/csv", "content-disposition": `attachment; filename="${form}-sign-in.csv"` },
      });
    }
    return json({ show: show.show, count: rows.length, rows: rows.map((r) => ({ time: slotText(r.slot), name: r.name, email: r.email })) });
  }

  if (path === "/api/registration/slots") {
    const form = url.searchParams.get("form");
    const show = SHOWS[form];
    if (!show) return json({ error: "unknown form" }, 404);
    const slots = await availability(store, form, show);
    return json({ slots: slots.map(({ id, dayLabel, label, time, left }) => ({ id, dayLabel, label, time, left })) });
  }

  if (path === "/api/registration/hold" && req.method === "POST") {
    let b; try { b = await req.json(); } catch { return json({ ok: false, reason: "bad-request" }, 400); }
    const show = SHOWS[b.form];
    if (!show) return json({ ok: false, reason: "unknown-form" }, 404);
    const r = await hold(store, b.form, show, { slotId: b.slotId, email: b.email, name: b.name });
    return json(r.ok ? { ok: true, regId: r.regId, time: slotText(r.slot) } : r, r.ok ? 200 : 409);
  }

  if (path === "/api/registration/me") {
    const reg = await lookup(store, url.searchParams.get("token") || "");
    if (!reg || reg.status !== "confirmed") return json({ ok: false }, 404);
    const show = SHOWS[reg.form];
    const slot = buildSlots(show).find((s) => s.id === reg.slotId);
    const slots = await availability(store, reg.form, show);
    return json({ ok: true, show: show.show, name: reg.name, slotId: reg.slotId, time: slotText(slot),
                  open: slots.filter((s) => s.left > 0).map(({ id, dayLabel, time }) => ({ id, dayLabel, time })) });
  }

  if (path === "/api/registration/change" && req.method === "POST") {
    let b; try { b = await req.json(); } catch { return json({ ok: false, reason: "bad-request" }, 400); }
    const reg = await lookup(store, b.token || "");
    if (!reg) return json({ ok: false, reason: "bad-token" }, 404);
    const r = await change(store, SHOWS[reg.form], b.token, b.slotId);
    if (r.ok && r.slot && usesSheet(SHOWS[reg.form])) {
      try { await updateTime(SHOWS[reg.form], r.reg.regId, r.slot); } catch (e) { console.error("[registration] sheet time change", e.message); }
    }
    return json(r.ok ? { ok: true, time: slotText(buildSlots(SHOWS[reg.form]).find((s) => s.id === r.reg.slotId)) } : r, r.ok ? 200 : 409);
  }

  return json({ error: "not found" }, 404);
};

export const config = { path: ["/api/registration/*", "/team/api/registrations"] };
