#!/usr/bin/env python3
"""Find a track's DROP and work out the music start offset that lands it on a beat.

The drop is where the 808 / kick enters, which is a low-band transient — NOT the loudest
point, and NOT where overall energy first rises (that's usually the intro synth). So this
looks only at 30-130Hz flux.

    python music_drop.py audio/track.mp3                 # where is the drop?
    python music_drop.py audio/track.mp3 --land 4.50     # ... and the offset to land it

Feed the printed offset to project.json as music.start. Re-run --land whenever you trim
anything BEFORE the drop: every earlier cut moves the drop late by the same amount, so
the offset must move with it or the drop drifts off your hook.
"""
import argparse, io, subprocess, sys, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("track")
ap.add_argument("--land", type=float, help="reel time the drop should land on")
ap.add_argument("--scan", type=float, default=25.0, help="seconds of the track to search")
a = ap.parse_args()

p = subprocess.run(["ffmpeg", "-v", "error", "-t", str(a.scan), "-i", a.track,
                    "-vn", "-ac", "1", "-ar", "22050", "-f", "wav", "pipe:1"],
                   capture_output=True)
if not p.stdout:
    sys.exit("no audio decoded")
w = wave.open(io.BytesIO(p.stdout))
sig = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)

SR, N, H = 22050, 1024, 64
win = np.hanning(N)
fr = np.fft.rfftfreq(N, 1 / SR)
lo = (fr >= 30) & (fr <= 130)
S = np.array([np.abs(np.fft.rfft(sig[i:i + N] * win))[lo].sum()
              for i in range(0, len(sig) - N, H)])
t = np.arange(len(S)) * H / SR
flux = np.maximum(0, np.diff(S))
tt = t[1:]

thr = flux.max() * 0.45
peaks = [tt[j] for j in range(2, len(flux) - 2)
         if flux[j] > thr and flux[j] == max(flux[j - 2:j + 3])]
hits = [peaks[0]] if peaks else []
for x in peaks[1:]:
    if x - hits[-1] > 0.12:
        hits.append(x)
if not hits:
    sys.exit("no bass transient found - is this an a-cappella or a very soft intro?")

drop = hits[0]
print(f"  first bass hit (THE DROP): {drop:.3f}s")
print(f"  following hits           : {', '.join(f'{x:.3f}' for x in hits[1:6])}")
if len(hits) > 2:
    gaps = [hits[i + 1] - hits[i] for i in range(min(4, len(hits) - 1))]
    print(f"  hit spacing              : {', '.join(f'{g:.3f}' for g in gaps)}s")

if a.land is not None:
    off = drop - a.land
    print(f"\n  to land the drop at {a.land:.2f}s on the reel:")
    if off < 0:
        print(f"    the drop is EARLIER than {a.land:.2f}s - the track needs "
              f"{-off:.3f}s of lead-in silence, or pick a later hit")
    else:
        print(f"    music.start = {off:.3f}")
    print(f"\n  verify on the render:  python music_drop.py {a.track} "
          f"--scan 12   # after -ss {max(0, off):.3f}")
