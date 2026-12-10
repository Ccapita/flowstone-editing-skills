#!/usr/bin/env python3
"""Round 2: shorten the pauses Codrin feels. Works on the v1 cut (versions/v1/cutF.mp4, same timeline as
versions/v1/words.json + edl.json). In each search window the silent run (< -42 dB) is cut to ~0.03 s of tail +
0.02 s before the next onset. Writes edit/cutF.mp4, edit/words.json, edit/edl.json (mapped) and edit/joins.json
(every jump cut on the new timeline, old segment joins included)."""
import json, subprocess
import numpy as np
SRC = "versions/v1/cutF.mp4"
WIN = [(0.30, 0.55), (2.31, 2.52), (4.25, 4.46), (6.30, 6.65), (11.66, 11.87), (13.18, 13.41), (17.12, 17.29), (18.62, 18.84), (22.15, 22.40), (24.86, 25.08),
       (25.94, 26.18), (27.28, 27.50), (29.80, 30.04), (36.76, 37.08), (40.44, 40.64), (45.24, 45.45)]
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
n = len(a) // 160; db = 20 * np.log10(np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9)
cuts = []
for s, e in WIN:
    seg = db[int(s * 100):int(e * 100)] < -42
    best, cur, st = (0, 0), 0, None
    for i, v in enumerate(list(seg) + [False]):
        if v and st is None: st = i
        if not v and st is not None:
            if i - st > best[1] - best[0]: best = (st, i)
            st = None
    r0, r1 = s + best[0] / 100 + 0.03, s + best[1] / 100 - 0.02
    if r1 - r0 >= 0.03: cuts.append((round(r0, 2), round(r1, 2)))
# frame-align (25 fps) so every kept piece is whole frames
cuts = [(round(x * 25) / 25, round(y * 25) / 25) for x, y in cuts]
cuts = [c for c in cuts if c[1] > c[0]]
print("cuts", cuts, "removed", round(sum(y - x for x, y in cuts), 2))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)
keep, t = [], 0.0
for x, y in cuts: keep.append((t, x)); t = y
keep.append((t, dur))
def m(t):
    out = t
    for x, y in cuts:
        if t >= y: out -= (y - x)
        elif t > x: out -= (t - x)
    return round(out, 3)
fc = "".join(f"[0:v]trim={x:.3f}:{y:.3f},setpts=PTS-STARTPTS[v{k}];[0:a]atrim={x:.3f}:{y:.3f},asetpts=PTS-STARTPTS,"
             f"afade=t=in:d=0.008,afade=t=out:st={y - x - 0.008:.3f}:d=0.008[a{k}];" for k, (x, y) in enumerate(keep))
fc += "".join(f"[v{k}][a{k}]" for k in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "25", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "edit/cutF.mp4"], check=True)
W = json.load(open("versions/v1/words.json"))
for w in W["words"]: w["start"], w["end"] = m(w["start"]), m(w["end"])
json.dump(W, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
E = json.load(open("versions/v1/edl.json"))
old_joins = [r["cut_start"] for r in E["ranges"][1:]]
for r in E["ranges"]: r["cut_start"] = m(r["cut_start"])
E["tighten_cuts_v1_time"] = cuts; E["total"] = m(dur)
json.dump(E, open("edit/edl.json", "w"), indent=1)
joins = sorted(set([m(j) for j in old_joins] + [m(x) for x, _ in cuts]))
json.dump(joins, open("edit/joins.json", "w"))
print("joins", joins)
for s in ("v", "a"):
    print(s, subprocess.run(["ffprobe", "-v", "error", "-select_streams", f"{s}:0", "-show_entries", "stream=duration", "-of", "csv=p=0",
                             "edit/cutF.mp4"], capture_output=True, text=True).stdout.strip())
