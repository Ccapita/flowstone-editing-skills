#!/usr/bin/env python3
"""Final composite, white popout reel with a navy hook (17 oct). Three modes (full / split / face).

cards (HyperFrames: navy hook 0-4.18, white plate after) -> [split: brand-tinted drop shadow + rounded video frame +
head popout above the frame line] [face: video full screen, punch-ins on stressed words] -> AI B-roll in the top zone
-> 2-3 word captions (hook: white + navy halo; white plate: navy + white halo) -> h264 + mixed audio.
Usage: python compose.py <out.mp4>   (reads edit/modes.json, edit/cap.json, edit/mix.wav, cards/cards_all.mp4, seg/masks, broll/)
"""
import json, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 30
MODES = json.load(open("edit/modes.json"))
HOOK_END = 4.18
# split geometry: video scaled to the frame width; median head-top (src 727, measured on seg/masks) lands ~905
FR = (40, 1000, 1040, 1880); RAD = 40
S_SPLIT, OX_SPLIT = 1000 / 1080, 40
OY_SPLIT = round(905 - 727 * S_SPLIT)
CAP_Y = {"full": 1345, "face": 1430, "split": 836}
IN_D, OUT_D, FACE_IN, FACE_OUT = 0.30, 0.22, 0.24, 0.20
PUNCH = [12.09, 40.52, 42.38]                 # face punch-ins: „dimineață”, „afacere”, „primul (răspuns)”
FOCUS = (540, 1000)                           # zoom centre for the punch-ins (his face)
BROLL = dict(file="broll/seara.mp4", src_ss=0.5, a=6.00, b=8.42, rect=(60, 250, 1020, 780), rad=36)
FONT = "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white/assets/fonts/Montserrat-VariableFont_wght.ttf"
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
    """Punch-in scale on the face: +7% in 0.1 s, back over 0.5 s."""
    for p in PUNCH:
        if p - 0.02 <= t < p + 0.6:
            u = t - p + 0.02
            return 1 + 0.07 * (ease(u / 0.1) if u < 0.1 else 1 - ease((u - 0.1) / 0.5))
    return 1.0

def geometry(t):
    """-> None (cards only) or dict(rect, rad, s, ox, oy, alpha, pop, ty, shadow)."""
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k > 0 else None
    nxt = MODES[k + 1][0] if k + 1 < len(MODES) else None
    split = dict(rect=FR, rad=RAD, s=S_SPLIT, ox=OX_SPLIT, oy=OY_SPLIT, alpha=1.0, pop=1.0, ty=0.0, shadow=1.0)
    if m == "full":
        return None
    if m == "split":
        g = dict(split)
        if prev == "full" and t < a + IN_D: g["ty"] = (1 - ease((t - a) / IN_D)) * 980
        if prev == "face" and t < a + FACE_IN:      # the full-screen face shrinks back into the frame
            p = ease((t - a) / FACE_IN)
            r = tuple(round(lerp(x, y, p)) for x, y in zip((0, 0, W, H), FR))
            return dict(rect=r, rad=round(lerp(0, RAD, p)), s=lerp(1, S_SPLIT, p), ox=lerp(0, OX_SPLIT, p),
                        oy=lerp(0, OY_SPLIT, p), alpha=1.0, pop=max(0, p * 3 - 2), ty=0.0, shadow=p)
        if nxt == "full" and t > b - OUT_D: g["ty"] = ((t - (b - OUT_D)) / OUT_D) ** 2 * 980
        return g
    if m == "face":
        def scaled(sc, alpha, rad, f=(W / 2, H / 2)):
            ox, oy = f[0] * (1 - sc), f[1] * (1 - sc)
            if sc >= 1:
                return dict(rect=(0, 0, W, H), s=sc, ox=ox, oy=oy, alpha=alpha, rad=rad, pop=0.0, ty=0.0, shadow=0.0)
            return dict(rect=(round(ox), round(oy), round(ox + W * sc), round(oy + H * sc)),
                        s=sc, ox=ox, oy=oy, alpha=alpha, rad=rad, pop=0.0, ty=0.0, shadow=0.0)
        if prev == "split" and t < a + FACE_IN:      # the frame grows into the full screen
            p = ease((t - a) / FACE_IN)
            r = tuple(round(lerp(x, y, p)) for x, y in zip(FR, (0, 0, W, H)))
            return dict(rect=r, rad=round(lerp(RAD, 0, p)), s=lerp(S_SPLIT, 1, p), ox=lerp(OX_SPLIT, 0, p),
                        oy=lerp(OY_SPLIT, 0, p), alpha=1.0, pop=max(0, 1 - p * 3), ty=0.0, shadow=1 - p)
        if prev == "full" and t < a + FACE_IN:       # the face comes forward out of the card
            p = ease((t - a) / FACE_IN)
            return scaled(lerp(0.86, 1, p), min(1, p * 1.6), round(lerp(44, 0, p)))
        if nxt == "full" and t > b - FACE_OUT:       # shrink + fade into the next card
            p = (t - (b - FACE_OUT)) / FACE_OUT
            return scaled(lerp(1, 0.9, p), 1 - p, round(40 * p))
        return scaled(bump(t), 1.0, 0, FOCUS)

_mask_cache, _shadow_cache = {}, {}
def rmask(w, h, r):
    key = (w, h, r)
    if key not in _mask_cache:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); _mask_cache[key] = m
    return _mask_cache[key]
def drop_shadow(rect, r):
    """White plate: navy drop shadow (alpha 90, blur 22) + a wider logo-blue tint (alpha 40), so the frame edge reads."""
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
    if y0 + ty >= H: return base
    sw, shh = max(1, round(W * g["s"])), max(1, round(H * g["s"]))
    v = vid if g["s"] == 1 else vid.resize((sw, shh), Image.BILINEAR)
    cx0, cy0 = round(x0 - g["ox"]), round(y0 - g["oy"])
    crop = v.crop((cx0, cy0, cx0 + (x1 - x0), cy0 + (y1 - y0)))
    if g["shadow"] > 0:
        base.alpha_composite(fade(drop_shadow((x0, y0 + ty, x1, y1 + ty), g["rad"]), g["shadow"]))
    m = rmask(x1 - x0, y1 - y0, g["rad"]) if g["rad"] > 0 else Image.new("L", (x1 - x0, y1 - y0), 255)
    if g["alpha"] < 1: m = m.point(lambda q: int(q * g["alpha"]))
    base.paste(crop.convert("RGBA"), (x0, y0 + ty), m)
    # head popout: the person matte above the frame line, drawn over the plate
    if g["pop"] > 0 and msk is not None:
        top = 220
        mm = msk if g["s"] == 1 else msk.resize((sw, shh), Image.BILINEAR)
        sy0 = max(0, cy0 - top)
        lip = 4
        region = v.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip)).convert("RGBA")
        ma = mm.crop((cx0 - 40, sy0, cx0 + (x1 - x0) + 40, cy0 + lip))
        ma = ma.point(lambda q: 0 if q < 40 else min(255, int(q * g["pop"])))
        region.putalpha(ma)
        base.alpha_composite(region, (x0 - 40, y0 + ty - (cy0 - sy0)))
    return base

# ---------------- AI B-roll (top zone, rounded card with the same brand shadow)
bx0, by0, bx1, by1 = BROLL["rect"]; BW, BH = bx1 - bx0, by1 - by0
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(BROLL["src_ss"]), "-t", f"{BROLL['b'] - BROLL['a'] + 0.2:.2f}", "-i", BROLL["file"],
                      "-vf", f"fps={FPS},scale={BW}:-2,crop={BW}:{BH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
BFR = [Image.frombytes("RGB", (BW, BH), raw[i:i + BW * BH * 3]) for i in range(0, len(raw) - BW * BH * 3 + 1, BW * BH * 3)]
def layer_broll(base, t):
    a, b = BROLL["a"], BROLL["b"]
    if not (a <= t < b) or not BFR: return
    fr = BFR[min(len(BFR) - 1, int((t - a) * FPS))]
    p = min(ease((t - a) / 0.16), 1 - ease((t - (b - 0.14)) / 0.14) if t > b - 0.14 else 1)
    sc = lerp(0.9, 1, p)
    w, h = round(BW * sc), round(BH * sc)
    x, y = round((bx0 + bx1) / 2 - w / 2), round((by0 + by1) / 2 - h / 2)
    base.alpha_composite(fade(drop_shadow((x, y, x + w, y + h), BROLL["rad"]), p))
    m = rmask(w, h, BROLL["rad"])
    if p < 1: m = m.point(lambda q: int(q * p))
    base.paste((fr if sc >= 0.999 else fr.resize((w, h), Image.BILINEAR)).convert("RGBA"), (x, y), m)

# ---------------- captions: 2-3 words, break on punctuation and mode changes
cap = json.load(open("edit/cap.json"))["words"]
chunks, cur = [], []
def flush():
    if cur: chunks.append(list(cur)); cur.clear()
WEAK = {"un", "o", "pe", "în", "cu", "de", "la", "și", "a", "ce", "că", "am", "îl", "îi", "iar", "tu", "sau", "nu",
        "cât", "care", "când", "dacă", "este", "eu", "ca", "doar", "abia", "deja", "noi", "te", "din", "să", "dar", "se"}
for i, w in enumerate(cap):
    if cur and mode_at(w["start"])[0] != mode_at(cur[0]["start"])[0]: flush()
    cur.append(w)
    txt = " ".join(x["text"] for x in cur)
    nxt = cap[i + 1] if i + 1 < len(cap) else None
    if w["text"][-1] in ".,?!": flush()
    elif (len(cur) >= 3 and len(txt) >= 11) or len(cur) >= 4 or len(txt) >= 16 or (nxt and len(txt) + len(nxt["text"]) + 1 > 20):
        carry = cur.pop() if (len(cur) >= 2 and cur[-1]["text"] != "AI" and cur[-1]["text"].lower() in WEAK) else None
        flush()
        if carry: cur.append(carry)
flush()
F = ImageFont.truetype(FONT, 66)
try: F.set_variation_by_axes([900])
except Exception: pass
def render_chunk(ws, dark):
    """dark=True (navy hook): white words + navy halo. dark=False (white plate): navy words + white halo."""
    words = [(w["text"].rstrip(",.;:!").upper(), w.get("color")) for w in ws]
    sp = 18; dims = []
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    for txt, _ in words:
        bb = tmp.textbbox((0, 0), txt, font=F); dims.append((bb, bb[2] - bb[0]))
    tw = sum(d[1] for d in dims) + sp * (len(words) - 1); hh = 110
    im = Image.new("RGBA", (tw + 80, hh + 40), (0, 0, 0, 0)); x = 40
    halo = Image.new("RGBA", im.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(halo)
    hc = NAVY + (235,) if dark else (255, 255, 255, 200)
    for (txt, c), (bb, w_) in zip(words, dims):
        dh.text((x - bb[0], 20), txt, font=F, fill=hc); x += w_ + sp
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(12)))
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(5)))
    x = 40; d = ImageDraw.Draw(im)
    ink = (255, 255, 255, 255) if dark else NAVY + (255,)
    for (txt, c), (bb, w_) in zip(words, dims):
        if c == "grad":
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x - bb[0], 20), txt, font=F, fill=255)
            row = Image.new("RGB", (w_, 1))
            for px in range(w_): row.putpixel((px, 0), gc(px / max(1, w_ - 1)))
            fill = Image.new("RGBA", im.size, (0, 0, 0, 0)); fill.paste(row.resize((w_, im.size[1])), (x, 0)); fill.putalpha(m)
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
    CH.append((a, b, render_chunk(ws, a < HOOK_END), mode_at(a + 0.01)[1]))
json.dump([[round(a, 2), round(b, 2), " ".join(w["text"] for w in ws)] for (a, b, _, _), ws in zip(CH, chunks)],
          open("edit/chunks.json", "w"), ensure_ascii=False, indent=0)

# ---------------- frame loop
def reader(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
rc, rv = reader("cards/cards_all.mp4"), reader("edit/cutF.mp4")
N = int(round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout) * FPS))
LIMIT = float(os.environ.get("UNTIL", "0")) or None
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", "edit/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
WHITE_FRAME = b"\xff" * (W * H * 3)
for i in range(N):
    t = i / FPS
    if LIMIT and t > LIMIT: break
    cb = rc.stdout.read(W * H * 3); vb = rv.stdout.read(W * H * 3)
    if len(vb) < W * H * 3: break
    base = Image.frombytes("RGB", (W, H), cb if len(cb) == W * H * 3 else WHITE_FRAME).convert("RGBA")
    layer_broll(base, t)
    g = geometry(t)
    if g:
        vid = Image.frombytes("RGB", (W, H), vb)
        mp = f"seg/masks/{i + 1:05d}.png"
        msk = Image.open(mp).convert("L") if (g["pop"] > 0 and os.path.exists(mp)) else None
        base = layer_video(base, vid, msk, g)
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
