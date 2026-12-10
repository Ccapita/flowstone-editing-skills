#!/usr/bin/env python3
"""Measure the head-top range across the whole cut, in CANVAS coordinates.

Two layout numbers depend on this:
  * VID_Y0   - so the head breaks the card edge by POP px at the MEDIAN
  * CAPTION_CY - the caption sits between the B-roll card's bottom and the MINIMUM

Use the MINIMUM (or p5 when the extremes sit in one short stretch) for the caption, never the median:
placing the caption off the median puts it through the hair on the frames where the speaker sits tallest.

usage: python head_top.py edit/final_matte.mp4 [--fps 5]
"""
import argparse, io, os, re, subprocess, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import (VID_Y0, MATTE_SCALE, MATTE_SRC_W, MATTE_SRC_H,
                    FR_Y, BR_Y, BR_H, CAPTION_CY, CAPTION_SIZE)
BOARD_BOTTOM = 805                              # board panel bottom (gen.py BOARD_TOP + BH)

ap = argparse.ArgumentParser()
ap.add_argument("matte", help="the matte video, frame-aligned with the cut")
ap.add_argument("--fps", type=float, default=5.0)
a = ap.parse_args()

mw = round(MATTE_SRC_W * MATTE_SCALE)
mh = round(MATTE_SRC_H * MATTE_SCALE)
p = subprocess.run(["ffmpeg", "-v", "error", "-i", a.matte, "-vf",
                    f"fps={a.fps},scale={mw}:{mh}", "-f", "image2pipe",
                    "-vcodec", "png", "pipe:1"], capture_output=True)
sig = b"\x89PNG\r\n\x1a\n"
starts = [m.start() for m in re.finditer(re.escape(sig), p.stdout)]
if not starts:
    sys.exit("no frames decoded")

tops = []
for k, st in enumerate(starts):
    en = starts[k + 1] if k + 1 < len(starts) else len(p.stdout)
    arr = np.array(Image.open(io.BytesIO(p.stdout[st:en])).convert("L"))
    rows = np.where((arr > 110).any(axis=1))[0]
    if len(rows):
        tops.append(rows[0] + VID_Y0)
tops.sort()
n = len(tops)
mn, md = tops[0], tops[n // 2]
print(f"  frames sampled : {n}")
print(f"  head-top canvas: min {mn}   p10 {tops[n//10]}   median {md}   max {tops[-1]}")

print(f"\n  layout check (layout.py):")
print(f"    VID_Y0 {VID_Y0}: head breaks the card edge by {FR_Y - md}px at the median, "
      f"{FR_Y - mn}px at most, {FR_Y - tops[-1]}px at least")
band_top = max(BR_Y + BR_H, BOARD_BOTTOM)
half = CAPTION_SIZE * 0.37                      # glyph half-height, roughly
print(f"    caption corridor: {band_top} (board / B-roll bottom) .. {mn} (highest hair) "
      f"= {mn - band_top}px")
print(f"    CAPTION_CY {CAPTION_CY}: glyphs ~{CAPTION_CY-half:.0f}..{CAPTION_CY+half:.0f}"
      f"  -> {'OK' if CAPTION_CY - half > band_top and CAPTION_CY + half < mn else 'COLLIDES - move it'}")
