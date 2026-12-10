#!/usr/bin/env python3
"""DARK karaoke subtitles for the WHITE popout layout (FlowStone navy #0B0F17 + white halo), one word at a time.
Same CLI as captions.py; white captions are invisible on the white plate.
Generate karaoke subtitles (one word at a time) as a transparent PNG sequence.
Fixed style: Montserrat Black, white, UPPERCASE, one word, positioned at the edge with the video.
NO hard black outline (stroke) but a soft blurred SHADOW: invisible on black, readable
over bright B-roll (lesson: a white subtitle over a bright screen-recording disappeared).
Usage: python captions.py <cut_transcript.json> <out_dir> [fps=12] [size=100]
FlowStone: payoff words are drawn in the logo gradient (cyan #19E4F8 -> blue #3C6CF0 -> violet #8828DE).
  Mark them with "color": "grad" on the word in the caption JSON, or list them in CAP_GRAD="automat,non-stop".
  Romanian diacritics (ș ț ă â î) are in Montserrat; uppercase keeps them (Ș Ț Ă Â Î).
The times are ALREADY in the output timeline (ALWAYS transcribe the already-cut video).
NB: the transcriber mangles proper nouns / tech terms. Typos seen before, to patch in the
    caption JSON (the "text" field, times do NOT change): "Cloud"->"Claude", etc.
    BEFORE generating the subtitles, patch those errors in the JSON (substring replace on the
    "text" field of each word) and pass the CORRECTED transcript here. The card triggers in
    gen.py stay anchored to the ORIGINAL transcript (the word times don't change)."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TRANSCRIPT, OUT = sys.argv[1], sys.argv[2]
FPS = int(sys.argv[3]) if len(sys.argv) > 3 else 12
SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 66   # 66 = the white layout's settled size
W, H, CY = 1080, 1920, 700   # CY + overlay y=78 in compose => word sits at the video edge
# Font resolution: prefer the copy bundled with this skill, then the user's font folders.
def _find_font():
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [
        os.path.join(here, "..", "assets", "fonts", "Montserrat-VariableFont_wght.ttf"),
        os.path.expanduser("~/Library/Fonts/Montserrat-VariableFont_wght.ttf"),
        os.path.expanduser("~/.fonts/Montserrat-VariableFont_wght.ttf"),
        "/usr/share/fonts/truetype/montserrat/Montserrat-VariableFont_wght.ttf",
    ]
    env = os.environ.get("CAPTION_FONT")
    if env:
        cands.insert(0, env)
    for c in cands:
        if os.path.exists(c):
            return c
    raise SystemExit("Montserrat font not found. Set CAPTION_FONT=/path/to/Montserrat.ttf "
                     "or keep assets/fonts/Montserrat-VariableFont_wght.ttf in the skill.")
FONT = _find_font()

os.makedirs(OUT, exist_ok=True)
d = json.load(open(TRANSCRIPT))
ws = [w for w in d["words"] if w.get("type") != "spacing" and w.get("start") is not None]
GRAD_WORDS = {x.strip().lower() for x in os.environ.get("CAP_GRAD", "").split(",") if x.strip()}
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def grad_color(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a) if b > a else 0
            return tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return STOPS[-1][1]
ents = []
for i, w in enumerate(ws):
    a = w["start"]; nxt = ws[i+1]["start"] if i+1 < len(ws) else a+0.4
    b = min(nxt, a+1.0); b = b if b > a else a+0.12
    # user feedback: no trailing punctuation on karaoke words ("SKILL," -> "SKILL")
    raw = w["text"].strip().rstrip(",.;:!?")
    g = w.get("color") == "grad" or raw.lower() in GRAD_WORDS
    ents.append((a, b, raw.upper(), g))

def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([900])   # Black
    except Exception: pass
    return f
F = font(SIZE)
total = ws[-1]["end"] + 0.3
n = int(total*FPS)
for i in range(n):
    t = i/FPS; hit = next(((txt, g) for a, b, txt, g in ents if a <= t < b), None)
    word, isgrad = hit if hit else (None, False)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if word:
        dr = ImageDraw.Draw(img); bb = dr.textbbox((0, 0), word, font=F); tw = bb[2]-bb[0]
        x = (W-tw)//2
        # SOFT shadow (no hard stroke): blurred semi-transparent black text -> readable halo
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((x, CY+4), word, font=F, fill=(255, 255, 255, 170))
        ds.text((x, CY), word, font=F, fill=(255, 255, 255, 170))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9)))
        if isgrad:   # FlowStone payoff: one continuous logo gradient across the word
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((x, CY), word, font=F, fill=255)
            row = Image.new("RGB", (max(1, tw), 1))
            for px in range(row.width): row.putpixel((px, 0), grad_color(px / max(1, row.width - 1)))
            fill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fill.paste(row.resize((row.width, H)), (x + bb[0], 0))
            fill.putalpha(m); img = Image.alpha_composite(img, fill)
        else:
            ImageDraw.Draw(img).text((x, CY), word, font=F, fill=(11, 15, 23, 255))   # FlowStone navy ink on top
    img.save(f"{OUT}/{i:05d}.png")
print(f"caption frames: {n} ({len(ents)} words) -> {OUT}")
