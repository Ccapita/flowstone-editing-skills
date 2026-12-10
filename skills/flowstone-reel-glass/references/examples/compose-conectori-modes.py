#!/usr/bin/env python3
"""Final composite for „5 conectori Claude” (copied from the REA reel). Was: „Claude refuză REA” (glass, after @jackroberts___ DffCRViIf_V): face / split / full with HARD cuts
between modes (like the reference), hard seam at y 960, 1-3 word captions on a grey translucent box (split: on the seam,
full/face: y 1250), big gradient „REA” under the caption from the spoken REA to the end. h264 + edit/mix.wav.
Usage (project folder): python edit/compose.py <out.mp4> [t0 t1]"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
T0, T1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, None)
W, H, FPS, SEAM = 1080, 1920, 30, 960
MODES = json.load(open("edit/modes.json"))
WORDS = json.load(open("edit/words.json"))["words"]
def T(i): return WORDS[i]["start"]
assert WORDS[196]["text"] == "CONECTORI" and WORDS[34]["text"] == "Numărul"
FONT = "cards/assets/fonts/Montserrat-VariableFont_wght.ttf"
CAP_Y = {"face": 1250, "full": 1250, "split": SEAM}
HQ = 1440 / 1080                       # the video layer reads edit/cutHQ.mp4 (1440x2560)
FX, FY = 615, 980                      # eyes centre in the 1080x1920 cut (measured on a 100 px grid)
SPLIT_S, SPLIT_AY = 1.45, 1275         # split: head top just under the seam (reference framing)
FACE_S, FACE_AY = 1.5, 800             # face: eyes at y 790, chin ~1150, caption lane free below
EDL = json.load(open("edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def zj_at(t): return 1.06 if sum(1 for j in JOINS if j <= t + 1e-6) % 2 else 1.0   # alternate zoom hides every jump cut

def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def lerp(a, b, p): return a + (b - a) * p
def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, *MODES[-1]
PUNCH = -1.0                   # „Atenție,”: slow push-in

def geometry(t):
    k, m, a, b = mode_at(t)
    zj = zj_at(t)
    if m == "face":
        z = lerp(1.0, 1.08, ease((t - PUNCH) / 0.5)) if a <= PUNCH < b and t >= PUNCH else 1.0
        return dict(s=FACE_S * z * zj, ay=FACE_AY, top=0)
    if m == "split":
        return dict(s=SPLIT_S * zj, ay=SPLIT_AY, top=SEAM)
    return None

def layer_video(base, vid, g):
    s = g["s"]; offx, offy = 540 - FX * s, g["ay"] - FY * s
    y0 = g["top"]
    box = tuple(v * HQ for v in ((0 - offx) / s, (y0 - offy) / s, (W - offx) / s, (H - offy) / s))
    part = vid.transform((W, H - y0), Image.EXTENT, box, Image.BICUBIC)
    base.paste(part, (0, y0))
    if y0 > 0:                                  # thin dark line on the seam, like the reference
        ImageDraw.Draw(base).rectangle((0, y0 - 1, W, y0 + 1), fill=(7, 10, 16))

# ---------------------------------------------------------------- captions (1-3 words, sentence case, grey box)
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]
def mfont(size, w=800):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([w]); return f
CF = mfont(64, 800)
WEAK = {"un", "o", "pe", "în", "cu", "de", "la", "și", "a", "ce", "că", "iar", "care", "îi", "îți", "să", "ca", "ai", "dar", "e", "este"}
def lw(w): return w["text"].lower().strip(",.?!:")
chunks, cur = [], []
def flush():
    if cur: chunks.append(list(cur)); cur.clear()
for i, w in enumerate(WORDS):
    if cur and mode_at(w["start"] + 0.01)[0] != mode_at(cur[0]["start"] + 0.01)[0]: flush()
    cur.append(w)
    txt = " ".join(x["text"] for x in cur); nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    if w["text"][-1] in ".,?!:": flush()
    elif len(cur) >= 3 or len(txt) >= 13 or (nxt and len(txt) + len(nxt["text"]) + 1 > 16):
        carry = cur.pop() if (len(cur) >= 2 and lw(cur[-1]) in WEAK) else None
        flush()
        if carry: cur.append(carry)
flush()
def grad_text(m, x0, w_):
    row = np.array([gc(px / max(1, w_ - 1)) for px in range(w_)], np.uint8)
    fill = np.zeros((m.height, m.width, 3), np.uint8); fill[:, x0:x0 + w_] = row[None]
    lay = Image.fromarray(fill).convert("RGBA"); lay.putalpha(m); return lay
def render_chunk(ws):
    words = [(w["text"].rstrip(",.;:!"), w.get("color") == "grad") for w in ws]
    sp = 17; d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    asc, desc = CF.getmetrics()
    dims = [d0.textbbox((0, 0), t, font=CF) for t, _ in words]
    tw = sum(b[2] - b[0] for b in dims) + sp * (len(words) - 1)
    PX, PY = 22, 10; bw, bh = tw + 2 * PX, asc + desc + 2 * PY - 8
    im = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    box = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((20, 20, 20 + bw, 20 + bh), 16, fill=(38, 44, 60, 196))
    im.alpha_composite(box)
    m_all = Image.new("L", im.size, 0); x = 20 + PX; layers = []
    for (t, g), bb in zip(words, dims):
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x - bb[0], 20 + PY - 4), t, font=CF, fill=255)
        layers.append((m, g, x, bb[2] - bb[0])); m_all.paste(255, (0, 0), m); x += bb[2] - bb[0] + sp
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(m_all.filter(ImageFilter.GaussianBlur(3)).point(lambda q: int(q * 0.7)))
    im.alpha_composite(sh, (0, 3))
    for m, g, x0, w_ in layers:
        if g: im.alpha_composite(grad_text(m, x0, w_))
        else:
            lay = Image.new("RGBA", im.size, (255, 255, 255, 0)); lay.putalpha(m); im.alpha_composite(lay)
    return im
CH = []
for k, ws in enumerate(chunks):
    a = ws[0]["start"]; b = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ws[-1]["end"] + 0.6
    b = min(b, ws[-1]["end"] + 0.5, mode_at(a + 0.01)[3])
    CH.append((a, b, render_chunk(ws), mode_at(a + 0.01)[1]))
for (a, b, _, m), ws in zip(CH, chunks):          # a word that straddles a mode switch flashes in the wrong lane
    if b - a < 0.2: print(f"WARN short caption {a:.2f}-{b:.2f} ({m}): {' '.join(w['text'] for w in ws)}")
json.dump([[round(a, 2), round(b, 2), " ".join(w["text"] for w in ws)] for (a, b, _, _), ws in zip(CH, chunks)],
          open("edit/chunks.json", "w"), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- big „REA” (CTA)
BF = mfont(230, 900)
def big_word(txt="„REA”"):
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); bb = d0.textbbox((0, 0), txt, font=BF)
    w_, h_ = bb[2] - bb[0], bb[3] - bb[1]
    m = Image.new("L", (w_ + 120, h_ + 120), 0); ImageDraw.Draw(m).text((60 - bb[0], 60 - bb[1]), txt, font=BF, fill=255)
    im = Image.new("RGBA", m.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", m.size, (5, 8, 14, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda q: int(q * 0.85)))
    im.alpha_composite(sh, (0, 8))
    gl = Image.new("RGBA", m.size, (60, 108, 240, 0)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(26)).point(lambda q: int(q * 0.55)))
    im.alpha_composite(gl)
    im.alpha_composite(grad_text(m, 60, w_)); return im
PILLS = [(p["t0"], p["t1"], Image.open(f"cards/pills/pill{p['n']}.png").convert("RGBA")) for p in json.load(open("edit/pills.json"))]
PILL_Y = 1420

# ---------------------------------------------------------------- frame loop
def reader(path, ss, w=W, h=H):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 2)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit/cutF.mp4"],
                           capture_output=True, text=True).stdout)
end = min(dur, T1) if T1 else dur
i0, N = int(round(T0 * FPS)), int(round(end * FPS))
VW, VH = 1440, 2560
rc, rv = reader("cards/cards_all.mp4", T0), reader("edit/cutHQ.mp4", T0, 1440, 2560)
aud = ["-ss", f"{T0:.3f}", "-t", f"{end - T0:.3f}", "-i", "edit/mix.wav"]
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + aud +
                       ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(i0, N):
    t = i / FPS
    cb = rc.stdout.read(W * H * 3); vb = rv.stdout.read(VW * VH * 3)
    if len(vb) < VW * VH * 3: break
    base = Image.frombytes("RGB", (W, H), cb if len(cb) == W * H * 3 else b"\x0b\x0f\x17" * (W * H))
    g = geometry(t)
    if g: layer_video(base, Image.frombytes("RGB", (VW, VH), vb), g)
    base = base.convert("RGBA")
    for a, b, pim in PILLS:
        if a <= t < b:
            p = ease((t - a) / 0.22); sc = lerp(0.6, 1, p) + 0.05 * np.sin(min(1, (t - a) / 0.32) * np.pi)
            pi = pim.resize((max(1, round(pim.width * sc)), max(1, round(pim.height * sc))), Image.BICUBIC)
            if p < 1: pi.putalpha(pi.getchannel("A").point(lambda q: int(q * min(1, p * 1.6))))
            base.alpha_composite(pi, (round(W / 2 - pi.width / 2), round(PILL_Y - pi.height / 2)))
    for a, b, im, m in CH:
        if a <= t < b:
            p = ease((t - a) / 0.08); sc = lerp(0.9, 1, p)
            ci = im if sc >= 0.999 else im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            base.alpha_composite(ci, (round(W / 2 - ci.width / 2), round(CAP_Y[m] - ci.height / 2)))
            break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 150 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
