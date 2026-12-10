#!/usr/bin/env python3
"""Person matte for the head popout, built FROM the wide plate (so the re-projection is an identity).

Replaces the original rembg/u2net pass: `npx hyperframes remove-background` runs locally on CoreML
(~9 fps on 1000x1778, tested 4 Oct 2026), writes a transparent WebM, and this script pulls its alpha
into a grey matte MP4 and muxes the cut's audio back in.

usage: python matte.py edit/final_wide.mp4 edit/final.mp4 edit/final_matte.mp4

Checks that wide, cut and matte have the SAME frame count: a short matte silently drops the head popout
on the last frames (see ERRORS in SKILL.md). No -shortest anywhere.
"""
import subprocess, sys
from pathlib import Path

if len(sys.argv) != 4:
    sys.exit(__doc__)
wide, cut, out = (Path(p) for p in sys.argv[1:])
for f in (wide, cut):
    if not f.exists():
        sys.exit(f"missing input: {f}")
webm = out.with_suffix(".person.webm")
grey = out.with_suffix(".grey.mp4")


def frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


if not webm.exists():   # the slow step; delete the .webm to redo it after a re-cut
    subprocess.run(["npx", "--yes", "hyperframes", "remove-background", str(wide), "-o", str(webm),
                    "--device", "auto", "--quality", "best"], check=True)
# libvpx-vp9 must be named BEFORE -i, or ffmpeg's native decoder drops the alpha plane
subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", str(webm),
                "-vf", "alphaextract,format=gray", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                str(grey)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(grey), "-i", str(cut), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", str(out)], check=True)
grey.unlink()

n = {p: frames(p) for p in (cut, wide, out)}
print("  nb_frames: " + "   ".join(f"{p.name} {k}" for p, k in n.items()))
if len(set(n.values())) != 1:
    sys.exit("FRAME COUNT MISMATCH: the popout will be lost on the last frames. Fix before composing.")
print(f"matte -> {out}")
