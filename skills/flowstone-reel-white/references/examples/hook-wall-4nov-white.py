"""Hook „Toată lumea zice că a implementat AI în firmă. Fals.” (4 nov): his face full frame, giant words on the wall
behind him (the 19/26 oct wall-text technique).

Layers, bottom to top (compose.py, t < END): camera frame → the wall darkened towards the navy hook plate (cards frame,
only where the person matte is 0) → this layer → the person again (seg/masks) → push + camera kicks.
Choreography (cut times, edit/words.json):
  frame 0 „TOȚI AU” slams in (white), 0.16 s „AI” lands huge in the logo gradient; „AI” spoken (1.90): AI punches.
  2.50 a red line strikes through AI, 2.64 (0.16 s before „Fals.”) „FALS.” slams in red where „TOȚI AU” was, AI dims.
  END-0.26..END: text and wall darkening fade out; the face carries on full screen.
Layout (camera coords): head top 711-858 in the hook, so everything sits in y 130-660.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_I = "fonts/Montserrat-Italic[wght].ttf"
RED = (255, 69, 88)
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
END = 3.55
T_STRIKE, T_FALS = 2.50, 2.64

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def wob(v, amp=0.06, f=28, k=0.08): return 1 + amp * math.exp(-v / k) * math.cos(v * f) if v >= 0 else 1

@lru_cache(None)
def F(n):
    f = ImageFont.truetype(FONT_I, n); f.set_variation_by_axes([900]); return f

def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

@lru_cache(None)
def word(txt, size, style):
    """style: white | grad | red. Montserrat Black Italic with a soft shadow and a glow in its colour."""
    f = F(size); bb = f.getbbox(txt); pad = 80
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    if style == "grad":
        row = Image.new("RGB", (w, 1))
        for x in range(w): row.putpixel((x, 0), gc(clamp((x - pad) / max(1, w - 2 * pad))))
        body = row.resize((w, h)).convert("RGBA")
        glow_col = (60, 108, 240)
    else:
        col = (255, 255, 255) if style == "white" else RED
        body = Image.new("RGBA", (w, h), col + (255,)); glow_col = col if style == "red" else (120, 170, 255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: v * .6))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (0, 10))
    gl = Image.new("RGBA", (w, h), glow_col + (0,)); gl.putalpha(m.point(lambda v: v * (.5 if style != "white" else .25)))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    body.putalpha(m); im.alpha_composite(body)
    return im

def place(lay, im, x, y, s=1.0, a=1.0, rot=0.0):
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 0.004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    lay.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))

ROW1_Y, AI_Y = 238, 470

def render(t, W):
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    fade = 1 - clamp((t - (END - 0.26)) / 0.24)
    if fade <= 0: return lay
    t_ai = W[6]["start"]
    # row 1: „TOȚI AU” until FALS. takes its place
    if t < T_FALS + 0.08:
        s = lerp(1.45, 1.0, ease(t / 0.12)) * wob(t - 0.12)
        a = clamp(t / 0.05) * (1 - clamp((t - T_FALS) / 0.08)) * fade
        place(lay, word("TOȚI AU", 132, "white"), 540, ROW1_Y, s, a)
    # „AI”: lands at 0.16, punches on the spoken word, struck and dimmed after the strike
    if t >= 0.16:
        v = t - 0.16
        s = lerp(1.7, 1.0, ease(v / 0.13)) * wob(v - 0.13, 0.07)
        v2 = t - (t_ai - 0.03)
        if 0 <= v2 < 0.5: s *= 1 + 0.12 * (ease(v2 / 0.08) if v2 < 0.08 else math.exp(-(v2 - 0.08) / 0.12))
        dim = 1 - 0.55 * ease((t - T_FALS) / 0.12)
        place(lay, word("AI", 350, "grad"), 548, AI_Y, s * (1 - 0.06 * ease((t - T_FALS) / 0.12)), clamp(v / 0.05) * dim * fade)
    # the red strike through AI
    if t >= T_STRIKE:
        p = ease((t - T_STRIKE) / 0.11)
        x0, x1, y0, y1 = 300, 800, AI_Y + 58, AI_Y - 52
        xe, ye = lerp(x0, x1, p), lerp(y0, y1, p)
        sk = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(sk)
        d.line([x0, y0, xe, ye], fill=RED + (150,), width=40)
        glow = sk.filter(ImageFilter.GaussianBlur(16))
        d2 = ImageDraw.Draw(glow); d2.line([x0, y0, xe, ye], fill=RED + (255,), width=24)
        d2.ellipse([x0 - 12, y0 - 12, x0 + 12, y0 + 12], fill=RED + (255,)); d2.ellipse([xe - 12, ye - 12, xe + 12, ye + 12], fill=RED + (255,))
        if fade < 1: glow.putalpha(glow.getchannel("A").point(lambda q: int(q * fade)))
        lay.alpha_composite(glow)
    # FALS. slams in red where TOȚI AU was
    if t >= T_FALS:
        v = t - T_FALS
        s = lerp(1.8, 1.0, ease(v / 0.12)) * wob(v - 0.12, 0.08)
        v2 = t - (W[9]["start"] - 0.02)                                # second punch on the spoken „Fals.”
        if 0 <= v2 < 0.4: s *= 1 + 0.07 * math.exp(-v2 / 0.08) * math.cos(v2 * 26)
        place(lay, word("FALS.", 170, "red"), 540, ROW1_Y + 6, s, clamp(v / 0.05) * fade, rot=4)
    return lay

def camera(t, W):
    """(zoom, dx, dy) for the hook stack: slow push + 2-frame kicks + a punch on FALS."""
    z = 1.02 + 0.04 * clamp(t / END); dx = dy = 0
    for tk, amp in ((0.02, 5), (0.28, 7), (W[6]["start"], 6), (T_FALS + 0.1, 13)):
        if 0 <= t - tk < 2 / 30:
            f = int(round((t - tk) * 30)); dy += amp * (1 if f == 0 else -0.5); dx += amp * 0.4 * (-1 if f == 0 else 0.5)
    v = t - T_FALS
    if 0 <= v < 0.7: z *= 1 + 0.07 * (ease(v / 0.1) if v < 0.1 else 1 - ease((v - 0.1) / 0.6))
    return z, dx, dy

def wall_alpha():
    """How far the wall goes towards the navy plate, per row: 0.9 at the top, gone by y≈1350."""
    y = np.arange(1920, dtype=np.float32)
    return (0.9 * (1 - np.clip((y - 720) / 630, 0, 1) ** 1.5))[:, None]
WALL_A = wall_alpha()

def frame(t, W, vid, mask, plate):
    """vid/plate: RGB PIL 1080x1920, mask: L. Returns the finished hook frame (RGBA)."""
    fade = 1 - clamp((t - (END - 0.26)) / 0.24)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
    m = np.clip((m - 0.3) / 0.55, 0, 1)        # pull the soft edge in: no bright wall halo around the hair
    fr = np.asarray(vid).astype(np.float32); pl = np.asarray(plate).astype(np.float32)
    a = WALL_A[..., None] * (1 - m) * fade
    wall = Image.fromarray(np.clip(fr * (1 - a) + pl * a, 0, 255).astype(np.uint8)).convert("RGBA")
    wall.alpha_composite(render(t, W))
    out = np.asarray(wall.convert("RGB")).astype(np.float32) * (1 - m) + fr * m
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    z, dx, dy = camera(t, W)
    if z > 1.001 or dx or dy:
        fc = (560, 1000)
        zw, zh = round(1080 * z), round(1920 * z); big = im.resize((zw, zh), Image.BILINEAR)
        ox, oy = fc[0] * (z - 1) - dx, fc[1] * (z - 1) - dy
        im = big.crop((round(ox), round(oy), round(ox) + 1080, round(oy) + 1920))
    return im.convert("RGBA")
