#!/usr/bin/env python3
"""Layer sound effects under the card animations. Video is copied; only audio is remixed.

The palette is deliberately quiet — this look is calm and editorial, so the kit is ticks,
soft pops and paper-ish whooshes. The rubber stamp is the only loud cue, which is what
makes it land. Cues are anchored to WORD INDICES, not absolute times, so they survive a
re-cut: re-run after any timeline change and they follow the words.

usage: python sfx.py <in.mp4> <out.mp4> <transcript.json> <cues.json>

cues.json:
[ {"sfx":"whoosh", "word":10, "offset":-0.08, "vol":0.20, "note":"cut off the B-roll"},
  {"sfx":"stamp",  "word":127, "offset":0.55, "vol":0.38} ]

Standard kit (assets/sfx): tick, pop, whoosh, ding, stamp, boom, shatter.
Typical volumes: tick 0.13-0.26 · pop 0.18-0.22 · whoosh 0.15-0.20 · ding 0.30 · stamp 0.38-0.45
"""
import json, os, subprocess, sys

IN, OUT, TR, CUES = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
SFX = os.environ.get("SFX_DIR",
                     os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "..", "assets", "sfx"))

WS = [w for w in json.load(open(TR))["words"]
      if w.get("type") != "spacing" and w.get("start") is not None]
cues = json.load(open(CUES))

resolved = []
for c in cues:
    t = c["time"] if "time" in c else round(WS[c["word"]]["start"] + c.get("offset", 0), 3)
    if t < 0:
        continue
    resolved.append((c["sfx"], t, c.get("vol", 0.2), c.get("note", "")))
resolved.sort(key=lambda x: x[1])

inputs, filters, labels = ["-i", IN], [], []
for n, (name, t, vol, _) in enumerate(resolved, start=1):
    f = os.path.join(SFX, f"{name}.mp3")
    if not os.path.exists(f):
        sys.exit(f"missing sfx: {f}")
    inputs += ["-i", f]
    ms = max(0, int(round(t * 1000)))
    filters.append(f"[{n}:a]volume={vol},adelay={ms}|{ms}[s{n}]")
    labels.append(f"[s{n}]")

mix = ("[0:a]" + "".join(labels) +
       f"amix=inputs={len(resolved)+1}:normalize=0:duration=first,"
       "alimiter=limit=0.891:level=false[aout]")

subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs +
               ["-filter_complex", ";".join(filters + [mix]),
                "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", OUT], check=True)

for name, t, vol, note in resolved:
    print(f"  {t:7.2f}  {name:<7} {vol:<5} {note}")
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", OUT, "-af", "volumedetect",
                      "-f", "null", "-"], capture_output=True, text=True).stderr
for line in out.splitlines():
    if "max_volume" in line or "mean_volume" in line:
        print("  " + line.split("]")[-1].strip())
print(f"sfx: {len(resolved)} cues -> {OUT}")
