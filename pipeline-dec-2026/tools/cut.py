"""Tăietura comună (2–5 dec): scoate pauzele >= MIN s măsurate pe nivel (20 ms, prag dB, din edit/db20.npy făcut de pauze.py),
cu AER s pe fiecare parte. Zoom 1,3× ancorat jos, centrat pe CX. Pauze în plus/în minus: --skip a-b (nu tăia) / --cut a-b (taie).
Ieșiri: edit/edl.json, edit/cut.mp4 (1080x1920, 30 fps, fără audio), edit/voice.wav, edit/cut_preview.mp4 (540p cu sunet).
Rulare: python3 cut.py <proiect> <fata_x 0..1> [--th -34] [--min 0.3] [--skip 7.6-8.1] [--cut 20.1-20.9] [--preview]"""
import json, subprocess, sys, argparse
from pathlib import Path
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("proj"); ap.add_argument("fx", type=float)
ap.add_argument("--th", type=float, default=-34); ap.add_argument("--min", type=float, default=0.3); ap.add_argument("--air", type=float, default=0.08)
ap.add_argument("--skip", action="append", default=[]); ap.add_argument("--cut", action="append", default=[]); ap.add_argument("--preview", action="store_true")
ap.add_argument("--end", type=float, default=None); ap.add_argument("--cy", type=int, default=None)
A = ap.parse_args(); P = Path(A.proj).resolve(); SRC = P / "src/v.MP4"
db = np.load(P / "edit/db20.npy"); n = len(db); sp = db > A.th
gaps, k = [], 0
while k < n:
    if not sp[k]:
        j = k
        while j < n and not sp[j]: j += 1
        a, b = k * 0.02, j * 0.02
        if b - a >= A.min or k == 0 or j == n: gaps.append((a, b))
        k = j
    else: k += 1
rng = lambda s: tuple(float(x) for x in s.split("-"))
for s in A.skip:
    a, b = rng(s); gaps = [g for g in gaps if not (g[0] < b and g[1] > a)]
for s in A.cut: gaps.append(rng(s))
gaps.sort()
end = A.end or n * 0.02
KEEP, cur = [], 0.0
for a, b in gaps:
    s0 = cur if cur == 0.0 and a <= 0.02 else cur
    if a <= 0.02: cur = max(0.0, b - A.air); continue
    if a - cur > 0.05: KEEP.append((round(cur, 2), round(min(a + A.air, end), 2)))
    cur = max(b - A.air, 0)
    if b >= end - 0.02: cur = None; break
if cur is not None and end - cur > 0.05: KEEP.append((round(cur, 2), round(end, 2)))
(P / "edit/edl.json").write_text(json.dumps(KEEP))
parts = [f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
         f"afade=t=in:d=0.01,afade=t=out:st={b - a - 0.012:.3f}:d=0.012[a{i}]" for i, (a, b) in enumerate(KEEP)]
m = len(KEEP)
cat = ";".join(parts) + ";" + "".join(f"[v{i}][a{i}]" for i in range(m)) + f"concat=n={m}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", cat + ";[v]scale=540:-2,fps=30[vs]",
                "-map", "[vs]", "-map", "[a]", "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-c:a", "aac",
                "-b:a", "160k", str(P / "edit/cut_preview.mp4")], check=True)
if not A.preview:
    CW, CH = 1662, 2954
    CX = int(min(max(A.fx * 2160 - CW / 2, 0), 2160 - CW)); CY = 3840 - CH if A.cy is None else A.cy
    GRADE = (f"crop={CW}:{CH}:{CX}:{CY},scale=1080:1920:flags=lanczos,fps=30,"
             "eq=contrast=1.06:brightness=0.01:saturation=1.02,colorbalance=rs=-0.03:bs=0.04:rm=-0.02:bm=0.03")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", cat + f";[v]{GRADE}[vg]",
                    "-map", "[vg]", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                    str(P / "edit/cut.mp4"), "-map", "[a]", "-ar", "48000", "-ac", "2", str(P / "edit/voice.wav")], check=True)
print("tăieturi:", [(round(a, 2), round(b, 2)) for a, b in gaps])
print("segmente:", m, KEEP); print("durata:", round(sum(b - a for a, b in KEEP), 2))
