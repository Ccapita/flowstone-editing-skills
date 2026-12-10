#!/usr/bin/env python3
"""Find the A/V offset between two recordings of the same take, and check for drift.

Typical input: a camera .MP4 with the good VIDEO and a screen-recording .mp4 whose mic
has the good AUDIO. Cross-correlating amplitude ENVELOPES (not raw samples) is immune to
the two mics' different tone, and needs no transcription at all.

    python align_dual_source.py CAM.MP4 MIC.mp4
    -> offset 2.238s  (correlation 0.85)  no drift

Then mux, video copied so rotation metadata survives:

    ffmpeg -i CAM.MP4 -ss <offset> -i MIC.mp4 -map 0:v -map 1:a \\
           -c:v copy -c:a aac -b:a 192k -shortest edit/master.mp4

A peak correlation above ~0.5 is decisive; below ~0.3, fall back to matching words
between two transcripts. ALWAYS run the drift check — two devices can run at slightly
different clock rates, and a drift of even 0.1s over a few minutes ruins lip sync.
"""
import argparse, io, subprocess, sys, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("cam", help="the file whose VIDEO you keep")
ap.add_argument("mic", help="the file whose AUDIO you keep")
ap.add_argument("--sr", type=int, default=8000)
a = ap.parse_args()


def mono(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1",
                        "-ar", str(a.sr), "-f", "wav", "pipe:1"], capture_output=True)
    w = wave.open(io.BytesIO(p.stdout))
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32)


def env(x, win=80):
    e = np.abs(x)
    e = np.convolve(e, np.ones(win) / win, "same")
    e -= e.mean()
    return e / (e.std() + 1e-9)


cam, mic = mono(a.cam), mono(a.mic)
A, B = env(cam), env(mic)
print(f"  {a.cam}: {len(cam)/a.sr:.2f}s     {a.mic}: {len(mic)/a.sr:.2f}s")

N = 1 << (int(np.ceil(np.log2(max(len(A), len(B)) + 1))) + 1)
c = np.fft.irfft(np.fft.rfft(A, N) * np.conj(np.fft.rfft(B, N)), N)
span = a.sr * 30
c = np.concatenate([c[-span:], c[:span]])
lags = np.arange(-span, span) / a.sr
i = int(np.argmax(c))
offset, corr = -lags[i], c[i] / len(A)
print(f"\n  OFFSET {offset:+.3f}s   (correlation {corr:.3f})")
print(f"  -> the mic file runs {offset:+.3f}s ahead of the camera; "
      f"trim it by that much when muxing")
if corr < 0.3:
    print("  !! weak peak - verify against transcripts before trusting this")

# drift: same correlation on short windows across the take
print("\n  drift check:")
dur = min(len(cam), len(mic)) / a.sr
vals = []
for frac in (0.05, 0.25, 0.5, 0.75, 0.92):
    t0 = dur * frac
    if t0 + 20 > dur:
        continue
    s = slice(int(t0 * a.sr), int((t0 + 20) * a.sr))
    lo = max(0, int((t0 - 5) * a.sr))
    aa, bb = A[s], B[lo:int((t0 + 25) * a.sr)]
    if len(aa) < a.sr or len(bb) < len(aa):
        continue
    n = 1 << (int(np.ceil(np.log2(len(bb)))) + 1)
    cc = np.fft.irfft(np.fft.rfft(bb, n) * np.conj(np.fft.rfft(aa, n)), n)
    j = int(np.argmax(cc[:10 * a.sr]))
    v = (lo + j) / a.sr - t0
    vals.append(v)
    print(f"    at {t0:7.1f}s   {v:+.4f}s")
if vals:
    spread = max(vals) - min(vals)
    print(f"  spread {spread*1000:.0f}ms -> "
          f"{'NO DRIFT, a single offset is safe' if spread < 0.05 else 'DRIFT: resample the mic file'}")
