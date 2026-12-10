"""Hook „Firma ta nu apare pe Google când cineva caută ce vinzi?” (26 oct): his face full frame, a Google search on the
wall behind him (the 19 oct wall-text technique).

Layers, bottom to top (compose.py, t < HOOK_END): camera frame → the wall darkened towards the navy hook plate (cards
frame, only where the person matte is 0) → this layer → the person again (seg/masks) → push + camera kicks.
Choreography (cut times, edit/words.json):
  frame 0 the search bar is there and „instalator Piatra Neamț” types in by 0.32 s; 0.45-0.75 four results fall in, all
  „Concurent 1-4”; ~1.0 s (on „Google”) the red „TU: —” slams under them; „caută” punches the bar.
  2.79-3.05: text and wall darkening fade out, so the shrink into the split frame is clean.
Layout (camera coords): head top median y 721, head x 343-767 in the hook, so everything sits in y 160-700.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_I = "fonts/Montserrat-Italic[wght].ttf"
ARIAL, ARIALB = "/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
RED = (255, 69, 88)
QUERY = "instalator Piatra Neamț"
END = 3.05

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def back(p, s=1.7):
    p = clamp(p) - 1; return 1 + p * p * ((s + 1) * p + s)

@lru_cache(None)
def F(path, n, w=None):
    f = ImageFont.truetype(path, n)
    if w: f.set_variation_by_axes([w])
    return f

@lru_cache(None)
def gicon():
    return Image.open("google-g.png").convert("RGBA").resize((54, 54), Image.LANCZOS)

@lru_cache(None)
def bar(n_chars):
    """The search pill with the first n_chars of the query."""
    w, h = 940, 96
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([40, 52, 40 + w, 52 + h], 48, fill=150)
    im.putalpha(0); shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    im.alpha_composite(shadow)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 40 + w, 40 + h], 48, fill=(255, 255, 255, 255))
    im.alpha_composite(gicon(), (40 + 26, 40 + 21))
    d.text((40 + 100, 40 + 48), QUERY[:n_chars], font=F(ARIAL, 40), fill=(32, 33, 36), anchor="lm")
    if n_chars < len(QUERY):
        x = 40 + 100 + F(ARIAL, 40).getlength(QUERY[:n_chars]) + 3
        d.rectangle([x, 40 + 26, x + 3, 40 + 70], fill=(26, 115, 232))
    # magnifier on the right
    cx, cy = 40 + w - 56, 40 + 46
    d.ellipse([cx - 15, cy - 15, cx + 11, cy + 11], outline=(26, 115, 232), width=5)
    d.line([cx + 8, cy + 8, cx + 22, cy + 22], fill=(26, 115, 232), width=6)
    return im

@lru_cache(None)
def result(k):
    """A dark-mode Google result card: favicon, „Concurent k”, grey snippet bars."""
    w, h = 940, 78
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, fill=(32, 36, 46, 236), outline=(255, 255, 255, 30), width=2)
    d.ellipse([22, 17, 66, 61], fill=(70, 77, 92, 255))
    d.text((44, 39), str(k), font=F(ARIALB, 24), fill=(220, 224, 232), anchor="mm")
    d.text((86, 22), f"Concurent {k}", font=F(ARIALB, 32), fill=(138, 180, 248), anchor="lt")
    d.rounded_rectangle([86 + F(ARIALB, 32).getlength(f"Concurent {k}") + 22, 30, 86 + F(ARIALB, 32).getlength(f"Concurent {k}") + 22 + [300, 260, 330, 240][k - 1], 46],
                        8, fill=(78, 84, 98, 255))
    d.rounded_rectangle([86, 56, 86 + [420, 520, 380, 470][k - 1], 64], 4, fill=(58, 64, 78, 255))
    return im

@lru_cache(None)
def tu_text(size):
    """„TU: —” in red Montserrat Black Italic, with a soft shadow and a red glow."""
    f = F(FONT_I, size, 900); txt = "TU: —"
    bb = f.getbbox(txt); pad = 70
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: v * .6))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, 8))
    gl = Image.new("RGBA", (w, h), RED + (0,)); gl.putalpha(m.point(lambda v: v * .55))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26)))
    body = Image.new("RGBA", (w, h), RED + (0,)); body.putalpha(m); im.alpha_composite(body)
    return im, pad

def place(lay, im, x, y, s=1.0, a=1.0, anchor="c"):
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 0.004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    if anchor == "c": lay.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
    else: lay.alpha_composite(im, (round(x), round(y)))

def times(W):
    T = lambda i: W[i]["start"]
    d = dict(google=T(5), cauta=T(8), vinzi=T(10))
    d["tu"] = d["google"] - 0.02
    d["rows"] = [0.45 + k * 0.1 for k in range(4)]
    d["kicks"] = [(d["rows"][0] + 0.14, 4), (d["rows"][3] + 0.14, 5), (d["tu"] + 0.1, 11)]
    return d

ROW_Y = [300, 386, 472, 558]          # result tops
BAR_Y = 170                            # bar top
TU_X, TU_Y = 60, 642                   # „TU: —” left edge / top of the glyphs

def render(t, W):
    T = times(W); lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    fade = 1 - clamp((t - (END - 0.26)) / 0.24)
    if fade <= 0: return lay
    # search bar, typed by 0.32 s; punch on „caută”
    n = len(QUERY) if t >= 0.32 else max(6, int(len(QUERY) * (t + 0.06) / 0.38))
    sb = 1.0
    v = t - (T["cauta"] - 0.02)
    if 0 <= v < 0.4: sb = 1 + 0.05 * math.exp(-v / 0.08) * math.cos(v * 26)
    place(lay, bar(n), 540, BAR_Y + 48, sb, fade)
    # results fall in from above, one after another
    for k, tk in enumerate(T["rows"]):
        if t < tk: continue
        p = (t - tk) / 0.24
        y = lerp(ROW_Y[k] - 140, ROW_Y[k], back(p, 1.4)); a = clamp(p * 2.2) * fade
        place(lay, result(k + 1), 70, y, 1.0, a, anchor="tl")
    # „TU: —” slams on „Google”
    if t >= T["tu"] - 0.06:
        v = t - (T["tu"] - 0.06)
        s = lerp(1.7, 1.0, ease(v / 0.14))
        if v > 0.14: s *= 1 + 0.06 * math.exp(-(v - 0.14) / 0.08) * math.cos((v - 0.14) * 28)
        v2 = t - (T["vinzi"] - 0.02)                          # second punch on „vinzi”
        if 0 <= v2 < 0.4: s *= 1 + 0.07 * math.exp(-v2 / 0.08) * math.cos(v2 * 26)
        im, pad = tu_text(112)
        cx, cy = TU_X - pad + im.width / 2, TU_Y - pad + im.height / 2
        place(lay, im, cx, cy, s, clamp(v / 0.06) * fade)
    return lay

def camera(t, W):
    """(zoom, dx, dy) for the hook stack: slow push + 2-frame kicks."""
    T = times(W); z = 1.02 + 0.03 * clamp(t / END); dx = dy = 0
    for tk, amp in T["kicks"]:
        if 0 <= t - tk < 2 / 30:
            f = int(round((t - tk) * 30)); dy += amp * (1 if f == 0 else -0.5); dx += amp * 0.4 * (-1 if f == 0 else 0.5)
    v = t - (T["google"] - 0.02)
    if 0 <= v < 0.6: z *= 1 + 0.05 * (ease(v / 0.1) if v < 0.1 else 1 - ease((v - 0.1) / 0.5))
    return z, dx, dy

def wall_alpha():
    """How far the wall goes towards the navy plate, per row: 0.9 at the top, gone by y≈1300."""
    y = np.arange(1920, dtype=np.float32)
    return (0.9 * (1 - np.clip((y - 700) / 650, 0, 1) ** 1.5))[:, None]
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
        fc = (560, 900)
        zw, zh = round(1080 * z), round(1920 * z); big = im.resize((zw, zh), Image.BILINEAR)
        ox, oy = fc[0] * (z - 1) - dx, fc[1] * (z - 1) - dy
        im = big.crop((round(ox), round(oy), round(ox) + 1080, round(oy) + 1920))
    return im.convert("RGBA")
