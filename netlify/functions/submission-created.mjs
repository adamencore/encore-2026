/*
  submission-created: Netlify runs this on every verified Netlify Forms
  submission (spam caught by the honeypot never reaches it). It appends one
  row to the private Google Sheet "Encore Website Form Submissions".

  Env vars:
    GOOGLE_SERVICE_ACCOUNT_KEY  service account JSON (raw or base64). Adam adds
                                this in Netlify himself. The sheet lives in the
                                Encore shared drive, so a service account that
                                is a member of that drive can already write to it.
    FORMS_LOG_SHEET_ID          optional, overrides the sheet below.

  It never blocks or fails a submission: Netlify has already stored it and
  sent its email notification by the time this runs. Errors are logged only.

  Registration forms are skipped on purpose. They carry Young Artists' details
  and have their own sheets per show.
*/
import { createSign } from "node:crypto";

const DEFAULT_SHEET = "1Rnc5a09eZrI_--BO6CUpgk1p9k0L6z5nakftVcZh7-Q";

const FORMS = {
  "join-our-team": {
    tab: "Join Our Team",
    fields: ["first-name", "last-name", "email", "phone", "position", "experience",
             "availability", "resume", "heard", "background-check"],
  },
  "youth-tech-application": {
    tab: "Youth Tech Applications",
    fields: ["first-name", "last-name", "age", "email", "phone", "show", "show-other", "position",
             "experience", "availability", "resume", "heard", "parent-name", "parent-phone",
             "parent-email", "parent-confirm"],
  },
  "sensory-email-list": { tab: "Sensory Email List", fields: ["name", "email"] },
  "asl-interest-list": { tab: "ASL Interest List", fields: ["name", "email"] },
};

/* ---------- Google auth (service account, no libraries) ---------- */

function serviceAccount() {
  let raw = process.env.GOOGLE_SERVICE_ACCOUNT_KEY;
  if (!raw) return null;
  raw = raw.trim();
  if (!raw.startsWith("{")) raw = Buffer.from(raw, "base64").toString("utf8");
  const sa = JSON.parse(raw);
  sa.private_key = String(sa.private_key || "").replace(/\\n/g, "\n");
  return sa;
}

async function googleToken(sa) {
  const now = Math.floor(Date.now() / 1000);
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
  const unsigned =
    b64({ alg: "RS256", typ: "JWT" }) + "." +
    b64({
      iss: sa.client_email,
      scope: "https://www.googleapis.com/auth/spreadsheets",
      aud: "https://oauth2.googleapis.com/token",
      iat: now,
      exp: now + 3600,
    });
  const sig = createSign("RSA-SHA256").update(unsigned).sign(sa.private_key).toString("base64url");
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer",
      assertion: unsigned + "." + sig,
    }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error("Google sign-in failed: " + (data.error_description || data.error || res.status));
  return data.access_token;
}

/* ---------- formatting ---------- */

function cell(v) {
  if (v == null) return "";
  if (Array.isArray(v)) return v.map(cell).filter(Boolean).join(", ");
  if (typeof v === "object") return v.url || v.filename || JSON.stringify(v);
  const s = String(v);
  if (s === "on" || s === "true") return "Yes";
  return s.slice(0, 45000);
}

function when(iso) {
  const d = iso ? new Date(iso) : new Date();
  return d.toLocaleString("en-US", {
    timeZone: "America/Denver", year: "numeric", month: "2-digit", day: "2-digit",
    hour: "numeric", minute: "2-digit",
  });
}

/* ---------- handler ---------- */

export const handler = async (event) => {
  try {
    const { payload } = JSON.parse(event.body || "{}");
    const form = payload && FORMS[payload.form_name];
    if (!form) return { statusCode: 200, body: "skipped" };

    const sa = serviceAccount();
    if (!sa) {
      console.log("submission-created: GOOGLE_SERVICE_ACCOUNT_KEY not set, row not logged");
      return { statusCode: 200, body: "no key" };
    }

    const data = payload.data || {};
    const row = [
      when(payload.created_at),
      ...form.fields.map((f) => cell(data[f])),
      cell(data.referrer || payload.site_url || ""),
      cell(payload.id),
    ];

    const sheet = process.env.FORMS_LOG_SHEET_ID || DEFAULT_SHEET;
    const range = encodeURIComponent(`'${form.tab}'!A:A`);
    const token = await googleToken(sa);
    const res = await fetch(
      `https://sheets.googleapis.com/v4/spreadsheets/${sheet}/values/${range}:append?valueInputOption=RAW&insertDataOption=INSERT_ROWS`,
      {
        method: "POST",
        headers: { authorization: "Bearer " + token, "content-type": "application/json" },
        body: JSON.stringify({ values: [row] }),
      }
    );
    if (!res.ok) console.log("submission-created: sheet append failed", res.status, await res.text());
  } catch (e) {
    console.log("submission-created error:", e.message);
  }
  return { statusCode: 200, body: "ok" };
};
