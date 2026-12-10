#!/usr/bin/env python3
"""Final composite, „Ce sunt automatizările” (6 nov, white popout).
Modes (edit/modes.json, from cards/gen.py): face / split.
face: video full screen (slow push per segment, punches, wall text behind him from lucru/wall.py) · hook (t < HOOK_END)
on the wall · HOOK_END..RW_END: the tape rewinds (cached hook frames played backwards + VHS look) · split: brand-tinted
drop shadow + rounded frame + head popout, cards above.
Captions (Codrin, 6 nov): fixed, centred under the chin. Line 1 = the plain words, Montserrat Black upright, navy, each
word pops when spoken. Line 2 = the keyword ending the group, Montserrat Black Italic, bigger, logo gradient (red for
pain), slams in on its word and a light runs through it once.
Usage: python compose.py <out.mp4>   (FROM=20 UNTIL=30 for a test)
"""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "lucru")
from wall import Wall

OUT = sys.argv[1]
W_, H, FPS = 1080, 1920, 30
MJ = json.load(open("edit/modes.json"))
MODES, HOOK_END, RW_END, TOTAL = MJ["modes"], MJ["hook_end"], MJ["rw_end"], MJ["total"]
WORDS = json.load(open("edit/words.json"))["words"]
def T(i): return WORDS[i]["start"]
WALL = Wall(WORDS, {"hook_end": HOOK_END, "map1": MODES[3][1], "cta": MODES[7][1]})
FR = (40, 1000, 1040, 1880); RAD = 40
S_SPLIT, OX_SPLIT = 1000 / 1080, 40
OY_SPLIT = round(905 - 775 * S_SPLIT)           # median head-top src 775 (seg/masks) lands at y 905, ~95 px above the frame
Y1, Y2 = 1360, 1462                              # caption rows
FACE_IN = 0.24
PUNCH = [T(31) - 0.02, T(117) - 0.02, T(141) - 0.02]   # „nu înțelegi”, „măcar”, „zeci”
FOCUS = (560, 1000)
NAVY = (11, 15, 23)
STOPS = [(0.0, (40, 140, 245)), (0.45, (60, 108, 240)), (1.0, (136, 40, 222))]
RED = (236, 58, 88)

def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, MODES[-1][0], MODES[-1][1], MODES[-1][2]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def ease_io(p): p = clamp(p); return 3 * p * p - 2 * p * p * p
def back(p, s=1.9): p = clamp(p); p -= 1; return 1 + p * p * ((s + 1) * p + s)
def lerp(a, b, p): return a + (b - a) * p
def wob(v, amp=0.06, f=28, k=0.08): return 1 + amp * math.exp(-v / k) * math.cos(v * f) if v >= 0 else 1
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

def bump(t):
    for p in PUNCH:
        if p <= t < p + 0.6:
            u = t - p
            return 1 + 0.06 * (ease(u / 0.1) if u < 0.1 else 1 - ease((u - 0.1) / 0.5))
    return 1.0
def base_zoom(t):
    k, m, a, b = mode_at(t)
    if t < HOOK_END: return 1.0                    # the hook's own push is in WALL.camera
    return 1.0 + 0.035 * clamp((t - a) / max(0.5, b - a))
def face_geom(t):
    z, dx, dy = WALL.camera(t)
    sc = base_zoom(t) * bump(t) * z
    return dict(rect=(0, 0, W_, H), s=sc, ox=FOCUS[0] * (1 - sc) + dx, oy=FOCUS[1] * (1 - sc) + dy, rad=0, pop=0.0, shadow=0.0)
SPLIT = dict(rect=FR, rad=RAD, s=S_SPLIT, ox=OX_SPLIT, oy=OY_SPLIT, pop=1.0, shadow=1.0)

def geometry(t):
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k > 0 else None
    if m == "split":
        if prev == "face" and t < a + FACE_IN:      # the full-screen face shrinks into the frame
            p = ease((t - a) / FACE_IN); f0 = face_geom(a - 1 / FPS) if a > RW_END + 0.01 else face_geom(0.0)
            r = tuple(round(lerp(x, y, p)) for x, y in zip((0, 0, W_, H), FR))
            return dict(rect=r, rad=round(lerp(0, RAD, p)), s=lerp(f0["s"], S_SPLIT, p), ox=lerp(f0["ox"], OX_SPLIT, p),
                        oy=lerp(f0["oy"], OY_SPLIT, p), pop=1.0 if p > 0.92 else 0.0, shadow=p)
        return SPLIT
    if prev == "split" and t < a + FACE_IN:          # the frame grows into the full screen
        p = ease((t - a) / FACE_IN); f1 = face_geom(t)
        r = tuple(round(lerp(x, y, p)) for x, y in zip(FR, (0, 0, W_, H)))
        return dict(rect=r, rad=round(lerp(RAD, 0, p)), s=lerp(S_SPLIT, f1["s"], p), ox=lerp(OX_SPLIT, f1["ox"], p),
                    oy=lerp(OY_SPLIT, f1["oy"], p), pop=1.0 if p < 0.08 else 0.0, shadow=1 - p)
    return face_geom(t)

_mask_cache, _shadow_cache = {}, {}
def rmask(w, h, r):
    key = (w, h, r)
    if key not in _mask_cache:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); _mask_cache[key] = m
    return _mask_cache[key]
def drop_shadow(rect, r):
    key = (rect, r)
    if key not in _shadow_cache:
        x0, y0, x1, y1 = rect
        sh = Image.new("RGBA", (W_, H + 1200), (0, 0, 0, 0))
        for col, a, blur, dy, grow in (((60, 108, 240), 40, 46, 22, 10), ((11, 15, 23), 90, 22, 14, 0)):
            m = Image.new("L", sh.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([x0 - grow, y0 + dy - grow, x1 + grow, y1 + dy + grow], r + grow, fill=a)
            layer = Image.new("RGBA", sh.size, col + (0,)); layer.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
            sh = Image.alpha_composite(sh, layer)
        _shadow_cache[key] = sh.crop((0, 0, W_, H))
    return _shadow_cache[key]
def fade(im, k):
    if k >= 1: return im
    a = np.array(im); a[..., 3] = (a[..., 3] * k).astype(np.uint8); return Image.fromarray(a)

def layer_video(base, vid, msk, g):
    x0, y0, x1, y1 = g["rect"]
    sw, shh = max(1, round(W_ * g["s"])), max(1, round(H * g["s"]))
    v = vid if abs(g["s"] - 1) < 1e-4 else vid.resize((sw, shh), Image.BILINEAR)
    cx0, cy0 = round(x0 - g["ox"]), round(y0 - g["oy"])
    crop = v.crop((cx0, cy0, cx0 + (x1 - x0), cy0 + (y1 - y0)))
    if g["shadow"] > 0: base.alpha_composite(fade(drop_shadow((x0, y0, x1, y1), g["rad"]), g["shadow"]))
    m = rmask(x1 - x0, y1 - y0, g["rad"]) if g["rad"] > 0 else Image.new("L", (x1 - x0, y1 - y0), 255)
    base.paste(crop.convert("RGBA"), (x0, y0), m)
    if g["pop"] > 0 and msk is not None:          # head popout above the frame line
        top = 230
        mm = msk if abs(g["s"] - 1) < 1e-4 else msk.resize((sw, shh), Image.BILINEAR)
        sy0 = max(0, cy0 - top); lip = 4
        region = v.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).convert("RGBA")
        ma = mm.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).point(lambda q: 0 if q < 40 else min(255, int(q * g["pop"])))
        region.putalpha(ma)
        base.alpha_composite(region, (x0 - 40, y0 - (cy0 - sy0)))
    return base

# ---------------------------------------------------------------- the rewind (VHS look on the cached hook frames)
RW0, RW1 = int(round(HOOK_END * FPS)), int(round(RW_END * FPS))
def rw_src(i):
    p = (i - RW0) / max(1, RW1 - RW0)
    return max(0, min(RW0 - 1, int(round(HOOK_END * (1 - ease_io(p)) * FPS))))
RW_NEED = {rw_src(i) for i in range(RW0, RW1)}
yy = np.arange(H)[:, None]
SCAN = np.where(yy % 4 < 2, 1.0, 0.86).astype(np.float32)
def chip_rw():
    im = Image.new("RGBA", (200, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 199, 91], 30, fill=NAVY + (225,))
    for x in (54, 104):
        d.polygon([(x + 40, 22), (x + 40, 70), (x, 46)], fill=(255, 255, 255, 255))
    return im
CHIP_RW = chip_rw()
def rewind_fx(im, i):
    p = (i - RW0) / max(1, RW1 - RW0)
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    g = a.mean(axis=2, keepdims=True); a = a * 0.72 + g * 0.28
    a[..., 0] = np.roll(a[..., 0], 9, axis=1); a[..., 2] = np.roll(a[..., 2], -9, axis=1)
    rng = np.random.default_rng(i)
    for _ in range(4):                               # tracking bands
        y0 = int(rng.integers(0, H - 160)); hh = int(rng.integers(30, 150)); dx = int(rng.integers(-46, 46))
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], dx, axis=1) * 1.06
    a *= SCAN[..., None]
    a = a * 0.94 + rng.normal(0, 7, a.shape[:2])[..., None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    k = clamp(p * 6) * clamp((1 - p) * 8)
    out.alpha_composite(fade(CHIP_RW, k), (540 - CHIP_RW.width // 2, 1380 - CHIP_RW.height // 2))
    return out

# ---------------------------------------------------------------- captions
_F = {}
def font(path, n):
    if (path, n) not in _F:
        f = ImageFont.truetype(path, n); f.set_variation_by_axes([900]); _F[(path, n)] = f
    return _F[(path, n)]
PAD = 40
def text_img(txt, F, ink):
    """-> (RGBA with white halo, glyph mask L). ink: rgb tuple | 'grad' | 'red'."""
    bb = F.getbbox(txt, anchor="ls"); asc, desc = F.getmetrics()
    w, h = bb[2] - bb[0] + 2 * PAD, asc + desc + 2 * PAD          # same box + baseline for every word of a line
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((PAD - bb[0], PAD + asc), txt, font=F, fill=255, anchor="ls")
    hl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); hl.putalpha(m.point(lambda q: int(q * 0.8)))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out = Image.alpha_composite(out, hl.filter(ImageFilter.GaussianBlur(13)))
    out = Image.alpha_composite(out, hl.filter(ImageFilter.GaussianBlur(5)))
    if ink == "grad":
        row = Image.new("RGB", (w, 1))
        for x in range(w): row.putpixel((x, 0), gc(clamp((x - PAD) / max(1, w - 2 * PAD))))
        fill = row.resize((w, h)).convert("RGBA")
    else:
        fill = Image.new("RGBA", (w, h), (RED if ink == "red" else ink) + (255,))
    fill.putalpha(m)
    return Image.alpha_composite(out, fill), m
UP, IT = "fonts/MontUp.ttf", "fonts/MontIt.ttf"
def clean(s): return s.rstrip(",.;:!?").upper()
class Chunk:
    def __init__(self, i0, i1, nk, col, a, b):
        self.a, self.b = a, b
        ws = WORDS[i0:i1 + 1]; plain, kw = ws[:len(ws) - nk], ws[len(ws) - nk:]
        self.words = []                              # line 1: (img, x_left, start)
        if plain:
            size = 64
            while True:
                F = font(UP, size); sp = F.getlength(" ")
                widths = [F.getlength(clean(w["text"])) for w in plain]
                tot = sum(widths) + sp * (len(plain) - 1)
                if tot <= 1000 or size <= 44: break
                size -= 4
            x = 540 - tot / 2
            for w, wd in zip(plain, widths):
                im, _ = text_img(clean(w["text"]), F, NAVY)
                bb = F.getbbox(clean(w["text"]), anchor="ls")
                self.words.append((im, x + bb[0] - PAD, w["start"])); x += wd + sp
        self.kw = None
        if kw:
            size = 112
            txt = " ".join(clean(w["text"]) for w in kw)
            while font(IT, size).getlength(txt) > 1000 and size > 70: size -= 4
            im, m = text_img(txt, font(IT, size), "grad" if col == "grad" else "red")
            self.kw = (im, np.asarray(m).astype(np.float32) / 255, kw[0]["start"] - 0.03)
    def draw(self, base, t):
        out_k = clamp((self.b - t) / 0.07)
        for im, xl, s0 in self.words:
            v = t - (s0 - 0.02)
            if v < 0: continue
            p = clamp(v / 0.13); sc = lerp(0.78, 1.0, back(p)); al = clamp(v / 0.06) * out_k
            ci = im if abs(sc - 1) < 0.003 else im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            if al < 0.999: ci = fade(ci, al)
            cx, cy = xl + im.width / 2, Y1 + 18 * (1 - ease(p))
            base.alpha_composite(ci, (round(cx - ci.width / 2), round(cy - ci.height / 2)))
        if self.kw:
            im, gm, s0 = self.kw; v = t - s0
            if v >= 0:
                sc = lerp(1.42, 1.0, ease(v / 0.13)) * wob(v - 0.13, 0.06)
                ci = im
                if 0.14 <= v < 0.62:                 # one light runs through the word
                    a = np.asarray(im).astype(np.float32)
                    xc = lerp(-0.25, 1.25, (v - 0.14) / 0.48) * im.width
                    xs = np.arange(im.width, dtype=np.float32)[None, :]
                    band = np.exp(-((xs - xc - (np.arange(im.height)[:, None] - im.height / 2) * 0.35) / (0.09 * im.width)) ** 2) * gm
                    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * (band[..., None] * 0.55)
                    ci = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
                if abs(sc - 1) > 0.003: ci = ci.resize((max(1, round(ci.width * sc)), max(1, round(ci.height * sc))), Image.BILINEAR)
                al = clamp(v / 0.05) * out_k
                if al < 0.999: ci = fade(ci, al)
                base.alpha_composite(ci, (round(540 - ci.width / 2), round(Y2 - ci.height / 2)))

CAP = json.load(open("edit/cap.json"))["chunks"]
CH = []
for k, (i0, i1, nk, col) in enumerate(CAP):
    a = WORDS[i0]["start"] - 0.04
    b = (WORDS[CAP[k + 1][0]]["start"] - 0.04) if k + 1 < len(CAP) else TOTAL
    b = min(b, WORDS[i1]["end"] + 0.6, TOTAL)
    if a < HOOK_END: b = min(b, HOOK_END)            # nothing over the rewind
    CH.append(Chunk(i0, i1, nk, col, a, b))
json.dump([[round(c.a, 2), round(c.b, 2)] for c in CH], open("edit/chunks.json", "w"))
if os.environ.get("CHUNKS_ONLY"): sys.exit(0)

# ---------------------------------------------------------------- frame loop
def reader(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, bufsize=W_ * H * 3 * 2)
rc, rv = reader("cards/cards_all.mp4"), reader("edit/cutF.mp4")
N = int(round(TOTAL * FPS))
LIMIT = float(os.environ.get("UNTIL", "0")) or None
START = float(os.environ.get("FROM", "0"))
if START > 0 and START < RW_END: START = 0.0          # the rewind needs the hook frames
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H}", "-r", str(FPS), "-i", "-",
                        "-ss", f"{START}", "-i", "edit/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
FB = W_ * H * 3
NM = len(os.listdir("seg/masks"))
last_vb, last_cb, cache = None, None, {}
for i in range(N):
    t = i / FPS
    if LIMIT and t > LIMIT: break
    cb = rc.stdout.read(FB); vb = rv.stdout.read(FB)
    if len(vb) < FB: vb = last_vb
    if len(cb) < FB: cb = last_cb
    last_vb, last_cb = vb, cb
    if t < START: continue
    if RW0 <= i < RW1:
        base = rewind_fx(cache[rw_src(i)], i)
    else:
        plate = Image.frombytes("RGB", (W_, H), cb).convert("RGBA")
        vid = Image.frombytes("RGB", (W_, H), vb)
        mp = f"seg/masks/{min(i + 1, NM):05d}.png"
        g = geometry(t)
        msk = Image.open(mp).convert("L") if (g["pop"] > 0 or WALL.active(t)) else None
        if WALL.active(t): vid = WALL.composite(t, vid, msk)
        base = layer_video(plate, vid, msk, g)
        if i in RW_NEED: cache[i] = base.copy()
    for c in CH:
        if c.a <= t < c.b: c.draw(base, t); break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 150 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
