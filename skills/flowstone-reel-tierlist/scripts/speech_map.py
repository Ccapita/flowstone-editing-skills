#!/usr/bin/env python3
"""Print an RMS envelope strip for a window of audio. THE most-used tool in this skill.

Whisper's word boundaries are loose by up to ~0.5s and it invents words across splices,
so never choose a cut point from the transcript alone — look at the actual energy.

    #  loud (vowel / stressed syllable)
    +  mid
    -  low  (fricative tails, the "-st" of "first", breaths)
    .  silence

Four levels matter: a plosive/fricative ending has a SILENT stop-gap mid-word followed
by a quiet release, and a 3-level map reads that gap as "word finished". Cutting there
beheads the word (see ERRORS: "first" -> "fir-").

usage:
    python speech_map.py <file> <start> <dur> [--hop 0.0125]

Read the output as: each character is `hop` seconds; the row label is the time of the
first character in that row.
"""
import argparse, io, subprocess, sys, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("start", type=float)
ap.add_argument("dur", type=float)
ap.add_argument("--hop", type=float, default=0.0125, help="seconds per character")
ap.add_argument("--sr", type=int, default=8000)
a = ap.parse_args()

p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.start), "-t", str(a.dur),
                    "-i", a.file, "-vn", "-ac", "1", "-ar", str(a.sr), "-f", "wav", "pipe:1"],
                   capture_output=True)
if not p.stdout:
    sys.exit("no audio decoded")
w = wave.open(io.BytesIO(p.stdout))
sig = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)

hop = int(a.sr * a.hop)
rms = np.array([20 * np.log10(np.sqrt((sig[i:i + hop] ** 2).mean()) + 1e-6)
                for i in range(0, len(sig) - hop, hop)])
ref = rms.max()
line = "".join("#" if r > ref - 13 else "+" if r > ref - 22 else "-" if r > ref - 32 else "."
               for r in rms)

print(f"{a.file}  {a.start}s +{a.dur}s   ({a.hop}s per char, peak {ref:.1f}dB)")
print("  # loud   + mid   - low/fricative   . silence")
for k in range(0, len(line), 40):
    print(f"  t={a.start + k * a.hop:8.3f} |{line[k:k + 40]}|")

# speech spans, for picking cut points
spans, on = [], None
for i, r in enumerate(rms):
    loud = r > ref - 32
    if loud and on is None:
        on = i
    elif not loud and on is not None:
        if (i - on) * a.hop > 0.03:
            spans.append((on * a.hop + a.start, i * a.hop + a.start))
        on = None
if on is not None:
    spans.append((on * a.hop + a.start, len(rms) * a.hop + a.start))
print("  speech spans:", ", ".join(f"{s:.3f}-{e:.3f}" for s, e in spans))
print("  gaps        :", ", ".join(f"{spans[i][1]:.3f}-{spans[i+1][0]:.3f} "
                                   f"({spans[i+1][0]-spans[i][1]:.2f}s)"
                                   for i in range(len(spans) - 1)) or "none")
