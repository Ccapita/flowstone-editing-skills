#!/usr/bin/env python3
"""Compose the FlowStone tier-list popout reel from a project config.

Layer order (bottom to top):
    cards (navy plate + board)
      -> navy cover + B-roll card + its shadow, inside each B-roll window
      -> speaker-card drop shadow
      -> speaker video, alpha-masked into the rounded card
      -> head cut-out drawn OVER the card's top edge
      -> gradient hairline border
      -> captions

usage: python compose.py [project.json] [-o out.mp4] [-t seconds]

project.json:
{
  "cut":       "edit/final.mp4",        # 9:16 cut of record - supplies the AUDIO
  "cut_wide":  "edit/final_wide.mp4",   # wide speaker plate (VID_W x VID_H)
  "matte":     "edit/final_matte.mp4",  # person matte, frame-aligned with cut
  "cards":     "cards/cards_all.mp4",
  "captions":  "edit/capt",
  "out":       "renders/FINAL.mp4",
  "music":  {...}  OPTIONAL - FlowStone reels render WITHOUT music; Codrin adds it from the Instagram library
  "broll":  [{"file": "broll/a.mp4", "at": 0.0, "until": 1.84, "trim": [0.40, 2.24]}]
}

Every path is relative to the project root (the config's own folder).
"""
import argparse, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import (FR_X, FR_Y, FR_W, FR_H, VID_W, VID_H, POP_TOP, POP_H,
                    POP_SRC_Y, CROP_SRC_Y, BR_X, BR_Y, BR_W, BR_H,
                    MATTE_SRC_W, MATTE_SRC_H, MATTE_SCALE, MATTE_OX, FPS)

ap = argparse.ArgumentParser()
ap.add_argument("config", nargs="?", default="project.json")
ap.add_argument("-o", "--out")
ap.add_argument("-t", "--duration", type=float, help="render only the first N seconds")
args = ap.parse_args()

root = os.path.dirname(os.path.abspath(args.config)) or "."
cfg = json.load(open(args.config))
os.chdir(root)


def P(key, default=None):
    return cfg.get(key, default)


CUT = P("cut", "edit/final.mp4")
WIDE = P("cut_wide", "edit/final_wide.mp4")
MATTE = P("matte", "edit/final_matte.mp4")
CARDS = P("cards", "cards/cards_all.mp4")
CAPT = P("captions", "edit/capt")
OUT = args.out or P("out", "renders/FINAL.mp4")
music = P("music", {})
broll = P("broll", [])

for f in (CUT, WIDE, MATTE, CARDS):
    if not os.path.exists(f):
        sys.exit(f"missing input: {f}")
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", CUT], capture_output=True,
                           text=True).stdout.strip())

# ---------------------------------------------------------------- inputs
inputs, idx = [], {}


def add(*a, label=None):
    inputs.extend(a)
    n = len([x for x in inputs if x == "-i"]) - 1
    if label:
        idx[label] = n
    return n


add("-i", CARDS, label="cards")
add("-i", "seg/frame_shadow.png", label="fshadow")
add("-i", WIDE, label="wide")
add("-i", "seg/frame_mask.png", label="fmask")
add("-i", MATTE, label="matte")
add("-i", "seg/frame_border.png", label="fborder")
add("-framerate", str(FPS), "-i", f"{CAPT}/%05d.png", label="capt")
add("-i", CUT, label="audio")
if music:
    add("-ss", str(music.get("start", 0)), "-i", music["file"], label="music")
if broll:
    add("-i", "seg/broll_mask.png", label="bmask")
    add("-i", "seg/broll_shadow.png", label="bshadow")
    # A STILL plate. An infinite lavfi colour source never EOFs and the encode
    # runs forever - see ERRORS in SKILL.md.
    add("-i", "seg/broll_cover.png", label="bcover")
for i, b in enumerate(broll):
    add("-i", b["file"], label=f"broll{i}")

fc = []

# ---------------------------------------------------------------- speaker card
fc.append(f"[{idx['wide']}:v]split=2[va][vb]")
fc.append(f"[va]crop={FR_W}:{FR_H}:0:{CROP_SRC_Y},format=rgba[vis]")
fc.append(f"[{idx['fmask']}:v]format=gray[mk]")
fc.append("[vis][mk]alphamerge[visa]")
fc.append(f"[vb]crop={VID_W}:{POP_H}:0:{POP_SRC_Y},format=rgba[popr]")
# The matte was computed on the 9:16 chain; re-project it into the wide plate's
# geometry (pure scale + x offset - both are crops of the same master).
mw, mh = round(MATTE_SRC_W * MATTE_SCALE), round(MATTE_SRC_H * MATTE_SCALE)
fc.append(f"[{idx['matte']}:v]scale={mw}:{mh},"
          f"pad={VID_W}:{VID_H}:{MATTE_OX}:0:color=black,"
          f"crop={VID_W}:{POP_H}:0:{POP_SRC_Y},format=gray[pmk]")
fc.append("[popr][pmk]alphamerge[popa]")

# ---------------------------------------------------------------- B-roll cards
prev = f"[{idx['cards']}:v]"
if broll:
    en = "+".join(f"between(t\\,{b['at']}\\,{b['until']})" for b in broll)
    fc.append(f"{prev}[{idx['bcover']}:v]overlay=0:0:enable='{en}'[bc0]")
    fc.append(f"[bc0][{idx['bshadow']}:v]overlay=0:0:enable='{en}'[bc1]")
    prev = "[bc1]"
    if len(broll) > 1:
        fc.append(f"[{idx['bmask']}:v]format=gray,split={len(broll)}" +
                  "".join(f"[bm{i}]" for i in range(len(broll))))
    else:
        fc.append(f"[{idx['bmask']}:v]format=gray[bm0]")
    for i, b in enumerate(broll):
        ta, tb = b.get("trim", [0, b["until"] - b["at"]])
        fc.append(f"[{idx[f'broll{i}']}:v]trim={ta}:{tb},setpts=PTS-STARTPTS,fps={FPS},"
                  f"scale={BR_W}:{BR_H},format=rgba[br{i}r]")
        fc.append(f"[br{i}r][bm{i}]alphamerge,setpts=PTS+{b['at']}/TB[br{i}]")
        fc.append(f"{prev}[br{i}]overlay={BR_X}:{BR_Y}:"
                  f"enable='between(t\\,{b['at']}\\,{b['until']})'[bo{i}]")
        prev = f"[bo{i}]"

# ---------------------------------------------------------------- stack
fc.append(f"{prev}[{idx['fshadow']}:v]overlay=0:0[s1]")
fc.append(f"[s1][visa]overlay={FR_X}:{FR_Y}[s2]")
fc.append(f"[s2][popa]overlay={FR_X}:{POP_TOP}[s3]")
fc.append(f"[s3][{idx['fborder']}:v]overlay=0:0[s4]")
# Caption lead, in FRAMES. captions.py numbers from 00000, so PNG i maps to output
# frame i and the default is 0 - VERIFY per project with select=eq(n\,N) on a word
# boundary (see the checklist). A project whose sequence starts at 00001 needs 1.
cap_lead = int(P("caption_lead_frames", 0))
if cap_lead:
    fc.append(f"[{idx['capt']}:v]setpts=PTS-{cap_lead}/{FPS}/TB[cap]")
else:
    fc.append(f"[{idx['capt']}:v]copy[cap]")
fc.append("[s4][cap]overlay=0:0[vout]")

# ---------------------------------------------------------------- audio
fc.append(f"[{idx['audio']}:a]loudnorm=I=-16:TP=-1.5:LRA=11[a1]")
if music:
    fo = float(music.get("fade_out", 1.1))
    fc.append(f"[{idx['music']}:a]volume={music.get('vol', 0.17)},"
              f"afade=t=out:st={max(0, dur - fo):.3f}:d={fo}[a2]")
    fc.append("[a1][a2]amix=inputs=2:duration=first:normalize=0,"
              "alimiter=limit=0.891:level=false[aout]")
else:
    fc.append("[a1]alimiter=limit=0.891:level=false[aout]")

cmd = (["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs +
       ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]"] +
       # the CUT sets the length: captions and cards run a little past the last word
       ["-t", str(min(args.duration, dur) if args.duration else dur)] +
       ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", OUT])
subprocess.run(cmd, check=True)

info = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                       "stream=codec_type,width,height,duration", "-of", "csv=p=0", OUT],
                      capture_output=True, text=True).stdout.strip()
print(f"composed -> {OUT}\n{info}")
