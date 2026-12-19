/*
  netlify/lib/registration-sheet.mjs

  Puts each audition registration where the team works:
    - headshot, resume and audition song go into the show's Drive folders,
      named after the Young Artist ("Ortiz, Maya - Headshot.jpg")
    - one row goes onto the Registrations tab of the show's sheet, with links
      to those files. The "By Audition Time" tab of that sheet fills itself.
  A changed audition time and a sent reminder update the same row, found by the
  Registration ID in the last column.

  Each show's sheet and folder ids live in REG_SHOWS (_build/season_2027.py) as
  `google`. Shows without it, or a site without GOOGLE_SERVICE_ACCOUNT_KEY, are
  skipped and the registration still saves in Netlify Forms and emails.
*/
import { googleConfigured, appendRow, findRow, setCell, uploadFile } from "./google.mjs";

export const TAB = "Registrations";
export const ID_COL = "AE";
// Column order of the Registrations tab. Keep in step with the sheet's header row.
export const HEADERS = ["Registered", "Audition time", "Reminder sent", "First name", "Last name", "Age at audition", "Gender",
  "Headshot", "Resume", "T-shirt size", "Pant size", "Birthday", "School", "Grade", "Parent first name", "Parent last name",
  "Parent phone", "Parent email", "Address", "Zip code", "Conflicts", "Experience", "How they heard", "Song", "Track",
  "Start", "Stop", "Notes for the accompanist", "Young Artist email", "Young Artist phone", "Registration ID"];

export const usesSheet = (show) => !!(show && show.google && show.google.sheet && googleConfigured());

// Text a family typed must never run as a formula in the sheet.
const txt = (v) => { const s = String(v ?? "").trim(); return /^[=+\-@]/.test(s) ? "'" + s : s; };
const qq = (s) => String(s).replace(/"/g, '""');
const link = (url, label) => (/^https?:\/\//i.test(url || "") ? `=HYPERLINK("${qq(url)}","${qq(label)}")` : "");

const EXT = { "image/jpeg": ".jpg", "image/png": ".png", "image/heic": ".heic", "image/webp": ".webp", "application/pdf": ".pdf",
  "application/msword": ".doc", "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
  "audio/mpeg": ".mp3", "audio/mp4": ".m4a", "audio/x-m4a": ".m4a", "audio/wav": ".wav", "audio/x-wav": ".wav" };
const MIME = Object.fromEntries(Object.entries(EXT).map(([m, e]) => [e, m]));

function fileInfo(v) {
  if (!v) return null;
  if (typeof v === "string") return /^https?:/.test(v) ? { url: v, filename: v.split("?")[0].split("/").pop() } : null;
  return v.url ? { url: v.url, filename: v.filename || v.name || "", type: v.type || "" } : null;
}

/** "Ortiz, Maya - Headshot.jpg". Names come from the form, never from the uploaded file. */
export function fileName(d, kind, info) {
  const clean = (s) => String(s || "").replace(/[\\/:*?"<>|]+/g, " ").replace(/\s+/g, " ").trim();
  const who = [clean(d.artist_last), clean(d.artist_first)].filter(Boolean).join(", ") || "Unnamed";
  const fromName = (info.filename.match(/\.[a-z0-9]{2,5}$/i) || [""])[0].toLowerCase();
  const ext = fromName || EXT[info.type] || "";
  return `${who} - ${kind}${ext}`;
}

async function saveFile(folder, d, kind, raw) {
  const info = fileInfo(raw);
  if (!info || !folder) return null;
  const res = await fetch(info.url);
  if (!res.ok) throw new Error(`could not fetch ${kind} from Netlify (${res.status})`);
  const bytes = Buffer.from(await res.arrayBuffer());
  const name = fileName(d, kind, info);
  const ext = (name.match(/\.[a-z0-9]+$/) || [""])[0];
  const type = info.type || res.headers.get("content-type") || MIME[ext] || "application/octet-stream";
  const f = await uploadFile(folder, name, type, bytes);
  return { name, url: f.webViewLink || `https://drive.google.com/file/d/${f.id}/view` };
}

function stamp(now) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/Denver", year: "numeric", month: "numeric",
    day: "numeric", hour: "numeric", minute: "2-digit", second: "2-digit", hour12: false }).formatToParts(new Date(now)).map((x) => [x.type, x.value]));
  return `${p.month}/${p.day}/${p.year} ${p.hour === "24" ? "0" : p.hour}:${p.minute}:${p.second}`;
}

/** Slot time as the sheet expects it, "6:05 PM", so the By Audition Time tab can match it. */
export const sheetTime = (slot) => (slot ? slot.time.replace(/(am|pm)$/, (m) => " " + m.toUpperCase()) : "");

/**
 * Upload the files and add the row. Returns {files, row, errors}; never throws,
 * so a Google hiccup cannot stop the confirmation emails.
 */
export async function recordRegistration(show, d, { regId = "", slot = null, now = Date.now() } = {}) {
  const g = show.google, errors = [], files = {};
  for (const [field, kind, folder] of [["headshot", "Headshot", g.headshots], ["resume", "Resume", g.resumes], ["song_file", "Song", g.songs]]) {
    try { const f = await saveFile(folder, d, kind, d[field]); if (f) files[field] = f; }
    catch (e) { errors.push(`${kind}: ${e.message}`); }
  }
  const auditionDate = (show.slots && show.slots[0] && show.slots[0].date) || "";
  const [y, m, dd] = auditionDate.split("-").map(Number);
  const age = auditionDate ? `=IF(INDIRECT("L"&ROW())="","",DATEDIF(INDIRECT("L"&ROW()),DATE(${y},${m},${dd}),"Y"))` : "";
  const dob = /^\d{4}-\d{2}-\d{2}$/.test(d.artist_dob || "") ? (([a, b, c]) => `${+b}/${+c}/${a}`)(d.artist_dob.split("-")) : txt(d.artist_dob);
  const fileCell = (k) => (files[k] ? link(files[k].url, files[k].name) : fileInfo(d[k]) ? link(fileInfo(d[k]).url, "Open file") : "");
  const notChosen = d.song_not_chosen === "Yes";
  const track = notChosen ? "" : files.song_file ? fileCell("song_file") : d.song_link ? link(d.song_link, "Track link") || txt(d.song_link) : "";
  const row = [
    stamp(now), sheetTime(slot), "Not yet", txt(d.artist_first), txt(d.artist_last), age, txt(d.artist_gender),
    fileCell("headshot"), fileCell("resume"), txt(d.artist_shirt), txt(d.artist_pants), dob, txt(d.artist_school), txt(d.artist_grade),
    txt(d.parent_first), txt(d.parent_last), txt(d.parent_phone), txt(d.email), txt(d.address), "'" + String(d.zip || "").trim(),
    txt(d.conflicts), txt(d.experience), txt(d.heard),
    notChosen ? "Not chosen yet" : txt(d.song_title), track, notChosen ? "" : "'" + String(d.song_start || "").trim(),
    notChosen ? "" : "'" + String(d.song_stop || "").trim(), notChosen ? "" : txt(d.song_notes),
    txt(d.artist_email), txt(d.artist_phone), regId,
  ].map((v) => (v === "'" ? "" : v));
  try { await appendRow(g.sheet, TAB, row); } catch (e) { errors.push(`sheet: ${e.message}`); }
  return { files, row, errors };
}

/** After a family picks a new time from their email link. */
export async function updateTime(show, regId, slot) {
  const r = await findRow(show.google.sheet, TAB, ID_COL, regId);
  if (!r) throw new Error("registration not found in sheet");
  await setCell(show.google.sheet, TAB, `B${r}`, sheetTime(slot));
}

/** After the day-before reminder goes out. */
export async function markReminded(show, regId, now = Date.now()) {
  const r = await findRow(show.google.sheet, TAB, ID_COL, regId);
  if (r) await setCell(show.google.sheet, TAB, `C${r}`, "Sent " + stamp(now).split(" ")[0]);
}
