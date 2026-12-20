#!/usr/bin/env python3
"""Keep faces in frame on every cropped photo.

Adam's rule (2026-12-19): photos always center on faces. Any <img> that is
shown with object-fit:cover can lose heads when the box crops it. This script
finds the faces in each photo (OpenCV YuNet, model in _build/models/) and
writes the focal point onto the tag as style="object-position:X% Y%".
For page banners (<div class="pb-ph" style="--pos:...">) it sets --pos.

object-position X% Y% lines up that point of the photo with the same point of
the box, so the focal point is always inside the visible crop, whatever the
box shape at any screen width.

Usage:
  python3 _build/face_focus.py                 # every page in the repo
  python3 _build/face_focus.py blog/x.html ...  # just these pages
  python3 _build/face_focus.py --check          # report, change nothing

Values it writes carry data-focus="auto" and are recomputed on every run, so a
replaced photo is refocused. Any object-position without that marker (or a
banner --pos other than the 50% 35% default) was set by hand and is left
alone; delete it to let the script decide. Photos with no faces, and cutouts with
transparency, are left alone. Results are cached in _build/face_focus.json by file size and
mtime, so reruns are fast.

Run it after building or editing any page with photos (season_2027.py runs
it on its own output).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "_build/models/face_detection_yunet_2023mar.onnx")
CACHE = os.path.join(ROOT, "_build/face_focus.json")
SKIP_DIRS = {"_build", "studio", "node_modules", ".git", "netlify", "team", "onboarding"}
DEFAULT_POS = "50% 35%"

_det = None


def detector():
    global _det
    if _det is None:
        import cv2
        _det = cv2.FaceDetectorYN.create(MODEL, "", (320, 320), 0.75, 0.3, 5000)
    return _det


def find_focus(path):
    """Return (x%, y%) for the faces in an image, or None."""
    import cv2
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    # cutouts and art with transparency are placed whole (object-fit:contain), never cropped
    if im.ndim == 3 and im.shape[2] == 4 and (im[:, :, 3] < 250).mean() > 0.02:
        return None
    if im.ndim == 2:
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    elif im.shape[2] == 4:
        im = cv2.cvtColor(im, cv2.COLOR_BGRA2BGR)
    h, w = im.shape[:2]
    s = min(1.0, 1600 / max(w, h))
    if s < 1:
        im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        h, w = im.shape[:2]
    d = detector(); d.setInputSize((w, h))
    _, faces = d.detect(im)
    if faces is None or len(faces) == 0:
        return None
    # ignore small background faces: keep faces at least 30% the width of the largest (9% the area)
    big = max(f[2] * f[3] for f in faces)
    faces = [f for f in faces if f[2] * f[3] >= big * 0.09]
    wt = [f[2] * f[3] * f[14] for f in faces]
    cx = sum((f[0] + f[2] / 2) * k for f, k in zip(faces, wt)) / sum(wt)
    cy = sum((f[1] + f[3] / 2) * k for f, k in zip(faces, wt)) / sum(wt)
    x = round(min(100, max(0, cx / w * 100)))
    y = round(min(100, max(0, cy / h * 100 - 3)))  # a touch above eye line keeps foreheads
    return [x, y]


def load_cache():
    try:
        return json.load(open(CACHE))
    except Exception:
        return {}


def focus_for(src, cache):
    src = src.split("?")[0]
    if not src.startswith("/img/"):
        return None
    base, ext = os.path.splitext(src)
    cands = [src] + [base + e for e in (".jpg", ".jpeg", ".png", ".webp") if e != ext]
    path = next((os.path.join(ROOT, c.lstrip("/")) for c in cands if os.path.exists(os.path.join(ROOT, c.lstrip("/")))), None)
    if not path or path.endswith(".svg"):
        return None
    st = os.stat(path); key = os.path.relpath(path, ROOT); sig = f"{st.st_size}:{int(st.st_mtime)}"
    hit = cache.get(key)
    if hit and hit.get("sig") == sig:
        return hit.get("focus")
    f = find_focus(path)
    cache[key] = {"sig": sig, "focus": f}
    return f


IMG = re.compile(r"<img\b[^>]*>", re.I)
BANNER = re.compile(r'(<div class="pb-ph"[^>]*?)style="--pos:([^"]*)"([^>]*>)(.*?<img\b[^>]*\bsrc="([^"]+)")', re.S)
AUTO = ' data-focus="auto"'


def process(html, cache, stats):
    # banners first: set --pos on the wrapper when it is still the default
    def ban(m):
        auto = 'data-focus="auto"' in m.group(0).split(">")[0]
        if m.group(2).strip() != DEFAULT_POS and not auto:
            stats["kept"] += 1; return m.group(0)
        f = focus_for(m.group(5), cache)
        if not f:
            return m.group(0)
        stats["set"] += 1
        head = m.group(1).replace(AUTO, "")
        return f'{head}style="--pos:{f[0]}% {f[1]}%"{AUTO}{m.group(3).replace(AUTO, "")}{m.group(4)}'
    html = BANNER.sub(ban, html)

    def one(m):
        tag = m.group(0)
        if 'data-focus="auto"' in tag:  # ours: recompute, the photo may have changed
            tag = re.sub(r'object-position:[^;"]*;?', "", tag).replace(AUTO, "").replace(' style=""', "")
        elif "object-position" in tag:
            stats["kept"] += 1; return tag
        sm = re.search(r'\bsrc="([^"]+)"', tag)
        if not sm:
            return tag
        f = focus_for(sm.group(1), cache)
        if not f:
            return tag
        stats["set"] += 1
        val = f"object-position:{f[0]}% {f[1]}%"
        if re.search(r'\bstyle="', tag):
            tag = re.sub(r'\bstyle="', f'style="{val};', tag, count=1)
        else:
            tag = tag[:4] + f' style="{val}"' + tag[4:]
        return tag[:4] + AUTO + tag[4:]
    # don't touch tags inside banners (their wrapper carries --pos)
    out, last = [], 0
    for b in re.finditer(r'<div class="pb-ph".*?</div>', html, re.S):
        out.append(IMG.sub(one, html[last:b.start()])); out.append(b.group(0)); last = b.end()
    out.append(IMG.sub(one, html[last:]))
    return "".join(out)


def pages(args):
    if args:
        return [os.path.join(ROOT, a) if not os.path.isabs(a) else a for a in args]
    found = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
        found += [os.path.join(d, f) for f in files if f.endswith(".html")]
    return sorted(found)


def main(argv):
    check = "--check" in argv
    args = [a for a in argv if not a.startswith("--")]
    cache = load_cache(); changed = 0; stats = {"set": 0, "kept": 0}
    for p in pages(args):
        src = open(p, encoding="utf-8").read()
        new = process(src, cache, stats)
        if new != src:
            changed += 1
            if check:
                print("would change", os.path.relpath(p, ROOT))
            else:
                open(p, "w", encoding="utf-8").write(new)
    json.dump(cache, open(CACHE, "w"), indent=0, sort_keys=True)
    print(f"face_focus: {changed} pages {'to change' if check else 'changed'}, "
          f"{stats['set']} photos focused on faces, {stats['kept']} hand-set left alone")


if __name__ == "__main__":
    main(sys.argv[1:])
