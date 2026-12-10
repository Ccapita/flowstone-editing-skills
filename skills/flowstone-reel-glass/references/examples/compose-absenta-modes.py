#!/usr/bin/env python3
"""Final composite for the glass reel „Mesajul de absență” (face / split / full; from the 15 oct SPV compose).

cards (HyperFrames, navy plate) -> video by mode (face: full frame, zoomed 1.12 with the eyes at y 900 ·
split: below the seam y=910, top edge faded · full: none, slides out/in) -> face mode only: the wall layer
(wall/frames, transparent HyperFrames render) and the person matte on top of it (seg/person.mov), so the badge,
„DE ASEARĂ”, the stopwatch and the chat bubbles sit on the wall BEHIND Codrin -> 2-3 word captions -> h264 + edit/mix.wav.
Usage: python compose.py <out.mp4> [t0 t1]   (optional window for test renders)
"""
import json, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
T0, T1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, None)
W, H, FPS, SEAM = 1080, 1920, 30, 910
MODES = json.load(open("edit/modes.json"))
WORDS = json.load(open("edit/words.json"))["words"]
def T(i): return WORDS[i]["start"]
assert WORDS[107]["text"] == "Doar" and WORDS[147]["text"] == "necitite" and WORDS[143]["text"] == "Acum,"
FONTS = "cards/assets/fonts/"
CAP_Y = {"face": 1250, "full": 1300, "split": 858, "q": 1290}
FY, CROP = 1000, 680                  # face (eyes) y in the 1080x1920 frame / split: eyes at y 1230
FACE_S, FACE_AY = 1.12, 900            # face mode: zoom + where the eyes sit (chin ~1090, above the caption lane; 1.12 still covers the bottom)
EDL = json.load(open("edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def zj_at(t): return 1.07 if sum(1 for j in JOINS if j <= t + 1e-6) % 2 else 1.0   # alternate zoom hides every jump cut

def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def lerp(a, b, p): return a + (b - a) * p
def mode_at(t):
    for k, (m, a, b) in enumerate(MODES):
        if a <= t < b: return k, m, a, b
    return len(MODES) - 1, *MODES[-1]
PUNCH = [T(107) - 0.04]                # face punch-in after the beat of silence: „Doar că…”
Q_K = 5                                # face beat „Acum, sincer, câte mesaje necitite ai tu până acum?”: push-in + italic gradient line
assert MODES[Q_K][0] == "face" and MODES[Q_K][1] <= T(145) < MODES[Q_K][2]
def face_zoom(t):
    k, m, a, b = mode_at(t)
    if k == Q_K:                       # zoom on the face from the cut, then a second push on „pierzi”
        z = lerp(1.0, 1.06, ease((t - a) / 0.35))
        p = T(147) - 0.04
        return lerp(z, 1.14, ease((t - p) / 0.3)) if t >= p else z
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
        z = face_zoom(t)                   # lift the eyes as the zoom grows, so the chin stays above the caption lane
        return dict(s=FACE_S * z * zj, ax=540, ay=FACE_AY - (z - 1) * 260, fx=540, fy=FY, top=0, dy=0)
    if m == "split":
        if prev == "face" and t < a + 0.3:
            p = ease((t - a) / 0.3)
            return dict(s=lerp(FACE_S * face_zoom(a - 0.01) * zj_at(a - 0.01), zj, p), ax=540, ay=lerp(FACE_AY, split_ay, p), fx=540, fy=FY,
                        top=lerp(0, SEAM, p), dy=0)
        dy = (1 - ease((t - a) / 0.3)) * 1100 if prev == "full" and t < a + 0.3 else 0
        return dict(s=zj, ax=540, ay=split_ay, fx=540, fy=FY, top=SEAM, dy=dy)
    if m == "full" and prev == "split" and t < a + 0.25:
        g = geometry(a - 0.001); g["dy"] = ((t - a) / 0.25) ** 2 * 1100; return g
    return None

FADE = np.clip(np.linspace(0, 1, 70) ** 1.6, 0, 1)
def layer_video(base, vid, g, matte=None):
    s, dy = g["s"], g["dy"]
    offx, offy = g["ax"] - g["fx"] * s, g["ay"] - g["fy"] * s + dy
    y0 = int(round(max(0, g["top"] + dy)))
    if y0 >= H: return
    box = ((0 - offx) / s, (y0 - offy) / s, (W - offx) / s, (H - offy) / s)
    part = vid.transform((W, H - y0), Image.EXTENT, box, Image.BILINEAR).convert("RGBA")
    if matte is not None:                 # the person only (same transform as the video), over the wall layer
        part.putalpha(matte.transform((W, H - y0), Image.EXTENT, box, Image.BILINEAR))
        base.alpha_composite(part, (0, y0)); return
    if g["top"] > 0:                      # melt the top edge into the navy plate
        a = np.full((H - y0,), 255, np.float32); n = min(len(FADE), len(a)); a[:n] = FADE[:n] * 255
        part.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1).astype(np.uint8)))
    base.alpha_composite(part, (0, y0))

STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

# ---------------------------------------------------------------- captions (2-3 words, white, keyword gradient)
MS = FONTS + "Montserrat-VariableFont_wght.ttf"
def mfont(size, w=800):
    f = ImageFont.truetype(MS, size); f.set_variation_by_axes([w]); return f
CF = mfont(70, 900)
CF_Q = ImageFont.truetype(FONTS + "Montserrat-Italic-VariableFont_wght.ttf", 112); CF_Q.set_variation_by_axes([900])       # question: italic, logo gradient
CF_CTA = ImageFont.truetype(FONTS + "Montserrat-Italic-VariableFont_wght.ttf", 100); CF_CTA.set_variation_by_axes([900])   # CTA: bigger, italic
# 2-3 word chunks, broken by hand on the phrase (each break is a word index; mode switches fall on breaks)
BREAKS = [0, 3, 5, 7, 10, 12, 14, 17, 20, 22, 25, 28, 30, 33, 36, 38, 41, 44, 47, 50, 53, 54, 56, 59, 61, 64, 67, 69, 71, 74, 76, 78,
          81, 83, 85, 88, 92, 94, 97, 99, 102, 103, 106, 107, 109, 112, 114, 117, 119, 121, 124, 127, 130, 132, 134, 137, 140, 142,
          143, 145, 148, 152, 155, 158, 161, 163, 165, 167]
chunks = [WORDS[x:y] for x, y in zip(BREAKS, BREAKS[1:] + [len(WORDS)])]
for ws in chunks:
    assert len({mode_at(w["start"])[0] for w in ws}) == 1, [w["text"] for w in ws]
def render_chunk(ws, font=CF, hh=150, ty=30, allgrad=False):
    words = [(w["text"].rstrip(",.;:!?").upper() + ("?" if allgrad and w["text"].endswith("?") else ""), w.get("color") == "grad") for w in ws]
    sp = 20; d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    dims = [(d0.textbbox((0, 0), t, font=font)) for t, _ in words]
    tw = sum(b[2] - b[0] for b in dims) + sp * (len(words) - 1)
    im = Image.new("RGBA", (tw + 80, hh), (0, 0, 0, 0)); m_all = Image.new("L", im.size, 0); x = 40
    layers = []
    for (t, g), bb in zip(words, dims):
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x - bb[0], ty), t, font=font, fill=255)
        layers.append((m, g, x, bb[2] - bb[0])); m_all.paste(255, (0, 0), m); x += bb[2] - bb[0] + sp
    sh = Image.new("RGBA", im.size, (5, 8, 14, 0)); sh.putalpha(m_all.filter(ImageFilter.GaussianBlur(12)).point(lambda q: int(q * 0.85)))
    im.alpha_composite(sh, (0, 5))
    halo = Image.new("RGBA", im.size, (4, 6, 12, 0))     # wide dark halo: white words stay readable over the white T-shirt
    halo.putalpha(m_all.filter(ImageFilter.GaussianBlur(24)).point(lambda q: min(255, int(q * 1.25))))
    im.alpha_composite(halo)
    if allgrad:                            # one logo gradient across the whole line, extra soft shadow for contrast on the shirt
        dk = Image.new("RGBA", im.size, (4, 6, 12, 0)); dk.putalpha(m_all.filter(ImageFilter.GaussianBlur(22)).point(lambda q: min(255, int(q * 1.6))))
        im.alpha_composite(dk); im.alpha_composite(sh, (0, 3))
        lift = lambda c: tuple(round(v + (255 - v) * 0.22) for v in c)   # logo gradient lifted a touch for the grey shirt
        row = np.array([lift(gc(px / max(1, tw - 1))) for px in range(tw)], np.uint8)
        fill = np.zeros((im.height, im.width, 3), np.uint8); fill[:, 40:40 + tw] = row[None]
        lay = Image.fromarray(fill).convert("RGBA"); lay.putalpha(m_all); im.alpha_composite(lay)
        if im.width > 1040: im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
        return im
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
    mk = mode_at(a + 0.01)[0]
    im = (render_chunk(ws, CF_CTA, 210, 45) if mk == len(MODES) - 1 else
          render_chunk(ws, CF_Q, 230, 50, allgrad=True) if mk == Q_K else render_chunk(ws))
    CH.append((a, b, im, mode_at(a + 0.01)[1] if mk != Q_K else "q"))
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
WALLF = sorted(glob.glob("wall/frames/*.png"))
assert abs(len(WALLF) - round(dur * FPS)) <= 2, (len(WALLF), dur * FPS)
rm = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{T0:.3f}", "-i", "seg/person.mov", "-vf", "alphaextract", "-f", "rawvideo",
                       "-pix_fmt", "gray", "-r", str(FPS), "-"], stdout=subprocess.PIPE, bufsize=W * H * 2)
aud = ["-ss", f"{T0:.3f}", "-t", f"{end - T0:.3f}", "-i", "edit/mix.wav"]
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + aud +
                       ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(i0, N):
    t = i / FPS
    cb = rc.stdout.read(W * H * 3); vb = rv.stdout.read(W * H * 3); mb = rm.stdout.read(W * H)
    if len(vb) < W * H * 3: break
    base = Image.frombytes("RGB", (W, H), cb if len(cb) == W * H * 3 else b"\x0b\x0f\x17" * (W * H)).convert("RGBA")
    g = geometry(t)
    vid = Image.frombytes("RGB", (W, H), vb)
    if g: layer_video(base, vid, g)
    if g and mode_at(t)[1] == "face" and i < len(WALLF):
        wl = Image.open(WALLF[i]).convert("RGBA")
        if wl.getchannel("A").getbbox():
            base.alpha_composite(wl)
            if len(mb) == W * H: layer_video(base, vid, g, Image.frombytes("L", (W, H), mb))
    k_, m_, ma, mb = mode_at(t); pm = MODES[k_ - 1][0] if k_ else None
    hold = (m_ == "split" and pm == "face" and t < ma + 0.24) or (m_ == "full" and pm == "split" and t < ma + 0.22)
    for a, b, im, m in ([] if hold else CH):
        if a <= t < b:
            if m == "q":                   # slides in from the left with a small overshoot
                u = min(1, (t - a) / 0.28); bo = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
                ci = im if u >= 1 else im.copy()
                if u < 0.45: ci.putalpha(ci.getchannel("A").point(lambda q: int(q * u / 0.45)))
                base.alpha_composite(ci, (round(W / 2 - ci.width / 2 + lerp(-620, 0, bo)), round(CAP_Y[m] - ci.height / 2)))
                break
            p = ease((t - a) / 0.1); sc = lerp(0.86, 1, p)
            ci = im if sc >= 0.999 else im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BILINEAR)
            if p < 1: ci.putalpha(ci.getchannel("A").point(lambda q: int(q * min(1, p * 1.6))))
            base.alpha_composite(ci, (round(W / 2 - ci.width / 2), round(CAP_Y[m] - ci.height / 2)))
            break
    enc.stdin.write(base.convert("RGB").tobytes())
    if i % 150 == 0: print(f"{i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
print("DONE", OUT)
