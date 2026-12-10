#!/usr/bin/env python3
"""Head-popout RGBA strip sequence for compose_white.sh, WITHOUT rembg (Codrin's choice, 8 Oct 2026).

`npx hyperframes remove-background` (local, CoreML, ~9 fps on 1080 wide) cuts the speaker out of the final cut into a
transparent WebM; this script crops the strip that pops above the frame line and writes it as RGBA PNGs at 25 fps,
exactly what compose_white.sh overlays at y=870.

usage: python popout.py edit/cutF.mp4 seg [--crop-y N]

Layout (compose_white.sh): the cut is scaled to 1080 wide; the frame shows src rows CROP_Y..CROP_Y+810 at screen
y 1080..1890, and the popout strip (src rows CROP_Y-210..CROP_Y) overlays at screen y 870. The script MEASURES the
head-top on the matte and sets CROP_Y = median head-top + 100 (the head breaks the frame edge by ~100 px), unless you
pass --crop-y. It writes seg/layout.env (CROP_Y=...), which compose_white.sh reads. Codrin's framing has a lot of
headroom: first.MP4 needs CROP_Y ~800, not the yoom default 630.
Keeps seg/person.webm (the slow step): delete it after a re-cut. Checks the strip count against the cut's frames at 25 fps.
"""
import argparse, glob, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("cut")
ap.add_argument("seg")
ap.add_argument("--crop-y", type=int, help="override the measured crop (src row of the frame top)")
STRIP = 210
a = ap.parse_args()

os.makedirs(os.path.join(a.seg, "popout"), exist_ok=True)
plate = os.path.join(a.seg, "plate1080.mp4")
webm = os.path.join(a.seg, "person.webm")

if not os.path.exists(webm):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.cut, "-vf", "scale=1080:-2,fps=25", "-an",
                    "-c:v", "libx264", "-crf", "16", plate], check=True)
    subprocess.run(["npx", "--yes", "hyperframes", "remove-background", plate, "-o", webm, "--quality", "best"], check=True)

# measure the head-top (first row with person alpha) at 5 fps
import io, re
import numpy as np
from PIL import Image
raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", webm, "-vf", "fps=5,alphaextract",
                      "-f", "image2pipe", "-vcodec", "png", "pipe:1"], capture_output=True).stdout
sig = b"\x89PNG\r\n\x1a\n"
starts = [m.start() for m in re.finditer(re.escape(sig), raw)]
tops = []
for k, st in enumerate(starts):
    arr = np.array(Image.open(io.BytesIO(raw[st:starts[k + 1] if k + 1 < len(starts) else len(raw)])).convert("L"))
    rows = np.where((arr[:, 270:810] > 110).any(axis=1))[0]   # centre columns: ignores chair edges / shoulders
    if len(rows):
        tops.append(int(rows[0]))
tops.sort()
med = tops[len(tops) // 2] if tops else 530
crop_y = a.crop_y if a.crop_y is not None else med + 100
src_h = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                            "-of", "csv=p=0", webm], capture_output=True, text=True).stdout.strip())
crop_y = max(STRIP, min(crop_y, src_h - 810))
print(f"head-top src: min {tops[0] if tops else '?'}  median {med}  max {tops[-1] if tops else '?'}  -> CROP_Y {crop_y}")
open(os.path.join(a.seg, "layout.env"), "w").write(f"CROP_Y={crop_y}\n")

for f in glob.glob(os.path.join(a.seg, "popout", "*.png")):
    os.remove(f)
# libvpx-vp9 must be named BEFORE -i, or ffmpeg's built-in VP9 decoder drops the alpha plane.
subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", webm,
                "-vf", f"crop=1080:{STRIP}:0:{crop_y - STRIP},format=rgba", "-start_number", "0",
                os.path.join(a.seg, "popout", "%05d.png")], check=True)

# Keep only what is CONNECTED to the frame edge (the head). remove-background sometimes keeps a bright ceiling
# light / vent above the head, which would float over the frame (seen on first.MP4, 8 Oct 2026).
from PIL import ImageDraw, ImageFilter
for f in sorted(glob.glob(os.path.join(a.seg, "popout", "*.png"))):
    im = Image.open(f).convert("RGBA")
    al = im.getchannel("A")
    bw = al.point(lambda v: 255 if v > 110 else 0)
    w, h = bw.size
    for x in range(w):
        if bw.getpixel((x, h - 1)) == 255:
            ImageDraw.floodfill(bw, (x, h - 1), 128)
    keep = bw.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(5))
    im.putalpha(Image.fromarray(np.minimum(np.array(al), np.array(keep))))
    im.save(f)

n = len(glob.glob(os.path.join(a.seg, "popout", "*.png")))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.cut],
                           capture_output=True, text=True).stdout.strip())
want = round(dur * 25)
print(f"popout strips: {n} (cut {dur:.2f}s -> {want} at 25 fps) -> {a.seg}/popout/")
if abs(n - want) > 1:
    sys.exit("FRAME COUNT MISMATCH: the head popout would drift or vanish at the end. Fix before composing.")
