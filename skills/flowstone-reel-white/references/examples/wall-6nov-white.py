"""Text on the REAL wall behind Codrin (6 nov; no navy/black darkening: on 5 nov he said the matte „se buguiește” on black).
Layers: camera frame → this text (Montserrat Black Italic, navy / logo gradient / red, soft shadow) → the person again
(seg/masks) → the face geometry in compose (push, punches, kicks from camera()).
Camera coords; his head top sits at 666-836 (median 775), so the text lives in y 230-720 and the hair may overlap it.
Segments: hook (SCAPI DE · 20 counts → –30 slams · ORE PE LUNĂ), „?” on „ce sunt”, „2 FELURI”, the loop closing
(20–30 · ORE · DE MÂNĂ red, shaking on „zeci de ori”).
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_I = "fonts/MontIt.ttf"
NAVY, RED = (11, 15, 23), (236, 58, 88)
STOPS = [(0.0, (40, 140, 245)), (0.45, (60, 108, 240)), (1.0, (136, 40, 222))]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def wob(v, amp=0.06, f=28, k=0.08): return 1 + amp * math.exp(-v / k) * math.cos(v * f) if v >= 0 else 1
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

@lru_cache(None)
def F(n):
    f = ImageFont.truetype(FONT_I, n); f.set_variation_by_axes([900]); return f
def width(txt, size): return F(size).getlength(txt)

@lru_cache(None)
def word(txt, size, style):
    """style: navy | grad | red. Soft drop shadow so it sits ON the wall, a faint glow in its colour."""
    f = F(size); bb = f.getbbox(txt); pad = 70
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    if style == "grad":
        row = Image.new("RGB", (w, 1))
        for x in range(w): row.putpixel((x, 0), gc(clamp((x - pad) / max(1, w - 2 * pad))))
        body = row.resize((w, h)).convert("RGBA"); glow = (60, 108, 240)
    else:
        col = NAVY if style == "navy" else RED
        body = Image.new("RGBA", (w, h), col + (255,)); glow = (60, 108, 240) if style == "navy" else RED
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), NAVY + (0,)); sh.putalpha(m.point(lambda v: v * .34))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (0, 12))
    gl = Image.new("RGBA", (w, h), glow + (0,)); gl.putalpha(m.point(lambda v: v * (.30 if style != "navy" else .12)))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26)))
    body.putalpha(m); im.alpha_composite(body)
    return im

def place(lay, im, x, y, s=1.0, a=1.0, rot=0.0):
    """x = the LEFT edge of the glyphs when anchor='l' is not used: here x,y is the centre."""
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 0.004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    lay.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))

def slam(t, t0, s0=1.6, d=0.12, amp=0.07):
    """(scale, alpha) of a word that slams in at t0."""
    v = t - t0
    if v < 0: return 0, 0
    return lerp(s0, 1.0, ease(v / d)) * wob(v - d, amp), clamp(v / 0.05)
def punch(t, t0, amp=0.12):
    v = t - t0
    if 0 <= v < 0.5: return 1 + amp * (ease(v / 0.07) if v < 0.07 else math.exp(-(v - 0.07) / 0.12))
    return 1.0

class Wall:
    def __init__(self, W, M):
        T = lambda i: W[i]["start"]
        self.T, self.M = T, M
        self.HOOK_END = M["hook_end"]
        self.Q = (T(34) - 0.03, T(38) - 0.02)                       # „?” from „ce sunt” until „Acum”
        self.TWO = (T(45) - 0.06, M["map1"] - 0.02)                 # „2 FELURI” until the face shrinks into the split
        self.LOOP = (T(132) - 0.04, M["cta"] - 0.02)                # „acele ore … de mână … zeci de ori”
    def active(self, t):
        return t < self.HOOK_END or self.Q[0] <= t < self.Q[1] or self.TWO[0] <= t < self.TWO[1] or self.LOOP[0] <= t < self.LOOP[1]

    def render(self, t):
        T = self.T; lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        if t < self.HOOK_END:
            # row 1 SCAPI DE, from frame 1; punch on „scapi”
            s, a = slam(t, 0.0, 1.5)
            place(lay, word("SCAPI DE", 104, "navy"), 540, 270, s * punch(t, T(4) - 0.02, 0.08), a)
            # row 2: 20 counts 0→20 until „20”, „–30” slams on „30” and the pair re-centres
            t30 = T(9) - 0.05
            n = int(round(20 * ease(clamp((t - 0.10) / (T(6) - 0.12)), ))) if t < T(6) else 20
            w20, wd, w30 = width("20", 250), width("–", 250), width("30", 250)
            full = w20 + wd + w30
            p = ease((t - t30) / 0.12)
            x20 = lerp(540, 540 - full / 2 + w20 / 2, p)
            s20 = (slam(t, 0.08, 1.7)[0] if t < T(6) - 0.04 else punch(t, T(6) - 0.04, 0.14)) * (1 - 0.06 * clamp((t - t30) / 0.1) + 0.06 * clamp((t - t30 - 0.1) / 0.2))
            place(lay, word(str(n) if n < 20 else "20", 250, "grad"), x20, 450, s20, clamp((t - 0.08) / 0.05))
            if t >= t30:
                s, a = slam(t, t30, 2.0, 0.12, 0.09)
                place(lay, word("–30", 250, "grad"), 540 + full / 2 - (wd + w30) / 2, 450, s, a)
            # row 3: ORE on „ore”, PE LUNĂ on „lună”, ORE slides left to make room
            t_o, t_l = T(11) - 0.03, T(16) - 0.04
            wo, wl, sp = width("ORE", 112), width("PE LUNĂ", 112), 28
            p = ease((t - t_l) / 0.12)
            if t >= t_o:
                s, a = slam(t, t_o, 1.5)
                place(lay, word("ORE", 112, "navy"), lerp(540, 540 - (wo + sp + wl) / 2 + wo / 2, p), 618, s, a)
            if t >= t_l:
                s, a = slam(t, t_l, 1.5)
                place(lay, word("PE LUNĂ", 112, "navy"), 540 + (wo + sp + wl) / 2 - wl / 2, 618, s, a)
        if self.Q[0] <= t < self.Q[1]:
            fade = 1 - clamp((t - (self.Q[1] - 0.2)) / 0.2)
            s, a = slam(t, self.Q[0], 1.8, 0.14, 0.09)
            fl = 1 + 0.015 * math.sin((t - self.Q[0]) * 5)
            place(lay, word("?", 470, "grad"), 560, 430 + 10 * math.sin((t - self.Q[0]) * 3), s * fl, a * fade, rot=-8)
        if self.TWO[0] <= t < self.TWO[1]:
            fade = 1 - clamp((t - (self.TWO[1] - 0.22)) / 0.2)
            s, a = slam(t, self.TWO[0], 1.9, 0.13, 0.09)
            place(lay, word("2", 430, "grad"), 540, 390, s, a * fade)
            s, a = slam(t, T(46) - 0.04, 1.5)
            place(lay, word("FELURI", 124, "navy"), 540, 660, s, a * fade)
        if self.LOOP[0] <= t < self.LOOP[1]:
            fade = 1 - clamp((t - (self.LOOP[1] - 0.24)) / 0.22)
            jx = jy = 0
            for tk, amp in ((T(141) - 0.02, 12), (T(143) - 0.02, 7)):   # „zeci de ori”: the wall text shakes
                v = t - tk
                if 0 <= v < 0.36:
                    k = math.exp(-v / 0.14); jx += amp * k * math.sin(v * 95); jy += amp * 0.5 * k * math.cos(v * 77)
            s, a = slam(t, self.LOOP[0], 1.9, 0.13, 0.09)
            place(lay, word("20–30", 236, "grad"), 540 + jx, 330 + jy, s, a * fade)
            s, a = slam(t, T(133) - 0.03, 1.5)
            place(lay, word("ORE", 124, "navy"), 540 + jx * 0.8, 510 + jy, s, a * fade)
            s, a = slam(t, T(139) - 0.04, 1.8, 0.12, 0.08)
            place(lay, word("DE MÂNĂ", 110, "red"), 540 + jx * 1.2, 640 + jy, s, a * fade, rot=3)
        return lay

    def camera(self, t):
        """(zoom multiplier, dx, dy) on the face: the hook's push + 2-frame kicks on the slams."""
        T = self.T; z = 1.0; dx = dy = 0
        if t < self.HOOK_END: z = 1.02 + 0.045 * clamp(t / self.HOOK_END)
        for tk, amp in ((0.02, 5), (T(6) - 0.04, 6), (T(9) - 0.05, 14), (T(16) - 0.04, 6), (self.TWO[0], 10),
                        (self.LOOP[0], 11), (T(139) - 0.04, 9)):
            if 0 <= t - tk < 2 / 30:
                f = int(round((t - tk) * 30)); dy += amp * (1 if f == 0 else -0.5); dx += amp * 0.4 * (-1 if f == 0 else 0.5)
        v = t - (T(9) - 0.05)
        if 0 <= v < 0.6: z *= 1 + 0.05 * (ease(v / 0.08) if v < 0.08 else 1 - ease((v - 0.08) / 0.5))
        return z, dx, dy

    def composite(self, t, vid, mask):
        """vid: RGB PIL 1080x1920, mask: L. Text behind the person, real wall kept."""
        lay = self.render(t)
        if lay.getbbox() is None: return vid
        m = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
        m = np.clip((m - 0.3) / 0.55, 0, 1)
        fr = np.asarray(vid).astype(np.float32)
        wall = vid.convert("RGBA"); wall.alpha_composite(lay)
        out = np.asarray(wall.convert("RGB")).astype(np.float32) * (1 - m) + fr * m
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
