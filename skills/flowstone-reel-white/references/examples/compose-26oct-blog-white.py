#!/usr/bin/env python3
"""Final composite, „Blogul care se scrie singur” (26 oct): white popout reel, navy wall hook. Modes: face / split.

hook (t < HOOK_END): video full frame, wall darkened to the navy plate + the Google search behind him (hook_wall.py)
split: brand-tinted drop shadow + rounded video frame + head popout above the frame line · face: video full screen with
punch-ins; 31.22-34.74 the face darkens with a red vignette and a slow push („dacă n-ai blog”).
Captions 2-3 words, fixed, Montserrat Black Italic: white + navy halo on the hook, the face and the dark plate
(DARK), navy + white halo on the white plate. Keywords in the logo gradient, pain words red.
Usage: python compose.py <out.mp4>  (UNTIL=12 / FROM=30 for a test)
"""
import json, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import hook_wall as HW

OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 30
MODES = json.load(open("edit/modes.json"))
WORDS = json.load(open("edit/words.json"))["words"]
HOOK_END = 3.05
TOTAL = 52.90
DARK = (34.74, 43.48)
SINK = (31.22, 34.74)                           # „dacă n-ai blog”: face darkens + slow push
QUESTION = (43.48, 45.62)                       # „Câte articole ai…”: XL captions
FR = (40, 1000, 1040, 1880); RAD = 40
S_SPLIT, OX_SPLIT = 1000 / 1080, 40
OY_SPLIT = round(905 - 721 * S_SPLIT)           # median head-top src 721 (seg/masks) lands at y 905, ~95 px above the frame
CAP_Y = {"face": 1385, "split": 858}
FACE_IN = 0.24
PUNCH = [WORDS[147]["start"], WORDS[152]["start"]]   # face punch-ins: „articole”, „site-ul”
FOCUS = (560, 960)
FONT = "fonts/Montserrat-Italic[wght].ttf"
NAVY = (11, 15, 23)
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]

def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, MODES[-1][0], MODES[-1][1], MODES[-1][2]
def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def lerp(a, b, p): return a + (b - a) * p
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]
def bump(t):
    for p in PUNCH:
        if p - 0.02 <= t < p + 0.6:
            u = t - p + 0.02
            return 1 + 0.07 * (ease(u / 0.1) if u < 0.1 else 1 - ease((u - 0.1) / 0.5))
    return 1.0
def sink(t):
    """0..1 darkening / push progress inside SINK."""
    return ease((t - SINK[0] - 0.05) / 1.4) if SINK[0] <= t < SINK[1] else 0.0

def scaled(sc, f=(W / 2, H / 2)):
    return dict(rect=(0, 0, W, H), s=sc, ox=f[0] * (1 - sc), oy=f[1] * (1 - sc), alpha=1.0, rad=0, pop=0.0, ty=0.0, shadow=0.0)

def geometry(t):
    """-> dict(rect, rad, s, ox, oy, alpha, pop, ty, shadow)."""
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k > 0 else None
    split = dict(rect=FR, rad=RAD, s=S_SPLIT, ox=OX_SPLIT, oy=OY_SPLIT, alpha=1.0, pop=1.0, ty=0.0, shadow=1.0)
    if m == "split":
        if prev == "face" and t < a + FACE_IN:      # the full-screen face shrinks into the frame (from wherever the face was)
            p = ease((t - a) / FACE_IN)
            f0 = face_geom(a - 1 / FPS)
            r = tuple(round(lerp(x, y, p)) for x, y in zip((0, 0, W, H), FR))
            return dict(rect=r, rad=round(lerp(0, RAD, p)), s=lerp(f0["s"], S_SPLIT, p), ox=lerp(f0["ox"], OX_SPLIT, p),
                        oy=lerp(f0["oy"], OY_SPLIT, p), alpha=1.0, pop=max(0, p * 3 - 2), ty=0.0, shadow=p)
        return split
    if prev == "split" and t < a + FACE_IN:          # the frame grows into the full screen
        p = ease((t - a) / FACE_IN)
        r = tuple(round(lerp(x, y, p)) for x, y in zip(FR, (0, 0, W, H)))
        return dict(rect=r, rad=round(lerp(RAD, 0, p)), s=lerp(S_SPLIT, 1, p), ox=lerp(OX_SPLIT, 0, p),
                    oy=lerp(OY_SPLIT, 0, p), alpha=1.0, pop=max(0, 1 - p * 3), ty=0.0, shadow=1 - p)
    return face_geom(t)
def face_geom(t):
    return scaled(bump(t) * (1 + 0.09 * sink(t)), FOCUS)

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
        sh = Image.new("RGBA", (W, H + 200), (0, 0, 0, 0))
        for col, a, blur, dy, grow in (((60, 108, 240), 40, 46, 22, 10), ((11, 15, 23), 90, 22, 14, 0)):
            m = Image.new("L", (W, H + 200), 0)
            ImageDraw.Draw(m).rounded_rectangle([x0 - grow, y0 + dy - grow, x1 + grow, y1 + dy + grow], r + grow, fill=a)
            layer = Image.new("RGBA", (W, H + 200), col + (0,)); layer.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
            sh = Image.alpha_composite(sh, layer)
        _shadow_cache[key] = sh.crop((0, 0, W, H))
    return _shadow_cache[key]
def fade(im, k):
    if k >= 1: return im
    a = np.array(im); a[..., 3] = (a[..., 3] * k).astype(np.uint8); return Image.fromarray(a)

def layer_video(base, vid, msk, g):
    x0, y0, x1, y1 = g["rect"]; ty = int(round(g["ty"]))
    sw, shh = max(1, round(W * g["s"])), max(1, round(H * g["s"]))
    v = vid if abs(g["s"] - 1) < 1e-4 else vid.resize((sw, shh), Image.BILINEAR)
    cx0, cy0 = round(x0 - g["ox"]), round(y0 - g["oy"])
    crop = v.crop((cx0, cy0, cx0 + (x1 - x0), cy0 + (y1 - y0)))
    if g["shadow"] > 0:
        base.alpha_composite(fade(drop_shadow((x0, y0 + ty, x1, y1 + ty), g["rad"]), g["shadow"]))
    m = rmask(x1 - x0, y1 - y0, g["rad"]) if g["rad"] > 0 else Image.new("L", (x1 - x0, y1 - y0), 255)
    base.paste(crop.convert("RGBA"), (x0, y0 + ty), m)
    if g["pop"] > 0 and msk is not None:          # head popout above the frame line
        top = 230
        mm = msk if abs(g["s"] - 1) < 1e-4 else msk.resize((sw, shh), Image.BILINEAR)
        sy0 = max(0, cy0 - top); lip = 4
        region = v.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).convert("RGBA")
        ma = mm.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip))
        ma = ma.point(lambda q: 0 if q < 40 else min(255, int(q * g["pop"])))
        region.putalpha(ma)
        base.alpha_composite(region, (x0 - 40, y0 + ty - (cy0 - sy0)))
    return base

# the darkening over the face in SINK: navy veil + red vignette, built once
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 900) / 1050) ** 2)
VIG = np.clip((_r - 0.45) / 0.6, 0, 1)[..., None]
def darken(im, k):
    if k <= 0.001: return im
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    a = a * (1 - 0.34 * k) + np.array(NAVY, np.float32) * 0.34 * k
    a = a * (1 - VIG * 0.55 * k) + np.array((120, 18, 36), np.float32) * VIG * 0.55 * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------------- captions: 2-3 words, break on punctuation and mode changes
cap = json.load(open("edit/cap.json"))["words"]
chunks, cur = [], []
def flush():
    if cur: chunks.append(list(cur)); cur.clear()
WEAK = {"un", "o", "pe", "în", "cu", "de", "la", "și", "a", "ce", "că", "am", "îl", "îi", "iar", "tu", "sau", "nu",
        "cât", "care", "când", "dacă", "eu", "ca", "doar", "abia", "deja", "noi", "te", "din", "să", "dar", "se", "ai", "el"}
GLUE = {78, 90, 140, 161}                             # never break before: „(numele) tău.”, „(modele) AI”, „(în) care”, „(agent) AI”
FORCE = {38, 57, 75, 140, 163, 165, 172}                                # always break after: „nu doar”, „o lună în care”, „și vorbim”
for i, w in enumerate(cap):
    if cur and mode_at(w["start"])[0] != mode_at(cur[0]["start"])[0]: flush()
    cur.append(w)
    if i in FORCE: flush(); continue
    if i + 1 in GLUE: continue
    txt = " ".join(x["text"] for x in cur)
    nxt = cap[i + 1] if i + 1 < len(cap) else None
    if w["text"][-1] in ".,?!": flush()
    elif (len(cur) >= 3 and len(txt) >= 11) or len(cur) >= 4 or len(txt) >= 16 or (nxt and len(txt) + len(nxt["text"]) + 1 > 20):
        carry = cur.pop() if (len(cur) >= 2 and cur[-1]["text"] != "AI" and cur[-1]["text"].lower() in WEAK) else None
        flush()
        if carry: cur.append(carry)
flush()
def font(n):
    f = ImageFont.truetype(FONT, n); f.set_variation_by_axes([900]); return f
F70, F96 = font(70), font(96)
def render_chunk(ws, dark, F):
    """dark=True: white words + navy halo. dark=False: navy words + white halo."""
    words = [(w["text"].rstrip(",.;:!").upper(), w.get("color")) for w in ws]
    sp = 20; dims = []
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    for txt, _ in words:
        bb = tmp.textbbox((0, 0), txt, font=F); dims.append((bb, bb[2] - bb[0]))
    tw = sum(d[1] for d in dims) + sp * (len(words) - 1); hh = round(F.size * 1.66)
    im = Image.new("RGBA", (tw + 100, hh + 40), (0, 0, 0, 0)); x = 50
    halo = Image.new("RGBA", im.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(halo)
    hc = NAVY + (235,) if dark else (255, 255, 255, 210)
    for (txt, c), (bb, w_) in zip(words, dims):
        dh.text((x - bb[0], 20), txt, font=F, fill=hc); x += w_ + sp
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(12)))
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(5)))
    x = 50; d = ImageDraw.Draw(im)
    ink = (255, 255, 255, 255) if dark else NAVY + (255,)
    for (txt, c), (bb, w_) in zip(words, dims):
        if c == "grad":
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x - bb[0], 20), txt, font=F, fill=255)
            row = Image.new("RGB", (w_ + 12, 1))
            for px in range(row.width): row.putpixel((px, 0), gc(px / max(1, row.width - 1)))
            fill = Image.new("RGBA", im.size, (0, 0, 0, 0)); fill.paste(row.resize((row.width, im.size[1])), (x, 0)); fill.putalpha(m)
            im = Image.alpha_composite(im, fill); d = ImageDraw.Draw(im)
        else:
            d.text((x - bb[0], 20), txt, font=F, fill=(255, 84, 112, 255) if c == "red" else ink)
        x += w_ + sp
    if im.width > 1040: im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
    return im
CH = []
for k, ws in enumerate(chunks):
    a = ws[0]["start"]; b = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ws[-1]["end"] + 0.5
    b = min(b, ws[-1]["end"] + 0.6, mode_at(a + 0.01)[3])
    m = mode_at(a + 0.01)[1]
    dark = a < HOOK_END or m == "face" or DARK[0] <= a < DARK[1]
    big = QUESTION[0] <= a < QUESTION[1]
    CH.append((a, b, render_chunk(ws, dark, F96 if big else F70), m))
json.dump([[round(a, 2), round(b, 2), " ".join(w["text"] for w in ws)] for (a, b, _, _), ws in zip(CH, chunks)],
          open("edit/chunks.json", "w"), ensure_ascii=False, indent=0)

# ---------------- frame loop
def reader(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
rc, rv = reader("cards/cards_all.mp4"), reader("edit/cutF.mp4")
N = int(round(TOTAL * FPS))
LIMIT = float(os.environ.get("UNTIL", "0")) or None
START = float(os.environ.get("FROM", "0"))
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-ss", f"{START}", "-i", "edit/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
FB = W * H * 3
NM = len(os.listdir("seg/masks"))
last_vb = None
for i in range(N):
    t = i / FPS
    if LIMIT and t > LIMIT: break
    cb = rc.stdout.read(FB); vb = rv.stdout.read(FB)
    if len(vb) < FB: vb = last_vb
    last_vb = vb
    if t < START: continue
    plate = Image.frombytes("RGB", (W, H), cb) if len(cb) == FB else Image.new("RGB", (W, H), "white")
    vid = Image.frombytes("RGB", (W, H), vb)
    mp = f"seg/masks/{min(i + 1, NM):05d}.png"
    if t < HOOK_END:
        base = HW.frame(t, WORDS, vid, Image.open(mp).convert("L"), plate)
    else:
        base = plate.convert("RGBA")
        g = geometry(t)
        msk = Image.open(mp).convert("L") if g["pop"] > 0 else None
        base = layer_video(base, vid, msk, g)
        k = sink(t)
        if k == 0 and DARK[0] <= t < DARK[0] + FACE_IN:      # the veil lifts while the face shrinks into the frame
            k = 1 - ease((t - DARK[0]) / FACE_IN)
            veil = darken(base, k)
            if mode_at(t)[1] == "split":                        # only on the video, not on the dark plate around it
                r = geometry(t)["rect"]; mm = rmask(r[2] - r[0], r[3] - r[1], geometry(t)["rad"])
                full = Image.new("L", (W, H), 0); full.paste(mm, (r[0], r[1])); base = Image.composite(veil, base, full)
            else: base = veil
        elif k > 0:
            base = darken(base, k)
    for a, b, im, m in CH:
        if a <= t < b:
            p = ease((t - a) / 0.1); sc = lerp(0.86, 1, p)
            ci = im if sc >= 0.999 else im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            if p < 1: ci.putalpha(ci.getchannel("A").point(lambda q: int(q * min(1, p * 1.6))))
            base.alpha_composite(ci, (round(W / 2 - ci.width / 2), round(CAP_Y[m] - ci.height / 2)))
            break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 150 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
