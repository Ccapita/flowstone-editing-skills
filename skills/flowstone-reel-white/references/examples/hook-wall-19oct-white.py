"""Hook A „text pe perete” (Codrin's pick, 19 Oct 2026): his face full frame, the race written on the wall BEHIND him.
„Tu răspunzi la o cerere de ofertă în 3 zile, iar concurența ta în doar 3 minute, dar eu răspund în 53 de secunde
și n-ating absolut nimic.”

Layers, bottom to top (compose.py, t < HOOK_END): camera frame → the wall darkened towards the navy hook plate (cards
frame, only where the person matte is 0) → this text layer → the person again (seg/masks) → push + camera kicks.
Choreography (cut times, edit/words.json):
  frame 0 the red „3” falls in and slams at 0.30 s; „ZILE” spins like a flap board and locks letter by letter on „zile”.
  „iar”: „3 ZILE” shrinks to one line at the top; „concurența”: a red strike draws through it; „3”: „3 MINUTE” slams.
  „dar”: both fly off, the stopwatch pops in, counts from „răspund” and stops on 00:53 on „secunde” (gradient + flash).
  „absolut”: punch-in. 8.36-8.62: text and wall darkening fade out, so the shrink into the split frame is clean.
Typeface: Montserrat Black Italic (Codrin chose the italic style for this reel). Head top in the hook: y 656-835.
"""
import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "fonts/Montserrat-Italic[wght].ttf"
RED = (255, 69, 58)
WHITE = (246, 247, 250)
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
POOL = "ABCDEFGHIJLMNOPRSTUVZĂÎȘȚ"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]

@lru_cache(None)
def F(n):
    f = ImageFont.truetype(FONT, n); f.set_variation_by_axes([900]); return f

@lru_cache(None)
def word(txt, n, col, glow=0.0, grad=False):
    """A word with a soft drop shadow (+ optional coloured glow); grad=True fills it with the logo gradient."""
    f = F(n); bb = f.getbbox(txt); pad = 90
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: v * .6))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (0, 10))
    gcol = (60, 108, 240) if grad else col
    if glow > 0:
        gl = Image.new("RGBA", (w, h), gcol + (0,)); gl.putalpha(m.point(lambda v: v * glow))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    if grad:
        row = Image.new("RGB", (w, 1))
        x0, x1 = pad, w - pad
        for px in range(w): row.putpixel((px, 0), gc(clamp((px - x0) / max(1, x1 - x0))))
        body = row.resize((w, h)).convert("RGBA")
    else:
        body = Image.new("RGBA", (w, h), col + (0,))
    body.putalpha(m); im.alpha_composite(body)
    return im

def place(lay, im, cx, cy, s=1.0, a=1.0):
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 0.004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    lay.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

def times(W):
    T = lambda i: W[i]["start"]
    d = dict(t3=T(8), tz=T(9), tiar=T(10), tcon=T(11), t3m=T(15), tdar=T(17), trun=T(19) + 0.02, tsec=T(23) + 0.02,
             tabs=T(26), end=8.62)
    d["land"] = 0.30
    d["lock"] = [0.40 + k * 0.05 for k in range(4)]          # ZILE drops in right after the 3: „3 ZILE” readable by 0.6 s
    d["kicks"] = [(d["land"], 9), (d["lock"][-1], 5), (d["t3"] - 0.02, 6), (d["tz"] + 0.12, 6), (d["t3m"] - 0.02, 9), (d["tsec"], 10)]
    return d

def slots(s, n):
    f = F(n); w = f.getlength(s); x = 540 - w / 2; out = []
    for ch in s:
        cw = f.getlength(ch); out.append(x + cw / 2); x += cw
    return out, w

def render(t, W):
    """Text layer (RGBA 1080x1920, camera coordinates)."""
    T = times(W); lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    fade = 1 - clamp((t - (T["end"] - 0.26)) / 0.24)
    if fade <= 0: return lay
    # ---- phase 1/2: „3 ZILE”
    if t < T["tdar"] + 0.22:
        out = ease((t - T["tdar"]) / 0.2) if t > T["tdar"] else 0          # flies off on „dar”
        k = ease((t - T["tiar"]) / 0.26) if t > T["tiar"] else 0           # shrinks to one line on „iar”
        oy = -90 * out; oa = (1 - out) * fade
        # the 3: falls from 2.4x, slams at 0.30 s, small bounce on the spoken „3”
        u = (t + 0.08) / (T["land"] + 0.08)
        if u < 1: s3 = lerp(2.4, 1.0, u ** 2.2); a3 = clamp((t + 0.08) / 0.1)
        else:
            v = t - T["land"]; s3 = 1 + 0.07 * math.exp(-v / 0.07) * math.cos(v * 30); a3 = 1
            v2 = t - (T["t3"] - 0.02)
            if 0 <= v2 < 0.4: s3 *= 1 + 0.09 * math.exp(-v2 / 0.08) * math.cos(v2 * 28)
        fl = max(0.0, 1 - (t - T["land"]) / 0.3) if t >= T["land"] else 0
        n3 = round(lerp(330, 150, k))
        # phase-2 layout: one line „3 ZILE” (size 150) centred at y 250
        Wt = F(150).getlength("3 ZILE"); left = 540 - Wt / 2
        x3 = lerp(540, left + F(150).getlength("3") / 2, k); y3 = lerp(330, 250, k)
        place(lay, word("3", n3, RED, round(0.5 + 0.4 * fl, 1)), x3, y3 + oy, s3, a3 * oa)
        nz = round(lerp(170, 150, k))
        xs, wz = slots("ZILE", nz)
        shift = lerp(0, (left + F(150).getlength("3 ")) - (540 - wz / 2), k)
        yz = lerp(560, 250, k)
        for i, (ch, cx) in enumerate(zip("ZILE", xs)):
            cx2 = cx + shift
            tl = T["lock"][i]
            if t >= tl - 0.1:
                v = t - (tl - 0.1); sl = lerp(1.6, 1, ease(v / 0.12)); al = clamp(v / 0.06)
                vz = t - (T["tz"] + 0.1)                     # punch on the spoken „zile”
                if 0 <= vz < 0.4: sl *= 1 + 0.12 * math.exp(-vz / 0.08) * math.cos(vz * 26)
                place(lay, word(ch, nz, RED), cx2, yz + oy, sl, al * oa)
        # red strike through „3 ZILE” on „concurența”
        if t > T["tcon"]:
            p = ease((t - T["tcon"]) / 0.3)
            x0 = 540 - (F(150).getlength("3 ZILE")) / 2 - 30; x1 = 540 + F(150).getlength("3 ZILE") / 2 + 30
            sl = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            ImageDraw.Draw(sl).line([(x0, 262 + oy), (lerp(x0, x1, p), 238 + oy)], fill=RED + (int(255 * oa),), width=16)
            lay.alpha_composite(sl)
        # „3 MINUTE” slams on „3”
        if t > T["t3m"] - 0.06:
            v = t - (T["t3m"] - 0.06); s = lerp(1.35, 1, ease(v / 0.14)); a = clamp(v / 0.06)
            n = 160
            while F(n).getlength("3 MINUTE") > 880: n -= 4
            place(lay, word("3 MINUTE", n, WHITE, 0.25), 540, 470 + oy, s, a * oa)
    # ---- phase 3: stopwatch 00:00 -> 00:53
    if t > T["tdar"] + 0.04:
        v = t - (T["tdar"] + 0.04); s = lerp(0.6, 1, ease(v / 0.2)); a = clamp(v / 0.12) * fade
        p = clamp((t - T["trun"]) / (T["tsec"] - T["trun"]))
        val = int(round(53 * (1 - (1 - p) ** 1.6)))
        done = t >= T["tsec"]
        if done:
            w2 = t - T["tsec"]; s *= 1 + 0.10 * math.exp(-w2 / 0.08) * math.cos(w2 * 26)
            v3 = t - T["tabs"]
            if 0 <= v3 < 0.6: s *= 1 + 0.06 * math.sin(clamp(v3 / 0.6) * math.pi)
        fl = max(0.0, 1 - (t - T["tsec"]) / 0.35) if done else 0
        txt = f"00:{val:02d}"
        place(lay, word(txt, 230, WHITE, round(0.6 * fl, 1) if done else 0.15, grad=done), 540, 380, s, a)
        # progress bar under it
        bw, bh, by = 620, 16, 560
        bar = Image.new("RGBA", (bw + 8, bh + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
        d.rounded_rectangle([4, 4, bw + 4, bh + 4], 8, fill=(255, 255, 255, 46))
        fw = int(bw * (val / 53) * (53 / 60))
        if fw > 8:
            row = Image.new("RGB", (fw, 1))
            for px in range(fw): row.putpixel((px, 0), gc(px / max(1, bw - 1)))
            fill = row.resize((fw, bh)).convert("RGBA"); mk = Image.new("L", (fw, bh)); ImageDraw.Draw(mk).rounded_rectangle([0, 0, fw - 1, bh - 1], 8, fill=255)
            fill.putalpha(mk); bar.alpha_composite(fill, (4, 4))
        place(lay, bar, 540, by, 1, a)
    return lay

def camera(t, W):
    """(zoom, dx, dy) for the whole hook stack: slow push + 2-frame kicks + punch-in on „absolut”."""
    T = times(W); z = 1.02 + 0.03 * clamp(t / T["end"]); dx = dy = 0
    for tk, amp in T["kicks"]:
        if 0 <= t - tk < 2 / 30:
            f = int(round((t - tk) * 30)); dy += amp * (1 if f == 0 else -0.5); dx += amp * 0.4 * (-1 if f == 0 else 0.5)
    v = t - (T["tabs"] - 0.02)
    if 0 <= v < 0.6: z *= 1 + 0.07 * (ease(v / 0.1) if v < 0.1 else 1 - ease((v - 0.1) / 0.5))
    return z, dx, dy

def wall_alpha():
    """How far the wall goes towards the navy plate, per row: 0.9 at the top, gone by y≈1300."""
    y = np.arange(1920, dtype=np.float32)
    return (0.9 * (1 - np.clip((y - 620) / 680, 0, 1) ** 1.5))[:, None]
WALL_A = wall_alpha()

def frame(t, W, vid, mask, plate):
    """vid/plate: RGB PIL 1080x1920, mask: L. Returns the finished hook frame (RGBA)."""
    T = times(W)
    fade = 1 - clamp((t - (T["end"] - 0.26)) / 0.24)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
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
