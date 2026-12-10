#!/usr/bin/env python3
"""Final composite for the glass reel „Te recomandă ChatGPT?” (face / split / full).

cards (HyperFrames, navy plate) -> real ChatGPT recording in the beat-2 browser window (sped up, panned to the list,
gradient ring drawn around „1. FlowStone Agency”) -> video by mode (face: full frame · split: below the seam y=910,
top edge faded · full: none, slides out/in) -> 2-3 word captions -> h264 + edit/mix.wav.
Usage: python compose.py <out.mp4> [t0 t1]   (optional window for test renders)
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
T0, T1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, None)
W, H, FPS, SEAM = 1080, 1920, 30, 910
MODES = json.load(open("edit/modes.json"))
WORDS = json.load(open("edit/words.json"))["words"]
def T(i): return WORDS[i]["start"]
assert WORDS[41]["text"] == "trei" and WORDS[110]["text"] == "primul" and WORDS[11]["text"] == "prima" and WORDS[16]["text"] == "agenția"
FONTS = "cards/assets/fonts/"
CAP_Y = {"face": 1250, "full": 1250, "split": 858}
FY, CROP = 900, 630                   # face centre y in the 1080x1920 frame / split crop top -> face centre at y 1180
EDL = json.load(open("edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def zj_at(t): return 1.07 if sum(1 for j in JOINS if j <= t + 1e-6) % 2 else 1.0   # alternate zoom hides every jump cut

def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def lerp(a, b, p): return a + (b - a) * p
def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, *MODES[-1]
PUNCH = [T(41) - 0.04, T(110) - 0.04]  # face punch-ins: „trei”, „primul (loc)”
def face_zoom(t):
    k, m, a, b = mode_at(t)
    z = 1.0
    for p in PUNCH:
        if a <= p < b and t >= p: z = lerp(1.0, 1.09, ease((t - p) / 0.28))
    return z

def geometry(t):
    """-> None (no video) or dict(s, ax, ay, fx, fy, top, dy)."""
    k, m, a, b = mode_at(t)
    prev = MODES[k - 1][0] if k else None
    split_ay = SEAM + FY - CROP
    zj = zj_at(t)
    if m == "face":
        return dict(s=face_zoom(t) * zj, ax=540, ay=FY, fx=540, fy=FY, top=0, dy=0)
    if m == "split":
        if prev == "face" and t < a + 0.3:
            p = ease((t - a) / 0.3)
            return dict(s=lerp(face_zoom(a - 0.01) * zj_at(a - 0.01), zj, p), ax=540, ay=lerp(FY, split_ay, p), fx=540, fy=FY,
                        top=lerp(0, SEAM, p), dy=0)
        dy = (1 - ease((t - a) / 0.3)) * 1100 if prev == "full" and t < a + 0.3 else 0
        return dict(s=zj, ax=540, ay=split_ay, fx=540, fy=FY, top=SEAM, dy=dy)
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

# ---------------------------------------------------------------- real recording layer (beat 2)
REC = json.load(open("edit/rec_layer.json"))
RX, RY, RW, RH = REC["rect"]
RSC = RW / 700                         # edit/rec/*.png = crop x 400-1100, y 40-800 of the 1472x1228 recording, 30 fps from 5.5 s
RSRC_H = RH / RSC
REC_T = [(REC["start"], 6.6), (T(11), 8.4), (T(14), 11.0), (T(14) + 0.36, 12.8)]
def rec_time(t):
    for (a, ra), (b, rb) in zip(REC_T, REC_T[1:]):
        if t < b: return lerp(ra, rb, (t - a) / (b - a))
    return REC_T[-1][1]
def rec_pan(t): return lerp(20, 345, ease((t - T(11)) / 0.45))
_rc = {}
def rec_frame(rt):
    i = min(243, max(1, int(round((rt - 5.5) * 30)) + 1))
    if i not in _rc:
        if len(_rc) > 40: _rc.clear()
        _rc[i] = Image.open(f"edit/rec/{i:04d}.png").convert("RGB")
    return _rc[i]
RMASK = Image.new("L", (RW, RH), 0)
ImageDraw.Draw(RMASK).rounded_rectangle((0, -40, RW - 1, RH - 1), 24, fill=255)   # bottom corners of the window
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]
# ring around „1. FlowStone Agency” (crop coords x 25-680, y 398-574)
RING = (RX + round(22 * RSC), RY + round((396 - 345) * RSC), RX + round(683 * RSC), RY + round((577 - 345) * RSC))
PADR = 30
rw_, rh_ = RING[2] - RING[0] + 2 * PADR, RING[3] - RING[1] + 2 * PADR
_m = Image.new("L", (rw_, rh_), 0)
ImageDraw.Draw(_m).rounded_rectangle((PADR, PADR, rw_ - PADR, rh_ - PADR), 26, outline=255, width=8)
RING_M = np.array(_m, np.float32) / 255
yy, xx = np.mgrid[0:rh_, 0:rw_]
ANG = (np.arctan2(yy - rh_ / 2, xx - rw_ / 2) / (2 * np.pi) + 0.75) % 1.0          # 0 at the top, clockwise
RING_RGB = np.zeros((rh_, rw_, 3), np.uint8)
RING_RGB[:] = np.array([gc(x / max(1, rw_ - 1)) for x in range(rw_)], np.uint8)[None]
T_RING, T_GLOW = T(16) - 0.05, T(17)
def ring_img(p, glow):
    a = RING_M * (ANG <= p)
    img = Image.fromarray(np.dstack([RING_RGB, (a * 255).astype(np.uint8)]), "RGBA")
    if glow > 0:
        g = Image.fromarray((a * 255 * glow).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
        gl = Image.new("RGBA", img.size, (60, 108, 240, 0)); gl.putalpha(g)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(gl); out.alpha_composite(img); return out
    return img
def layer_rec(base, t):
    pan = rec_pan(t)
    fr = rec_frame(rec_time(t))
    part = fr.crop((0, round(pan), 700, round(pan + RSRC_H))).resize((RW, RH), Image.LANCZOS).convert("RGBA")
    part.putalpha(RMASK)
    a = min(1, (t - REC["start"]) / 0.12)
    if a < 1: part.putalpha(RMASK.point(lambda q: int(q * a)))
    if t > REC["end"] - 0.14: part.putalpha(RMASK.point(lambda q: int(q * max(0, (REC["end"] - t) / 0.14))))
    base.alpha_composite(part, (RX, RY))
    if t >= T_RING:
        p = ease((t - T_RING) / 0.45)
        glow = max(0.35, 1 - abs(t - T_GLOW - 0.15) / 0.3) if t >= T_GLOW - 0.15 else 0.35 * p
        if t > REC["end"] - 0.14: glow = 0
        im = ring_img(p, glow)
        if t > REC["end"] - 0.14: im.putalpha(im.getchannel("A").point(lambda q: int(q * max(0, (REC["end"] - t) / 0.14))))
        base.alpha_composite(im, (RING[0] - PADR, RING[1] - PADR))

# ---------------------------------------------------------------- captions (2-3 words, white, keyword gradient)
MS = FONTS + "Montserrat-VariableFont_wght.ttf"
def mfont(size, w=800):
    f = ImageFont.truetype(MS, size); f.set_variation_by_axes([w]); return f
CF = mfont(70, 900)
WEAK = {"un", "o", "pe", "în", "cu", "de", "la", "și", "a", "ce", "că", "am", "iar", "tu", "nu", "care", "ți", "le", "să", "să-ți",
        "al", "ca", "te", "îl", "îmi", "nu-ți", "despre", "ai", "până", "sau", "dar"}
POSS = {"ta", "tale", "mea", "tău"}
def lw(w): return w["text"].lower().strip(",.?!:")
chunks, cur = [], []
def flush():
    if cur: chunks.append(list(cur)); cur.clear()
for i, w in enumerate(WORDS):
    if cur and mode_at(w["start"])[0] != mode_at(cur[0]["start"])[0]: flush()
    cur.append(w)
    txt = " ".join(x["text"] for x in cur); nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    if w["text"][-1] in ".,?!:": flush()
    elif len(cur) >= 3 or len(txt) >= 15 or (nxt and len(txt) + len(nxt["text"]) + 1 > 18):
        carry = cur.pop() if (len(cur) >= 2 and (lw(cur[-1]) in WEAK or (nxt and lw(nxt) in POSS))) else None
        if all(lw(x) in WEAK for x in cur) and len(cur) + (1 if carry else 0) < 4 and len(txt) < 20:
            if carry: cur.append(carry)
            continue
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
    b = min(b, ws[-1]["end"] + 0.6, mode_at(a + 0.01)[3])           # never spill into the next mode (wrong caption lane)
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
for i in range(i0, N):
    t = i / FPS
    cb = rc.stdout.read(W * H * 3); vb = rv.stdout.read(W * H * 3)
    if len(vb) < W * H * 3: break
    base = Image.frombytes("RGB", (W, H), cb if len(cb) == W * H * 3 else b"\x0b\x0f\x17" * (W * H)).convert("RGBA")
    if REC["start"] <= t < REC["end"]: layer_rec(base, t)
    g = geometry(t)
    if g: layer_video(base, Image.frombytes("RGB", (W, H), vb), g)
    k_, m_, ma, mb = mode_at(t); pm = MODES[k_ - 1][0] if k_ else None
    hold = (m_ == "split" and pm == "face" and t < ma + 0.24) or (m_ == "full" and pm == "split" and t < ma + 0.22)
    for a, b, im, m in ([] if hold else CH):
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
