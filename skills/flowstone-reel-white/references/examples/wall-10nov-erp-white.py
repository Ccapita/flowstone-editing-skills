"""Wall layer behind Codrin (10 nov, ERP reel). Real wall, no darkening (5 nov rule). Camera coords 1080x1920; his head top
sits at 640-850 (median 763), so the text lives in y 150-660 and the hair / the raised hand may cover it (that is the point).
Hook 0-3.1 s: „? LEI” slams in on frame 1, punch on „bani” → on „deschizi” 5 app windows slam onto the wall one every 0.15 s
(camera kick each) → „5” red, huge, on „5” (windows shake) → „APLICAȚII” on „aplicații” → the windows lift off the wall and fly
into the split card's dock (overlay(), screen coords, drawn on top).
9.6-12.2 s: „5” on „cum”, „→ 1” on „una singură”; the 1 flies into the card when the frame shrinks.
camera(): slow push in the hook, 2-frame kicks on every slam, punches on „stai” and „faza?”.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_I, FONT_U = "fonts/MontIt.ttf", "fonts/MontUp.ttf"
NAVY, RED, WHITE = (11, 15, 23), (236, 58, 88), (255, 255, 255)
STOPS = [(0.0, (25, 228, 248)), (0.45, (60, 108, 240)), (1.0, (136, 40, 222))]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def ease_in(p): p = clamp(p); return p * p * p
def wob(v, amp=0.06, f=28, k=0.08): return 1 + amp * math.exp(-v / k) * math.cos(v * f) if v >= 0 else 1
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

@lru_cache(None)
def F(path, n, wt=900):
    f = ImageFont.truetype(path, n); f.set_variation_by_axes([wt]); return f

@lru_cache(None)
def word(txt, size, style):
    """style: navy | grad | red. Soft drop shadow so it sits ON the wall, a faint glow in its colour."""
    f = F(FONT_I, size); bb = f.getbbox(txt); pad = 70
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

# ---------------------------------------------------------------- the five app windows (same apps as the dock in the cards)
APPS = [("xl", "Clienți.xlsx", (29, 111, 66), 4), ("fc", "Facturi", (60, 108, 240), 9), ("wa", "WhatsApp", (37, 211, 102), 23),
        ("bk", "Bancă", (11, 15, 23), 2), ("spv", "SPV", (230, 236, 247), 1)]
WW, WH = 330, 220

def _icon(d, kind, x, y, s, col):
    d.rounded_rectangle([x, y, x + s, y + s], round(s * 0.26), fill=col)
    c = (255, 255, 255)
    if kind == "xl": d.text((x + s / 2, y + s / 2), "X", font=F(FONT_U, round(s * 0.62)), fill=c, anchor="mm")
    elif kind == "spv": d.text((x + s / 2, y + s / 2), "SPV", font=F(FONT_U, round(s * 0.30)), fill=(18, 58, 140), anchor="mm")
    elif kind == "fc":
        d.rounded_rectangle([x + s * .3, y + s * .2, x + s * .7, y + s * .8], 3, outline=c, width=max(2, s // 14))
        for k in range(2): d.line([x + s * .38, y + s * (.45 + k * .14), x + s * .62, y + s * (.45 + k * .14)], fill=c, width=max(2, s // 16))
    elif kind == "wa":
        d.rounded_rectangle([x + s * .22, y + s * .24, x + s * .78, y + s * .64], s // 8, outline=c, width=max(2, s // 14))
        d.polygon([(x + s * .3, y + s * .62), (x + s * .3, y + s * .8), (x + s * .46, y + s * .64)], fill=c)
    elif kind == "bk":
        d.polygon([(x + s * .2, y + s * .42), (x + s * .5, y + s * .22), (x + s * .8, y + s * .42)], fill=c)
        for k in range(4): d.rectangle([x + s * (.26 + k * .14), y + s * .47, x + s * (.32 + k * .14), y + s * .72], fill=c)
        d.rectangle([x + s * .2, y + s * .75, x + s * .8, y + s * .8], fill=c)

@lru_cache(None)
def window(k):
    kind, name, col, badge = APPS[k]
    pad = 60; W, H = WW + 2 * pad, WH + 2 * pad
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 14, pad + WW, pad + WH + 14], 28, fill=120)
    shl = Image.new("RGBA", (W, H), NAVY + (0,)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(shl)
    card = Image.new("RGBA", (WW, WH), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    dark = kind == "wa"
    d.rounded_rectangle([0, 0, WW - 1, WH - 1], 28, fill=(11, 20, 26) if dark else (255, 255, 255))
    d.rounded_rectangle([0, 0, WW - 1, 58], 28, fill=(32, 44, 51) if dark else (244, 246, 250)); d.rectangle([0, 30, WW - 1, 58], fill=(32, 44, 51) if dark else (244, 246, 250))
    for j in range(3): d.ellipse([18 + j * 20, 23, 30 + j * 20, 35], fill=(223, 227, 234) if not dark else (80, 92, 99))
    _icon(d, kind, 86, 13, 34, col)
    d.text((130, 30), name, font=F(FONT_U, 23, 800), fill=(255, 255, 255) if dark else NAVY, anchor="lm")
    if kind == "xl":
        for r in range(4):
            y = 66 + r * 37; d.line([0, y + 36, WW, y + 36], fill=(227, 231, 239), width=2)
            d.rounded_rectangle([16, y + 12, 16 + (150 if r else 110), y + 24], 6, fill=(232, 236, 243) if r else (205, 230, 213))
            d.rounded_rectangle([210, y + 9, 300, y + 29], 10, fill=(255, 229, 234) if r % 2 == 0 else (226, 247, 235))
        d.line([190, 58, 190, WH], fill=(227, 231, 239), width=2)
    elif kind == "fc":
        for r in range(3):
            y = 74 + r * 46; d.rounded_rectangle([18, y, 44, y + 26], 6, outline=col, width=3)
            d.rounded_rectangle([58, y + 6, 200, y + 20], 7, fill=(232, 236, 243))
            d.rounded_rectangle([226, y + 2, 312, y + 26], 12, fill=(255, 229, 234) if r != 2 else (226, 247, 235))
    elif kind == "wa":
        for r, (x0, w, c) in enumerate([(130, 180, (0, 92, 75)), (18, 200, (32, 44, 51)), (150, 160, (0, 92, 75))]):
            y = 72 + r * 48; d.rounded_rectangle([x0, y, x0 + w, y + 36], 14, fill=c)
    elif kind == "bk":
        d.rounded_rectangle([18, 74, 312, 140], 16, fill=(243, 245, 249))
        d.rounded_rectangle([34, 92, 150, 104], 6, fill=(205, 212, 226)); d.rounded_rectangle([34, 114, 220, 128], 7, fill=(11, 15, 23))
        d.rounded_rectangle([18, 156, 312, 200], 14, fill=(243, 245, 249))
    else:
        for r in range(3):
            y = 74 + r * 46; d.rounded_rectangle([18, y, 312, y + 34], 12, fill=(243, 246, 252))
            d.rounded_rectangle([32, y + 11, 170, y + 23], 6, fill=(205, 214, 235))
    im.alpha_composite(card, (pad, pad))
    d2 = ImageDraw.Draw(im)                                       # red notification badge
    bx, by, br = pad + WW - 8, pad + 6, 30
    d2.ellipse([bx - br - 5, by - br - 5, bx + br + 5, by + br + 5], fill=(255, 255, 255))
    d2.ellipse([bx - br, by - br, bx + br, by + br], fill=(255, 59, 92))
    d2.text((bx, by), str(badge), font=F(FONT_U, 30, 800), fill=(255, 255, 255), anchor="mm")
    return im

def place(lay, im, x, y, s=1.0, a=1.0, rot=0.0):
    """x, y = the centre."""
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 0.004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    lay.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))

def slam(t, t0, s0=1.6, d=0.12, amp=0.07):
    v = t - t0
    if v < 0: return 0, 0
    return lerp(s0, 1.0, ease(v / d)) * wob(v - d, amp), clamp(v / 0.05)
def punch(t, t0, amp=0.12):
    v = t - t0
    if 0 <= v < 0.5: return 1 + amp * (ease(v / 0.07) if v < 0.07 else math.exp(-(v - 0.07) / 0.12))
    return 1.0
def shake(t, t0, amp, dur=0.32, f=90):
    v = t - t0
    if 0 <= v < dur:
        k = math.exp(-v / (dur * 0.4)); return amp * k * math.sin(v * f), amp * 0.6 * k * math.cos(v * f * 0.8)
    return 0.0, 0.0

# window spots on the wall (centre, rotation): around and above the head, the 5 lands in front of them
SPOTS = [(250, 300, -8), (830, 290, 7), (545, 215, -3), (215, 560, 6), (870, 565, -6)]
DOCK = [(188, 375), (364, 375), (540, 375), (716, 375), (892, 375)]     # dock icon centres in the split card (screen)

class Wall:
    def __init__(self, W, M):
        T = lambda i: W[i]["start"]
        self.T = T
        self.HOOK_END = M["hook_end"]; self.B3 = M["b3"]
        self.TW = [T(8) - 0.02 + k * 0.15 for k in range(5)]        # „deschizi”: one window every 0.15 s
        self.T5, self.TA = T(9) - 0.04, T(10) - 0.03                 # „5”, „aplicații”
        self.FLY0 = self.HOOK_END - 0.16
        self.S5 = (T(39) - 0.04, self.B3 + 0.02)                     # „5 → 1”
        self.T1 = T(42) - 0.04
        self.PUNCH = [(T(4) - 0.02, 0.05), (T(35) - 0.02, 0.08), (T(43) - 0.02, 0.05), (T(107) - 0.03, 0.16)]
        self.KICK = [(0.0, 8)] + [(t, 7) for t in self.TW] + [(self.T5, 16), (self.TA, 7), (self.S5[0], 9), (self.T1, 10), (T(107) - 0.03, 12)]
        self.FAZA = T(107) - 0.03

    def active(self, t):
        return t < self.HOOK_END or self.S5[0] <= t < self.S5[1]

    def render(self, t):
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        if t < self.HOOK_END:
            jx, jy = shake(t, self.T5, 14)
            # „? LEI”, from frame 1; buried by the windows, gone when the 5 lands
            s, a = slam(t, 0.0, 1.7, 0.13, 0.08)
            fade = 1 - clamp((t - self.T5) / 0.12)
            place(lay, word("? LEI", 230, "grad"), 540, 400, s * punch(t, self.T(4) - 0.02, 0.10), a * fade)
            # the five windows (they leave the wall at FLY0: overlay() takes over)
            if t < self.FLY0:
                for k, (x, y, r) in enumerate(SPOTS):
                    if t >= self.TW[k]:
                        s, a = slam(t, self.TW[k], 1.55, 0.11, 0.08)
                        place(lay, window(k), x + jx * (0.7 + 0.1 * k), y + jy, s, a, r)
            # „5” + „APLICAȚII” in red, in front of the windows
            out = 1 - clamp((t - self.FLY0) / 0.14)
            if t >= self.T5:
                s, a = slam(t, self.T5, 2.1, 0.12, 0.10)
                place(lay, word("5", 400, "red"), 540 + jx, 330 + jy, s, a * out)
            if t >= self.TA:
                s, a = slam(t, self.TA, 1.6, 0.12, 0.08)
                place(lay, word("APLICAȚII", 128, "red"), 540 + jx * 0.6, 600 + jy, s, a * out)
        if self.S5[0] <= t < self.S5[1]:
            fade = 1 - clamp((t - (self.B3 - 0.16)) / 0.14)
            s, a = slam(t, self.S5[0], 1.8, 0.12, 0.08)
            place(lay, word("5", 330, "red"), 330, 400, s, a * fade)
            if t >= self.T1:
                s, a = slam(t, self.T1, 1.6, 0.11, 0.07)
                place(lay, word("→", 190, "navy"), 560, 410, s, a * fade)
            if t >= self.T1 + 0.06 and t < self.B3 - 0.12:            # the 1 leaves the wall just before the shrink (overlay)
                s, a = slam(t, self.T1 + 0.06, 1.9, 0.12, 0.09)
                place(lay, word("1", 330, "grad"), 790, 400, s * punch(t, self.T(43) - 0.02, 0.08), a)
        return lay

    def overlay(self, t, cam2scr):
        """On-top flights in screen coords. cam2scr(x, y) -> (x, y, scale) of the face video at the flight start."""
        lay = None
        if self.FLY0 <= t < self.HOOK_END + 0.30:
            lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            for k, (x, y, r) in enumerate(SPOTS):
                t0 = self.FLY0 + k * 0.025; p = clamp((t - t0) / 0.26)
                if t < t0: p = 0
                q = ease_in(p) * 0.35 + ease(p) * 0.65
                sx, sy, sc = cam2scr(x, y)
                dx, dy = DOCK[k]
                s = lerp(sc, 0.29, q); al = 1 - clamp((p - 0.82) / 0.18)
                place(lay, window(k), lerp(sx, dx, q), lerp(sy, dy, q) - 90 * math.sin(math.pi * q), s, al, r * (1 - q))
        if self.B3 - 0.12 <= t < self.B3 + 0.26:
            lay = lay or Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            p = clamp((t - (self.B3 - 0.12)) / 0.34); q = ease(p)
            sx, sy, sc = cam2scr(790, 400)
            place(lay, word("1", 330, "grad"), lerp(sx, 540, q), lerp(sy, 590, q), lerp(sc, 0.45, q) * (1 + 0.25 * math.sin(math.pi * p)),
                  1 - clamp((p - 0.7) / 0.3))
        return lay

    def camera(self, t):
        """(zoom multiplier, dx, dy) on the face: hook push, 2-frame kicks on the slams, punches."""
        z = 1.0; dx = dy = 0.0
        if t < self.HOOK_END: z = 1.02 + 0.06 * clamp(t / self.HOOK_END)
        for tk, amp in self.KICK:
            if 0 <= t - tk < 2 / 30:
                f = int(round((t - tk) * 30)); dy += amp * (1 if f == 0 else -0.5); dx += amp * 0.4 * (-1 if f == 0 else 0.5)
        for tk, amp in self.PUNCH:
            v = t - tk
            if 0 <= v < 0.6: z *= 1 + amp * (ease(v / 0.08) if v < 0.08 else 1 - ease((v - 0.08) / 0.5))
        sx, sy = shake(t, self.FAZA, 10, 0.36, 80)
        return z, dx + sx, dy + sy

    def composite(self, t, vid, mask):
        """vid: RGB PIL 1080x1920, mask: L (curtain already removed). Text behind the person, real wall kept."""
        lay = self.render(t)
        if lay.getbbox() is None: return vid
        m = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
        m = np.clip((m - 0.3) / 0.55, 0, 1)
        fr = np.asarray(vid).astype(np.float32)
        wall = vid.convert("RGBA"); wall.alpha_composite(lay)
        out = np.asarray(wall.convert("RGB")).astype(np.float32) * (1 - m) + fr * m
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
