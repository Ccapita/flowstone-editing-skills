#!/usr/bin/env python3
"""Rip the product logos straight out of the screen recording and auto-fit them.

A tier tile shows its mark at ~62px. A 100px crop off the TierMaker board downscales
crisper than any redraw, and keeping each icon's own background (black for Perplexity /
Grok / NotebookLM, white for the rest) reads correctly as an app icon. Do NOT hand-author
brand SVGs for this - approximated marks look worse than real ones, and the tile carries
the name in type anyway so recognition never rests on the mark alone.

Two kinds of tile exist on a TierMaker board and they need different handling:

  DARK   the logo sits directly on the tile's own dark ground. Auto-fit works: take the
         modal corner colour as the background, threshold, and use the mark's bbox.
  LIGHT  the tile is a white card with the logo ABOVE a baked-in text label. Auto-fit
         grabs the whole card (label included), so give an explicit crop of the logo
         only and pad it on white.

usage:
    python extract_marks.py <frame.png> <out_dir> <spec.json>

spec.json:
{
  "dark":  {"gemini": [380,329,100,98], "perplexity": [380,429,100,98]},
  "light": {"claude": [597,439,68,60],  "chatgpt": [397,733,68,68]},
  "pad":   {"dark": 1.40, "light": 1.30}
}
Boxes are [x, y, w, h] in the FULL-RES frame. Grab the frame with:
    ffmpeg -ss <t> -i screen.mov -frames:v 1 -q:v 1 frame.png

Always contact-sheet the result and LOOK at it before building cards - the usual misses
are a sliver of the baked label at the bottom and the white card's rounded corner
showing as dark specks in the top corners. Nudge the box by 2-3px and re-run.
"""
import json, os, sys
import numpy as np
from PIL import Image

if len(sys.argv) < 4:
    sys.exit(__doc__)
FRAME, OUT, SPEC = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.load(open(SPEC))
pad = spec.get("pad", {})
PAD_DARK, PAD_LIGHT = pad.get("dark", 1.40), pad.get("light", 1.30)

im = Image.open(FRAME).convert("RGB")
os.makedirs(OUT, exist_ok=True)
made = []


def square(mark, bgc, pad_factor):
    mw, mh = mark.size
    side = int(max(mw, mh) * pad_factor)
    chip = Image.new("RGB", (side, side), bgc)
    chip.paste(mark, ((side - mw) // 2, (side - mh) // 2))
    return chip.resize((320, 320), Image.LANCZOS)


for key, (x, y, w, h) in spec.get("dark", {}).items():
    t = im.crop((x, y, x + w, y + h))
    a = np.array(t).astype(int)
    bg = np.median(np.array([a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]), axis=0)
    ys, xs = np.where(np.abs(a - bg).sum(axis=2) > 60)
    if not len(xs):
        print(f"  !! {key}: nothing found against the corner colour - check the box")
        continue
    mark = t.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    square(mark, tuple(int(v) for v in bg), PAD_DARK).save(f"{OUT}/{key}.png")
    made.append((key, mark.size, "dark"))

for key, (x, y, w, h) in spec.get("light", {}).items():
    mark = im.crop((x, y, x + w, y + h))
    square(mark, (255, 255, 255), PAD_LIGHT).save(f"{OUT}/{key}.png")
    made.append((key, mark.size, "light"))

for k, sz, kind in made:
    print(f"  {k:14s} {sz[0]:3d}x{sz[1]:<3d} {kind}")

sheet = Image.new("RGB", (len(made) * 170, 200), (20, 20, 17))
for i, (k, _, _) in enumerate(made):
    sheet.paste(Image.open(f"{OUT}/{k}.png").resize((150, 150), Image.LANCZOS),
                (i * 170 + 10, 25))
sheet.save(f"{OUT}/_contact.png")
print(f"\n{len(made)} marks -> {OUT}    LOOK AT {OUT}/_contact.png before building cards")
