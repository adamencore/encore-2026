"""Encore cast cards, 1080x1920 story size, on the Peter Pan Jr. cast card template.

Layout (from the Peter Pan card): headshot on top with rounded bottom corners,
then "<presenter> PRESENTS", the show logo, COME SEE, the first name, the cast,
the dates, the venue line, and a full-width bar "get tickets @ ENCOREPA.ORG".

Each show uses only its own branding:
  lm: Little Mermaid  underwater art, cream logo, sea-glass aqua accents, encore! presents
  bl: Bright Lights   Aspire teal dot pattern, gold logo, pink accents, Aspire presents
"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
REPO = "/home/claude/encore-2026/"
W, H = 1080, 1920
PH = 850          # photo height
RAD = 64          # photo corner radius

def font(w, size): return ImageFont.truetype(os.path.join(A, f"Mikado-{w}.ttf"), size)

def tint(img, rgb):
    a = img.split()[-1]
    out = Image.new("RGBA", img.size, rgb + (0,)); out.putalpha(a); return out

def trim(img):
    return img.crop(img.getbbox())

THEMES = {
 "lm": dict(
    bg=REPO + "img/shows/little-mermaid/underwater-bg.jpg", bg_focus=(0.5, 0.62), bg_dark=0.28,
    presenter="encore", logo="lm-logo.png", logo_w=760, logo_h=255,
    accent=(143, 216, 214),        # sea glass, the page's --sky
    name=(255, 255, 255), cast=(255, 255, 255),
    bar=(143, 216, 214), bar_text=(8, 32, 31),
    dates="FEB 3\u20136", venue="at the Electric Theater",
    sparkle=(205, 240, 245)),
 "bl": dict(
    bg=REPO + "img/aspire/bright-lights-bg.jpg", bg_focus=(0.5, 0.5), bg_dark=0.12,
    presenter="aspire", logo="bl-logo.png", logo_w=900, logo_h=232,
    accent=(242, 189, 92),         # Bright Lights gold
    name=(255, 255, 255), cast=(246, 166, 160),   # Aspire pink
    bar=(242, 189, 92), bar_text=(38, 38, 38),
    dates="APR 23 & 24", venue="at the Electric Theater",
    sparkle=None),
}

_net = None
def faces(img_bgr):
    global _net
    if _net is None:
        _net = cv2.FaceDetectorYN.create(REPO + "_build/models/face_detection_yunet_2023mar.onnx", "", (320, 320), 0.6)
    h, w = img_bgr.shape[:2]
    s = 640 / max(h, w)
    small = cv2.resize(img_bgr, (int(w * s), int(h * s)))
    _net.setInputSize((small.shape[1], small.shape[0]))
    _, f = _net.detect(small)
    if f is None: return []
    return [(x / s, y / s, fw / s, fh / s, sc) for x, y, fw, fh, *rest, sc in f]

def photo_crop(path, override=None):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    fs = sorted(faces(bgr), key=lambda f: -f[2] * f[3])
    w, h = im.size
    ar = W / PH
    if fs and not override:
        x, y, fw, fh, _ = fs[0]
        # frame like the Peter Pan card: face about 45% of the crop height, eyes a little above centre
        ch = min(h, max(fh / 0.45, fh * 1.6))
        cw = ch * ar
        if cw > w: cw = w; ch = cw / ar
        cx = x + fw / 2; cy = y + fh * 0.52
        left = min(max(cx - cw / 2, 0), w - cw)
        top = min(max(cy - ch * 0.50, 0), h - ch)
    else:
        cw = min(w, h * ar); ch = cw / ar
        left = (w - cw) / 2; top = (h - ch) * (override or 0.25)
    crop = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((W, PH), Image.LANCZOS)
    return crop, bool(fs), (cw < W * 0.75)

def background(t):
    bg = Image.open(t["bg"]).convert("RGB")
    s = max(W / bg.width, (H - PH + 120) / bg.height)
    bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
    fx, fy = t["bg_focus"]
    left = int((bg.width - W) * fx); top = int((bg.height - (H - PH + 120)) * fy)
    panel = bg.crop((left, top, left + W, top + H - PH + 120))
    card = Image.new("RGB", (W, H), (0, 0, 0))
    card.paste(panel, (0, PH - 120))
    if t["bg_dark"]:
        card = Image.blend(card, Image.new("RGB", card.size, (0, 0, 0)), t["bg_dark"])
    return card.convert("RGBA")

def sparkles(card, rgb, seed):
    rng = np.random.default_rng(seed)
    layer = Image.new("RGBA", card.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for _ in range(140):
        x = rng.uniform(40, W - 40); y = rng.uniform(PH + 40, 1780)
        r = rng.choice([1.5, 2, 2.5, 3, 4]); a = int(rng.uniform(60, 170))
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgb + (a,))
    card.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.6)))

def centered(d, base, text, f, fill, track=0, x0=None):
    """Draw text centred on the card with its baseline at `base`."""
    widths = [d.textlength(ch, font=f) for ch in text] if track else [d.textlength(text, font=f)]
    total = sum(widths) + track * (len(text) - 1 if track else 0)
    x = (W - total) / 2 if x0 is None else x0
    if track:
        for ch, cw in zip(text, widths):
            d.text((x, base), ch, font=f, fill=fill, anchor="ls"); x += cw + track
    else:
        d.text((x, base), text, font=f, fill=fill, anchor="ls")
    return total

def fit(d, text, wname, size, maxw):
    while size > 40:
        f = font(wname, size)
        if d.textlength(text, font=f) <= maxw: return f
        size -= 4
    return font(wname, size)

def build(show, first, cast_line, headshot, out, seed=0, crop_override=None):
    t = THEMES[show]
    card = background(t)
    if t["sparkle"]: sparkles(card, t["sparkle"], seed)

    # headshot with rounded bottom corners
    if headshot:
        ph, had_face, small = photo_crop(headshot, crop_override)
    else:
        ph = Image.new("RGB", (W, PH), (20, 20, 20)); had_face, small = False, False
    mask = Image.new("L", (W, PH), 0); md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, -RAD * 2, W - 1, PH - 1), radius=RAD, fill=255)
    card.paste(ph, (0, 0), mask)

    d = ImageDraw.Draw(card)
    # presenter line, centred on y=915
    fpres = font("Bold", 30)
    pw = sum(d.textlength(ch, font=fpres) for ch in "PRESENTS") + 6 * 7
    if t["presenter"] == "encore":
        lg = tint(trim(Image.open(os.path.join(A, "encore.png")).convert("RGBA")), (248, 245, 238))
        lg = lg.resize((285, int(lg.height * 285 / lg.width)), Image.LANCZOS)
        ly = 915 - lg.height // 2 - 4
    else:
        lg = trim(Image.open(os.path.join(A, "aspire-white.png")).convert("RGBA"))
        lg = lg.resize((int(lg.width * 92 / lg.height), 92), Image.LANCZOS)
        ly = 915 - lg.height // 2
    x0 = (W - (lg.width + 26 + pw)) / 2
    card.alpha_composite(lg, (int(x0), ly))
    centered(d, 926, "PRESENTS", fpres, (248, 245, 238), track=6, x0=x0 + lg.width + 26)

    # show logo, fitted in the logo box (y 985 to 1245)
    logo = trim(Image.open(os.path.join(A, t["logo"])).convert("RGBA"))
    s = min(t["logo_w"] / logo.width, t["logo_h"] / logo.height)
    logo = logo.resize((int(logo.width * s), int(logo.height * s)), Image.LANCZOS)
    ytop = (1112 if show == "lm" else 1102) - logo.height // 2
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    shadow.alpha_composite(tint(logo, (0, 0, 0)), ((W - logo.width) // 2, ytop + 6))
    shadow.putalpha(shadow.split()[-1].point(lambda v: v * 0.5))
    card.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    card.alpha_composite(logo, ((W - logo.width) // 2, ytop))
    d = ImageDraw.Draw(card)

    centered(d, 1318, "COME SEE", font("Bold", 60), t["accent"], track=4)
    centered(d, 1478, first.upper(), fit(d, first.upper(), "Black", 170, 960), t["name"])
    centered(d, 1552, cast_line.upper(), font("Bold", 50), t["cast"], track=2)
    centered(d, 1690, t["dates"], font("Black", 118), t["accent"])
    centered(d, 1768, t["venue"], font("Bold", 60), t["accent"])

    # bottom bar
    d.rectangle((0, 1810, W, H), fill=t["bar"])
    f1, f2 = font("Medium", 56), font("Black", 58)
    a, b = "get tickets @ ", "ENCOREPA.ORG"
    total = d.textlength(a, font=f1) + d.textlength(b, font=f2)
    x = (W - total) / 2
    d.text((x, 1885), a, font=f1, fill=t["bar_text"], anchor="ls")
    d.text((x + d.textlength(a, font=f1), 1885), b, font=f2, fill=t["bar_text"], anchor="ls")

    card.convert("RGB").save(out, quality=92)
    return had_face, small

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None, sys.argv[5] if len(sys.argv) > 5 else "/tmp/card.jpg")
