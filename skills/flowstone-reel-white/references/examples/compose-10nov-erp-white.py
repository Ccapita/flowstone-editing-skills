#!/usr/bin/env python3
"""Final composite, „Un singur sistem pentru firma ta (ERP)” (10 nov, white popout).
Modes (edit/modes.json, written by cards/gen.py): face / split / full / broll. Every mode change sits on one of his stops:
face→split: the full-screen face shrinks into the rounded frame (head pops out above it) · split→face: the frame grows ·
split→full: the frame drops out · full→split / broll→split: the frame rises back · full→face: the screen is thrown at the
camera and uncovers his face (zoom-through) · split→broll: hard cut.
face: video full screen, slow push, punches and kicks from lucru/wall.py, wall text behind him (seg/masks, curtain removed).
Captions (6 nov two-tier style): line 1 plain words, Montserrat Black, each word pops when spoken; line 2 the keyword, Black
Italic, bigger, gradient (red for pain). WHITE ink + navy halo where they sit on his black T-shirt (face / split / broll),
navy ink + white halo on the white plate (full).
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
MODES, HOOK_END, TOTAL = MJ["modes"], MJ["hook_end"], MJ["total"]
WORDS = json.load(open("edit/words.json"))["words"]
B = MJ["bounds"]
WALL = Wall(WORDS, {"hook_end": HOOK_END, "b3": B[3]})
S_SPLIT = 0.82
FR = (97, 1000, 983, 1880); RAD = 40
OX_SPLIT = 97
OY_SPLIT = round(905 - 763 * S_SPLIT)            # median head-top src 763 (seg/masks) lands at y 905, ~95 px above the frame
Y1, Y2 = 1400, 1500                              # caption rows (under his chin in face and split)
FACE_IN, FULL_IN, ZOOM_IN = 0.24, 0.28, 0.24
FOCUS = (540, 1000)
NAVY, WHITE, RED = (11, 15, 23), (255, 255, 255), (255, 84, 112)
STOPS = [(0.0, (40, 140, 245)), (0.45, (60, 108, 240)), (1.0, (136, 40, 222))]          # on the white plate
STOPS_D = [(0.0, (25, 228, 248)), (0.5, (96, 146, 255)), (1.0, (184, 120, 255))]        # on the black T-shirt
BROLL = next((a, b) for m, a, b in MODES if m == "broll")
BROLL_SRC = 1.0                                   # best-motion slice of broll/raw.mp4 starts here

def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, MODES[-1][0], MODES[-1][1], MODES[-1][2]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def ease_in(p): p = clamp(p); return p * p * p
def back(p, s=1.9): p = clamp(p); p -= 1; return 1 + p * p * ((s + 1) * p + s)
def lerp(a, b, p): return a + (b - a) * p
def wob(v, amp=0.06, f=28, k=0.08): return 1 + amp * math.exp(-v / k) * math.cos(v * f) if v >= 0 else 1
def gc(u, stops):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return stops[-1][1]

# ---------------------------------------------------------------- face geometry
def base_zoom(t):
    k, m, a, b = mode_at(t)
    if t < HOOK_END: return 1.0                    # the hook's own push is in WALL.camera
    amp = 0.08 if a >= B[13] - 0.01 else 0.04      # „Tu ce ai vrea…”: closer, slower push
    return 1.0 + amp * clamp((t - a) / max(0.5, b - a))
def face_geom(t):
    z, dx, dy = WALL.camera(t)
    sc = base_zoom(t) * z
    return dict(rect=(0, 0, W_, H), s=sc, ox=FOCUS[0] * (1 - sc) + dx, oy=FOCUS[1] * (1 - sc) + dy, rad=0, pop=0.0, shadow=0.0, ty=0.0)
SPLIT = dict(rect=FR, rad=RAD, s=S_SPLIT, ox=OX_SPLIT, oy=OY_SPLIT, pop=1.0, shadow=1.0, ty=0.0)
def cam2scr_at(t):
    g = face_geom(t)
    return lambda x, y: (x * g["s"] + g["ox"], y * g["s"] + g["oy"], g["s"])

def geometry(t):
    """-> geometry dict, or None when no video is on screen (full / broll)."""
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k > 0 else None
    nxt = MODES[k + 1][0] if k + 1 < len(MODES) else None
    if m == "split":
        if prev == "face" and t < a + FACE_IN:      # the full-screen face shrinks into the frame
            p = ease((t - a) / FACE_IN); f0 = face_geom(a - 1 / FPS)
            r = tuple(round(lerp(x, y, p)) for x, y in zip((0, 0, W_, H), FR))
            return dict(rect=r, rad=round(lerp(0, RAD, p)), s=lerp(f0["s"], S_SPLIT, p), ox=lerp(f0["ox"], OX_SPLIT, p),
                        oy=lerp(f0["oy"], OY_SPLIT, p), pop=1.0 if p > 0.92 else 0.0, shadow=p, ty=0.0)
        if prev in ("full", "broll") and t < a + FULL_IN:   # the frame rises back from below
            p = ease((t - a) / FULL_IN)
            return {**SPLIT, "ty": lerp(1000, 0, p), "pop": 1.0 if p > 0.92 else 0.0}   # no ghost head while the frame moves
        if nxt == "full" and t > b - FULL_IN:       # the frame drops out before the full beat
            p = ease_in((t - (b - FULL_IN)) / FULL_IN)
            return {**SPLIT, "ty": lerp(0, 1000, p), "pop": 1.0 if p < 0.05 else 0.0}
        return SPLIT
    if m in ("full", "broll"): return None
    if prev == "split" and t < a + FACE_IN:          # the frame grows into the full screen
        p = ease((t - a) / FACE_IN); f1 = face_geom(t)
        r = tuple(round(lerp(x, y, p)) for x, y in zip(FR, (0, 0, W_, H)))
        return dict(rect=r, rad=round(lerp(RAD, 0, p)), s=lerp(S_SPLIT, f1["s"], p), ox=lerp(OX_SPLIT, f1["ox"], p),
                    oy=lerp(OY_SPLIT, f1["oy"], p), pop=1.0 if p < 0.08 else 0.0, shadow=1 - p, ty=0.0)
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
    x0, y0, x1, y1 = g["rect"]; ty = round(g.get("ty", 0))
    y0 += ty; y1 += ty
    sw, shh = max(1, round(W_ * g["s"])), max(1, round(H * g["s"]))
    v = vid if abs(g["s"] - 1) < 1e-4 else vid.resize((sw, shh), Image.BILINEAR)
    cx0, cy0 = round(x0 - g["ox"]), round(y0 - ty - g["oy"])
    crop = v.crop((cx0, cy0, cx0 + (x1 - x0), cy0 + (y1 - y0)))
    if g["shadow"] > 0: base.alpha_composite(fade(drop_shadow((x0, y0, x1, y1), g["rad"]), g["shadow"]))
    m = rmask(x1 - x0, y1 - y0, g["rad"]) if g["rad"] > 0 else Image.new("L", (x1 - x0, y1 - y0), 255)
    base.paste(crop.convert("RGBA"), (x0, y0), m)
    if g["pop"] > 0 and msk is not None:          # head popout above the frame line
        top = 240
        mm = msk if abs(g["s"] - 1) < 1e-4 else msk.resize((sw, shh), Image.BILINEAR)
        sy0 = max(0, cy0 - top); lip = 6
        region = v.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).convert("RGBA")
        ma = mm.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).point(lambda q: 0 if q < 40 else min(255, int(q * g["pop"])))
        region.putalpha(ma)
        base.alpha_composite(region, (x0 - 40, y0 - (cy0 - sy0)))
    return base

# the curtain on the left sometimes enters the matte (frames ~55-65): cut it out
yy, xx = np.mgrid[0:H, 0:W_]
CURTAIN = ((xx < 240 * (yy - 120) / 1200 + 24) & (yy < 1350)).astype(np.float32)
def load_mask(i, nm):
    a = np.asarray(Image.open(f"seg/masks/{min(i + 1, nm):05d}.png").convert("L")).astype(np.float32)
    return Image.fromarray((a * (1 - CURTAIN)).astype(np.uint8))

# ---------------------------------------------------------------- captions
_F = {}
def font(path, n):
    if (path, n) not in _F:
        f = ImageFont.truetype(path, n); f.set_variation_by_axes([900]); _F[(path, n)] = f
    return _F[(path, n)]
PAD = 40
def text_img(txt, F, ink, halo, stops):
    """-> (RGBA with halo, glyph mask L). ink: rgb tuple | 'grad' | 'red'."""
    bb = F.getbbox(txt, anchor="ls"); asc, desc = F.getmetrics()
    w, h = bb[2] - bb[0] + 2 * PAD, asc + desc + 2 * PAD
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((PAD - bb[0], PAD + asc), txt, font=F, fill=255, anchor="ls")
    k = 0.85 if halo == NAVY else 0.8
    hl = Image.new("RGBA", (w, h), halo + (0,)); hl.putalpha(m.point(lambda q: int(q * k)))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out = Image.alpha_composite(out, hl.filter(ImageFilter.GaussianBlur(13)))
    out = Image.alpha_composite(out, hl.filter(ImageFilter.GaussianBlur(5)))
    if ink == "grad":
        row = Image.new("RGB", (w, 1))
        for x in range(w): row.putpixel((x, 0), gc(clamp((x - PAD) / max(1, w - 2 * PAD)), stops))
        fill = row.resize((w, h)).convert("RGBA")
    else:
        fill = Image.new("RGBA", (w, h), (RED if ink == "red" else ink) + (255,))
    fill.putalpha(m)
    return Image.alpha_composite(out, fill), m
UP, IT = "fonts/MontUp.ttf", "fonts/MontIt.ttf"
def clean(s): return s.rstrip(",.;:!?").upper()
class Chunk:
    def __init__(self, i0, i1, nk, col, a, b, mode):
        self.a, self.b = a, b
        dark = mode != "full"                      # on his black T-shirt / the B-roll: white ink, navy halo
        ink, halo, stops = (WHITE, NAVY, STOPS_D) if dark else (NAVY, WHITE, STOPS)
        kw_halo = NAVY if dark else WHITE
        ws = WORDS[i0:i1 + 1]; plain, kw = ws[:len(ws) - nk], ws[len(ws) - nk:]
        self.words = []
        if plain:
            size = 64
            while True:
                F = font(UP, size); sp = F.getlength(" ")
                widths = [F.getlength(clean(w["text"])) for w in plain]
                tot = sum(widths) + sp * (len(plain) - 1)
                if tot <= 980 or size <= 44: break
                size -= 4
            x = 540 - tot / 2
            for w, wd in zip(plain, widths):
                im, _ = text_img(clean(w["text"]), F, ink, halo, stops)
                bb = F.getbbox(clean(w["text"]), anchor="ls")
                self.words.append((im, x + bb[0] - PAD, w["start"])); x += wd + sp
        self.kw = None
        if kw:
            size = 112
            txt = " ".join(clean(w["text"]) for w in kw)
            while font(IT, size).getlength(txt) > 980 and size > 64: size -= 4
            im, m = text_img(txt, font(IT, size), "grad" if col == "grad" else "red", kw_halo, stops)
            self.kw = (im, np.asarray(m).astype(np.float32) / 255, kw[0]["start"] - 0.03)
        self.y2 = Y2 if plain else Y1 + 30         # a lone keyword sits in the middle of the two rows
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
                base.alpha_composite(ci, (round(540 - ci.width / 2), round(self.y2 - ci.height / 2)))

CAP = json.load(open("edit/cap.json"))["chunks"]
CH = []
for k, (i0, i1, nk, col) in enumerate(CAP):
    a = WORDS[i0]["start"] - 0.04
    b = (WORDS[CAP[k + 1][0]]["start"] - 0.04) if k + 1 < len(CAP) else TOTAL
    b = min(b, WORDS[i1]["end"] + 0.6, TOTAL)
    CH.append(Chunk(i0, i1, nk, col, a, b, mode_at(WORDS[i0]["start"])[1]))
json.dump([[round(c.a, 2), round(c.b, 2)] for c in CH], open("edit/chunks.json", "w"))
if os.environ.get("CHUNKS_ONLY"): sys.exit(0)

# ---------------------------------------------------------------- frame loop
def reader(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, bufsize=W_ * H * 3 * 2)
rb, last_rb = None, None
def broll_frame(t):
    """B-roll: the slice of broll/raw.mp4, cover-scaled, with a slow push."""
    global rb, last_rb
    if rb is None:
        rb = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{BROLL_SRC + max(0, t - BROLL[0]):.3f}", "-i", "broll/raw.mp4",
                               "-vf", f"fps={FPS},scale={W_}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W_ * H * 3 * 2)
    b = rb.stdout.read(W_ * H * 3)
    if len(b) == W_ * H * 3: last_rb = b
    im = Image.frombytes("RGB", (W_, H), last_rb)
    z = 1.0 + 0.06 * ease((t - BROLL[0]) / (BROLL[1] - BROLL[0]))
    zw, zh = round(W_ * z), round(H * z); big = im.resize((zw, zh), Image.BILINEAR)
    ox, oy = (zw - W_) // 2, round((zh - H) * 0.45)
    return big.crop((ox, oy, ox + W_, oy + H)).convert("RGBA")

ZOOMS = [a for k, (m, a, b) in enumerate(MODES) if m == "face" and k > 0 and MODES[k - 1][0] == "full"]   # full → face starts
rc, rv = reader("cards/cards_all.mp4"), reader("edit/cutF.mp4")
N = int(round(TOTAL * FPS))
LIMIT = float(os.environ.get("UNTIL", "0")) or None
START = float(os.environ.get("FROM", "0"))
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H}", "-r", str(FPS), "-i", "-",
                        "-ss", f"{START}", "-i", "edit/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
FB = W_ * H * 3
NM = len(os.listdir("seg/masks"))
last_vb, last_cb, last_full = None, None, None
for i in range(N):
    t = i / FPS
    if LIMIT and t > LIMIT: break
    cb = rc.stdout.read(FB); vb = rv.stdout.read(FB)
    if len(vb) < FB: vb = last_vb
    if len(cb) < FB: cb = last_cb
    last_vb, last_cb = vb, cb
    in_broll = BROLL[0] <= t < BROLL[1]
    if in_broll and t >= START - 1: br = broll_frame(t)
    k_, m_, a_, b_ = mode_at(t)
    if m_ == "full" and t >= START - 1: last_full = Image.frombytes("RGB", (W_, H), cb)
    if t < START: continue
    plate = Image.frombytes("RGB", (W_, H), cb).convert("RGBA")
    vid = Image.frombytes("RGB", (W_, H), vb)
    if in_broll:
        base = br
    else:
        g = geometry(t)
        if g is None:
            base = plate
        else:
            need = g["pop"] > 0 or (WALL.active(t) and g["rect"] == (0, 0, W_, H)) or WALL.active(t)
            msk = load_mask(i, NM) if need else None
            if WALL.active(t): vid = WALL.composite(t, vid, msk)
            base = layer_video(plate, vid, msk, g)
        for za in ZOOMS:                             # full → face: the last full screen is thrown at the camera
            if za <= t < za + ZOOM_IN and last_full is not None:
                p = (t - za) / ZOOM_IN; s = 1 + 1.6 * ease_in(p) + 0.35 * p
                sc = last_full.resize((round(W_ * s), round(H * s)), Image.BILINEAR)
                cx, cy = (sc.width - W_) // 2, round((sc.height - H) * 0.42)
                ov = sc.crop((cx, cy, cx + W_, cy + H)).convert("RGBA")
                base.alpha_composite(fade(ov, (1 - p) ** 2.4))   # gone fast: never a ghost card over his face
        ov = WALL.overlay(t, cam2scr_at(WALL.FLY0 if t < HOOK_END + 0.3 else B[3] - 0.13))
        if ov is not None: base.alpha_composite(ov)
    for c in CH:
        if c.a <= t < c.b: c.draw(base, t); break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 150 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
