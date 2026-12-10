#!/usr/bin/env python3
"""Final composite for the glass reel „40 de proiecte, 3 recenzii” (face / split / full).

cards (HyperFrames, navy plate) -> video by mode (face: full frame · split: below the seam y=910, top edge faded ·
full: no video, slides out/in) -> hook text in Playfair Display Italic BEHIND Codrin (person matte) -> live Google
review counter (top-left) -> 2-3 word captions -> h264 + edit/mix.wav.
Usage: python compose.py <out.mp4> [t0 t1]   (optional window for test renders)
"""
import json, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
T0, T1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, None)
W, H, FPS, SEAM = 1080, 1920, 25, 910
MODES = json.load(open("edit/modes.json"))
WORDS = json.load(open("edit/words.json"))["words"]
def T(i): return WORDS[i]["start"]
FONTS = "cards/assets/fonts/"
CAP_Y = {"face": 1250, "full": 1395, "split": 858}
REFRAME = 29.84                       # cut time where Codrin re-framed the camera (segment 6)
def framing(t):                       # (face centre y in the source, split crop top)
    return (830, 620) if t < REFRAME else (750, 535)
JUMPS = [(8.40, 13.32), (24.96, 26.04)]  # jump cuts inside split windows: punch in to hide them

def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def eb(p, k=1.70158):  # back.out
    p = min(1, max(0, p)); p -= 1; return 1 + (k + 1) * p ** 3 + k * p ** 2
def lerp(a, b, p): return a + (b - a) * p
def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, *MODES[-1]

def geometry(t):
    """-> None (no video) or dict(s, ax, ay, fx, fy, top, dy)."""
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k else None
    fy, crop = framing(t)
    split_ay = SEAM + fy - crop
    zj = 1.08 if any(x <= t < y for x, y in JUMPS) else 1.0
    if m == "face":
        z = lerp(1.0, 1.10, ease((t - T(16)) / 0.3)) if t >= T(16) else 1.0
        return dict(s=z, ax=540, ay=fy, fx=540, fy=fy, top=0, dy=0)
    if m == "split":
        if prev == "face" and t < a + 0.42:
            p = ease((t - a) / 0.42)
            return dict(s=lerp(1.10, zj, p), ax=540, ay=lerp(fy, split_ay, p), fx=540, fy=fy, top=lerp(0, SEAM, p), dy=0)
        dy = (1 - ease((t - a) / 0.3)) * 1100 if prev == "full" and t < a + 0.3 else 0
        return dict(s=zj, ax=540, ay=split_ay, fx=540, fy=fy, top=SEAM, dy=dy)
    if m == "full" and prev == "split" and t < a + 0.25:
        g = geometry(a - 0.001); g["dy"] = ((t - a) / 0.25) ** 2 * 1100; return g
    return None

FADE = np.clip(np.linspace(0, 1, 70) ** 1.6, 0, 1)
def layer_video(base, vid, g):
    s, dy = g["s"], g["dy"]
    offx, offy = g["ax"] - g["fx"] * s, g["ay"] - g["fy"] * s + dy
    y0 = int(round(max(0, g["top"] + dy)))
    if y0 >= H: return
    box = ((0 - offx) / s, (y0 - offy) / s, (W - offx) / s, (H - offy) / s)
    part = vid.transform((W, H - y0), Image.EXTENT, box, Image.BILINEAR).convert("RGBA")
    if g["top"] > 0:                      # melt the top edge into the navy plate
        a = np.full((H - y0,), 255, np.float32); n = min(len(FADE), len(a)); a[:n] = FADE[:n] * 255
        part.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1).astype(np.uint8)))
    base.alpha_composite(part, (0, y0))

# ---------------------------------------------------------------- hook text (Playfair Display Italic)
def pf(size, wght=800):
    f = ImageFont.truetype(FONTS + "PlayfairDisplay-Italic.ttf", size); f.set_variation_by_axes([wght]); return f
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]
def grad_fill(mask):
    w, h = mask.size; row = np.array([gc(x / max(1, w - 1)) for x in range(w)], np.uint8)
    img = Image.fromarray(np.repeat(row[None], h, 0)).convert("RGBA"); img.putalpha(mask); return img
def text_img(txt, font, grad=False):
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); bb = d0.textbbox((0, 0), txt, font=font)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((20 - bb[0], 20 - bb[1]), txt, font=font, fill=255)
    img = grad_fill(m) if grad else Image.merge("RGBA", (m.point(lambda _: 255),) * 3 + (m,))
    sh = Image.new("RGBA", (w, h), (5, 8, 14, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda q: int(q * 0.55)))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 6)); out.alpha_composite(img); return out
def fit_font(txt, maxw, start):
    s = start
    while ImageDraw.Draw(Image.new("L", (1, 1))).textlength(txt, font=pf(s)) > maxw: s -= 4
    return pf(s)
F1 = fit_font("40 de proiecte.", 900, 170)
L1 = {n: text_img(f"{n} de proiecte.", F1) for n in range(0, 41)}
L2 = text_img("3 recenzii.", fit_font("3 recenzii.", 960, 300), grad=True)
L1_Y, L2_Y = 400, 560                         # tops; line 2 dips behind the head (head top ~680)
def place(base, img, cx, top, sc=1.0, alpha=1.0):
    if alpha <= 0.01: return
    im = img if abs(sc - 1) < 1e-3 else img.resize((max(1, round(img.width * sc)), max(1, round(img.height * sc))), Image.BILINEAR)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda q: int(q * alpha)))
    base.alpha_composite(im, (round(cx - im.width / 2), round(top + (img.height - im.height) / 2)))

# ---------------------------------------------------------------- live review counter
MS = FONTS + "Montserrat-VariableFont_wght.ttf"
def mfont(size, w=800):
    f = ImageFont.truetype(MS, size); f.set_variation_by_axes([w]); return f
G = Image.open("cards/assets/logos/google.png").convert("RGBA").resize((48, 48), Image.LANCZOS)
def star_poly(cx, cy, r):
    import math
    return [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(math.pi * k / 5), cy - (r if k % 2 == 0 else r * 0.45) * math.cos(math.pi * k / 5)) for k in range(10)]
def counter_img(full, glow=0.0):
    fs, fb = mfont(38, 900), mfont(38, 800)
    star, rest = "5,0", "  ·  3 recenzii"
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = 12 + 64 + 16 + 40 + int(d0.textlength(star, font=fs)) + (int(d0.textlength(rest, font=fb)) if full else 0) + 30
    h = 84; pad = 30
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if glow > 0:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle((pad - 6, pad - 6, pad + w + 6, pad + h + 6), 42, fill=(60, 108, 240, int(200 * glow)))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 42, fill=(17, 23, 36, 235), outline=(94, 211, 230, 110), width=2)
    d.ellipse((pad + 10, pad + 10, pad + 74, pad + 74), fill=(255, 255, 255, 255))
    im.alpha_composite(G, (pad + 18, pad + 18))
    x = pad + 12 + 64 + 16
    d.polygon(star_poly(x + 17, pad + 42, 18), fill=(251, 188, 4, 255)); x += 40
    d.text((x, pad + 19), star, font=fs, fill=(251, 188, 4, 255)); x += int(d0.textlength(star, font=fs))
    if full: d.text((x, pad + 19), rest, font=fb, fill=(255, 255, 255, 255))
    return im
CNT_SMALL, CNT_FULL = counter_img(False), counter_img(True)
CNT_X, CNT_Y = 40 - 30, 192 - 30
T_G, T_FLY, T_PULSE = T(8), T(14), T(113)

# ---------------------------------------------------------------- captions (2-3 words, white, keyword gradient)
CF = mfont(70, 900)
WEAK = {"un", "o", "pe", "în", "cu", "de", "la", "și", "a", "ce", "că", "am", "iar", "tu", "nu", "care", "când", "dacă",
        "este", "să", "să-mi", "mi-am", "îi", "l-am", "vă", "spre", "mai", "mi-o", "ca"}
cap = WORDS[13:]
chunks, cur = [], []
def flush():
    if cur: chunks.append(list(cur)); cur.clear()
for i, w in enumerate(cap):
    if cur and mode_at(w["start"])[0] != mode_at(cur[0]["start"])[0]: flush()
    cur.append(w)
    txt = " ".join(x["text"] for x in cur); nxt = cap[i + 1] if i + 1 < len(cap) else None
    if w["text"][-1] in ".,?!": flush()
    elif len(cur) >= 3 or len(txt) >= 15 or (nxt and len(txt) + len(nxt["text"]) + 1 > 18):
        carry = cur.pop() if (len(cur) >= 2 and cur[-1]["text"].lower() in WEAK) else None
        flush()
        if carry: cur.append(carry)
flush()
def render_chunk(ws):
    words = [(w["text"].rstrip(",.;:!?").upper(), w.get("color") == "grad") for w in ws]
    sp = 20; d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    dims = [(d0.textbbox((0, 0), t, font=CF)) for t, _ in words]
    tw = sum(b[2] - b[0] for b in dims) + sp * (len(words) - 1)
    im = Image.new("RGBA", (tw + 80, 150), (0, 0, 0, 0)); m_all = Image.new("L", im.size, 0); x = 40
    layers = []
    for (t, g), bb in zip(words, dims):
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x - bb[0], 30), t, font=CF, fill=255)
        layers.append((m, g, x, bb[2] - bb[0])); m_all.paste(255, (0, 0), m); x += bb[2] - bb[0] + sp
    sh = Image.new("RGBA", im.size, (5, 8, 14, 0)); sh.putalpha(m_all.filter(ImageFilter.GaussianBlur(12)).point(lambda q: int(q * 0.85)))
    im.alpha_composite(sh, (0, 5))
    for m, g, x0, w_ in layers:
        if g:
            row = np.array([gc(px / max(1, w_ - 1)) for px in range(w_)], np.uint8)
            fill = np.zeros((im.height, im.width, 3), np.uint8); fill[:, x0:x0 + w_] = row[None]
            lay = Image.fromarray(fill).convert("RGBA"); lay.putalpha(m)
        else:
            lay = Image.new("RGBA", im.size, (255, 255, 255, 0)); lay.putalpha(m)
        im.alpha_composite(lay)
    if im.width > 1040: im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
    return im
CH = []
for k, ws in enumerate(chunks):
    a = ws[0]["start"]; b = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ws[-1]["end"] + 0.5
    b = min(b, ws[-1]["end"] + 0.6, mode_at(a + 0.01)[3] + 0.05)
    CH.append((a, b, render_chunk(ws), mode_at(a + 0.01)[1]))
json.dump([[round(a, 2), round(b, 2), " ".join(w["text"] for w in ws)] for (a, b, _, _), ws in zip(CH, chunks)],
          open("edit/chunks.json", "w"), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- frame loop
def reader(path, ss):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit/cutF.mp4"],
                           capture_output=True, text=True).stdout)
end = min(dur, T1) if T1 else dur
i0, N = int(round(T0 * FPS)), int(round(end * FPS))
rc, rv = reader("cards/cards_all.mp4", T0), reader("edit/cutF.mp4", T0)
aud = ["-ss", f"{T0:.3f}", "-t", f"{end - T0:.3f}", "-i", "edit/mix.wav"]
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + aud +
                       ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
DARK = np.zeros((H, W, 4), np.uint8); DARK[..., :3] = (11, 15, 23)
DARK[..., 3] = (np.clip(1 - np.arange(H) / 1050, 0, 1) ** 1.3 * 190).astype(np.uint8)[:, None]
DARK = Image.fromarray(DARK)
for i in range(i0, N):
    t = i / FPS
    cb = rc.stdout.read(W * H * 3); vb = rv.stdout.read(W * H * 3)
    if len(vb) < W * H * 3: break
    base = Image.frombytes("RGB", (W, H), cb if len(cb) == W * H * 3 else b"\x0b\x0f\x17" * (W * H)).convert("RGBA")
    g = geometry(t)
    vid = Image.frombytes("RGB", (W, H), vb)
    if g: layer_video(base, vid, g)
    # ---- hook: text behind Codrin (face mode, identity transform until the punch-in)
    if t < T_FLY + 0.5:
        da = 1 - ease((t - (T_FLY - 0.1)) / 0.4)
        if da > 0: base.alpha_composite(DARK if da >= 1 else Image.fromarray((np.array(DARK) * [1, 1, 1, da]).astype(np.uint8)))
        n = round(40 * ease((t - 0.05) / (T(3) - 0.05))) if t < T(3) else 40
        sc1 = 1 + 0.12 * np.sin(np.pi * min(1, max(0, (t - T(3)) / 0.22))) if t >= T(3) else 1
        a1 = min(1, 0.55 + t / 0.12) * (1 - ease((t - (T_FLY - 0.15)) / 0.3))
        place(base, L1[n], 540, L1_Y - 14 * ease((t - (T_FLY - 0.15)) / 0.3), sc1, a1)
        behind = t < T_FLY
        if T(11) - 0.04 <= t and behind:
            p = (t - (T(11) - 0.04)) / 0.32
            place(base, L2, 540, L2_Y, lerp(1.3, 1, eb(p)), min(1, p * 2.5))
        idx = i + 1
        if behind and os.path.exists(f"seg/alpha/{idx:05d}.png"):
            person = vid.convert("RGBA"); person.putalpha(Image.open(f"seg/alpha/{idx:05d}.png").convert("L"))
            base.alpha_composite(person)
        if not behind:                     # "3 recenzii." flies into the counter
            p = ease((t - T_FLY) / 0.42)
            cx = lerp(540, CNT_X + 30 + CNT_FULL.width - 30 - 150, p); top = lerp(L2_Y, CNT_Y + 30 - L2.height * 0.12 / 2 + 20, p)
            place(base, L2, cx, top, lerp(1, 0.12, p), 1 - ease((t - T_FLY - 0.3) / 0.12))
    # ---- live review counter
    if t >= T_G:
        full = t >= T_FLY + 0.36
        im = counter_img(full, glow=max(0, 1 - abs(t - T_PULSE - 0.15) / 0.35)) if abs(t - T_PULSE - 0.15) < 0.35 else (CNT_FULL if full else CNT_SMALL)
        p = (t - T_G) / 0.3; sc = lerp(0.5, 1, eb(p)) if p < 1 else 1
        if abs(t - T_PULSE - 0.15) < 0.3: sc *= 1 + 0.12 * np.sin(np.pi * (t - T_PULSE + 0.15) / 0.6)
        if full and t < T_FLY + 0.5: sc *= 1 + 0.1 * np.sin(np.pi * (t - T_FLY - 0.36) / 0.14)
        im2 = im if abs(sc - 1) < 1e-3 else im.resize((round(im.width * sc), round(im.height * sc)), Image.BILINEAR)
        if p < 1: im2.putalpha(im2.getchannel("A").point(lambda q: int(q * min(1, p * 3))))
        base.alpha_composite(im2, (round(CNT_X + 30 - 30 * sc), round(CNT_Y + 30 + 42 - im2.height / 2)))
    # ---- captions
    for a, b, im, m in CH:
        if a <= t < b:
            p = ease((t - a) / 0.1); sc = lerp(0.86, 1, p)
            ci = im if sc >= 0.999 else im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            if p < 1: ci.putalpha(ci.getchannel("A").point(lambda q: int(q * min(1, p * 1.6))))
            base.alpha_composite(ci, (round(W / 2 - ci.width / 2), round(CAP_Y[m] - ci.height / 2)))
            break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 125 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
