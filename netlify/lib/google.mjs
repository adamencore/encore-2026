/*
  netlify/lib/google.mjs

  Small Google Sheets and Drive client for the registration functions, using a
  service account (no extra packages).

  Environment variable (Netlify > Site configuration > Environment variables):
    GOOGLE_SERVICE_ACCOUNT_KEY   the whole JSON key file of a Google Cloud service
                                 account, pasted as the value. Mark it secret.
  The service account's client_email must be added to the show's Drive folder
  (or the shared drive) as Content manager, so it can create files there and
  edit the registration sheet inside it.

  Tests set globalThis.__GOOGLE_FETCH__ to a fake fetch.
*/
import { createSign } from "node:crypto";

const SCOPE = "https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive";
let cached = null;

const gfetch = (...a) => (globalThis.__GOOGLE_FETCH__ || fetch)(...a);

export function googleConfigured() {
  return !!(globalThis.__GOOGLE_FETCH__ || process.env.GOOGLE_SERVICE_ACCOUNT_KEY);
}

function key() {
  const raw = process.env.GOOGLE_SERVICE_ACCOUNT_KEY || "";
  try { return JSON.parse(raw); } catch { throw new Error("GOOGLE_SERVICE_ACCOUNT_KEY is not valid JSON"); }
}

async function token() {
  if (globalThis.__GOOGLE_FETCH__) return "test-token";
  if (cached && cached.exp > Date.now() + 60000) return cached.token;
  const k = key();
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
  const now = Math.floor(Date.now() / 1000);
  const body = `${b64({ alg: "RS256", typ: "JWT" })}.${b64({ iss: k.client_email, scope: SCOPE, aud: k.token_uri || "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600 })}`;
  const sig = createSign("RSA-SHA256").update(body).sign(k.private_key).toString("base64url");
  const res = await gfetch(k.token_uri || "https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: `${body}.${sig}` }),
  });
  if (!res.ok) throw new Error(`Google token ${res.status}: ${await res.text()}`);
  const j = await res.json();
  cached = { token: j.access_token, exp: Date.now() + (j.expires_in || 3600) * 1000 };
  return cached.token;
}

async function call(url, opts = {}) {
  const res = await gfetch(url, { ...opts, headers: { authorization: `Bearer ${await token()}`, ...(opts.headers || {}) } });
  if (!res.ok) throw new Error(`Google ${res.status} on ${url.split("?")[0]}: ${(await res.text()).slice(0, 300)}`);
  return res.json();
}

const SHEETS = "https://sheets.googleapis.com/v4/spreadsheets";
const q = (s) => encodeURIComponent(s);

/** Add one row at the bottom of a tab. Values are entered as if typed, so times and dates become real values. */
export async function appendRow(sheetId, tab, values) {
  return call(`${SHEETS}/${sheetId}/values/${q(`'${tab}'!A1`)}:append?valueInputOption=USER_ENTERED&insertDataOption=INSERT_ROWS`, {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ values: [values] }),
  });
}

/** Row number (1-based) whose cell in `col` equals `id`, or 0. */
export async function findRow(sheetId, tab, col, id) {
  const j = await call(`${SHEETS}/${sheetId}/values/${q(`'${tab}'!${col}:${col}`)}`);
  const i = (j.values || []).findIndex((r) => r[0] === id);
  return i < 0 ? 0 : i + 1;
}

export async function setCell(sheetId, tab, a1, value) {
  return call(`${SHEETS}/${sheetId}/values/${q(`'${tab}'!${a1}`)}?valueInputOption=USER_ENTERED`, {
    method: "PUT", headers: { "content-type": "application/json" }, body: JSON.stringify({ values: [[value]] }),
  });
}

/** Upload a file into a Drive folder (shared drives included). Returns {id, webViewLink}. */
export async function uploadFile(folderId, name, mimeType, bytes) {
  const boundary = "encore" + Math.random().toString(36).slice(2);
  const meta = JSON.stringify({ name, parents: [folderId] });
  const body = Buffer.concat([
    Buffer.from(`--${boundary}\r\ncontent-type: application/json; charset=UTF-8\r\n\r\n${meta}\r\n--${boundary}\r\ncontent-type: ${mimeType}\r\n\r\n`),
    Buffer.from(bytes),
    Buffer.from(`\r\n--${boundary}--`),
  ]);
  return call(`https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id,webViewLink`, {
    method: "POST", headers: { "content-type": `multipart/related; boundary=${boundary}` }, body,
  });
}
