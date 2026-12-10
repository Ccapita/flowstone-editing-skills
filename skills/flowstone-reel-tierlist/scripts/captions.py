#!/usr/bin/env python3
"""FlowStone captions as a transparent PNG sequence: 2-3 words at a time, bold white, keyword in the logo gradient.

CLAUDE.md rules: 2-3 words at once, bold, white, the keyword coloured; Romanian diacritics kept (Montserrat Black
has every glyph: Ș Ț Ă Â Î). Placement: centred in the corridor between the board and the speaker's head
(layout.CAPTION_CY), never over the face.

usage: captions.py <cut_transcript.json> <out_dir> [fps] [size] [centre_y]
Times are already in the output timeline (always transcribe the CUT, not the raw).

Keywords (gradient): mark a word with "color": "grad" in the transcript, or list them:
    CAP_GRAD="claude,chatgpt,s,d" python captions.py ...
Matching ignores case, diacritics and punctuation. Use it on the tool names and the verdict letters,
not on every word.

A group breaks after 3 words (4 when the 3rd is a number, so it keeps its unit), after punctuation, on a pause > 0.30 s, or when it would be wider than 940 px.
"""
import json, os, re, sys, unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import W, H, CAPTION_CY, CAPTION_SIZE, FPS as LAYOUT_FPS

TRANSCRIPT, OUT = sys.argv[1], sys.argv[2]
FPS = int(sys.argv[3]) if len(sys.argv) > 3 else LAYOUT_FPS
SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else CAPTION_SIZE
CENTER_Y = int(sys.argv[5]) if len(sys.argv) > 5 else CAPTION_CY
MAX_W, GAP, MAX_WORDS = 940, 0.30, 3
STOPS = [(0.0, (0x19, 0xE4, 0xF8)), (0.52, (0x3C, 0x6C, 0xF0)), (1.0, (0x88, 0x28, 0xDE))]


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))


GRAD = {norm(x) for x in os.environ.get("CAP_GRAD", "").split(",") if x.strip()}


def grad_color(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a)
            return tuple(round(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)) + (255,)
    return STOPS[-1][1] + (255,)


def _find_font():
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.environ.get("CAPTION_FONT"),
              os.path.join(here, "..", "assets", "fonts", "Montserrat-VariableFont_wght.ttf")):
        if c and os.path.exists(c):
            return c
    raise SystemExit("Montserrat not found - set CAPTION_FONT")


F = ImageFont.truetype(_find_font(), SIZE)
try:
    F.set_variation_by_axes([900])          # Black
except Exception:
    pass
SPACE = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(" ", font=F)

d = json.load(open(TRANSCRIPT, encoding="utf-8"))
ws = [w for w in d["words"] if w.get("type") != "spacing" and w.get("start") is not None]


def label(w):
    return w["text"].strip().upper().rstrip(",.;:!?")


def width(txt):
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(txt, font=F)


groups, cur = [], []
for i, w in enumerate(ws):
    if cur:
        prev = cur[-1]
        # a number stays with its unit ("3 ORE", "1.500 LEI"): never close a group on a numeral
        full = len(cur) >= MAX_WORDS and not re.fullmatch(r"[\d.,%]+", prev["text"].strip())
        brk = (full or len(cur) >= MAX_WORDS + 1 or prev["text"].rstrip()[-1:] in ",.;:!?"
               or w["start"] - prev["end"] > GAP
               or width(" ".join(label(x) for x in cur + [w])) > MAX_W)
        if brk:
            groups.append(cur)
            cur = []
    cur.append(w)
if cur:
    groups.append(cur)

ents = []
for gi, g in enumerate(groups):
    a = g[0]["start"]
    nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.4
    b = min(nxt, g[-1]["end"] + 0.6)
    ents.append((a, max(b, a + 0.15), [(label(w), w.get("color") == "grad" or norm(w["text"]) in GRAD) for w in g]))

os.makedirs(OUT, exist_ok=True)
total = ws[-1]["end"] + 0.3
n = int(total * FPS)
for i in range(n):
    t = i / FPS
    hit = next((parts for a, b, parts in ents if a <= t < b), None)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if hit:
        dr = ImageDraw.Draw(img)
        line = " ".join(p for p, _ in hit)
        bb = dr.textbbox((0, 0), line, font=F)
        x0 = (W - (bb[2] - bb[0])) // 2 - bb[0]
        y = CENTER_Y - (bb[1] + bb[3]) // 2      # centre the glyphs, not the em box
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        ds.text((x0, y + 4), line, font=F, fill=(0, 0, 0, 200))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9)))
        x = x0
        for word, isgrad in hit:
            ww = dr.textlength(word, font=F)
            if isgrad:   # one continuous logo gradient across the word
                m = Image.new("L", (W, H), 0)
                ImageDraw.Draw(m).text((x, y), word, font=F, fill=255)
                row = Image.new("RGBA", (max(1, int(ww)), 1))
                for px in range(row.width):
                    row.putpixel((px, 0), grad_color(px / max(1, row.width - 1)))
                fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                fill.paste(row.resize((row.width, H)), (int(x), 0))
                img.paste(fill, (0, 0), m)
            else:
                ImageDraw.Draw(img).text((x, y), word, font=F, fill=(255, 255, 255, 255))
            x += ww + SPACE
    img.save(f"{OUT}/{i:05d}.png")

widest = max((width(" ".join(p for p, _ in parts)) for _, _, parts in ents), default=0)
print(f"caption frames: {n} ({len(ents)} groups, {len(ws)} words) -> {OUT}")
print(f"  centre_y={CENTER_Y} size={SIZE} widest group={widest:.0f}px (max {MAX_W})")
