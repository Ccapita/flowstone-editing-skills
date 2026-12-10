"""Tăietura ERP 2 dec: toate pauzele ≥ 0,25 s strânse (0,06–0,08 s aer după cuvânt, 0,05–0,07 s înainte), coada după „firma ta” scoasă.
Scrie edit/cut.mp4 (1080x1920, 30 fps, zoom 1,3× lipit jos, ca la SEO 25 nov, fără audio), edit/voice.wav, edit/edl.json
și edit/cut_preview.mp4 (540x960 cu sunet, pentru ascultat).   Rulare: python3 edit/cut.py"""
import json, subprocess
from pathlib import Path

P = Path(__file__).resolve().parent.parent
SRC = P / "src/v.MP4"
# capetele vorbirii măsurate pe energie (10 ms, -36 dB) și pe >3,5 kHz (C/T/S încep înainte de RMS)
# 9,53 / 17,10 / 21,00 / 29,05: pocnete și respirații în pauze, rămân afară (din 21,10 și 29,30 whisper aude întreg „Tu doar” / „Ce a intrat”)
KEEP = [(0.00, 2.70), (2.87, 9.41), (9.74, 11.28), (11.60, 17.03), (17.20, 20.91), (21.08, 22.52),
        (22.79, 24.09), (24.33, 25.62), (25.74, 28.98), (29.33, 32.90), (33.20, 41.30)]
out, c = [], 0.0
for a, b in KEEP:
    out.append({"start": a, "end": b, "cut_start": round(c, 3)}); c += b - a
(P / "edit/edl.json").write_text(json.dumps({"sources": {"src": str(SRC)}, "ranges": out}, indent=1))

CW, CH = 1662, 2954                      # zoom 1,3×, lipit jos, fața (~0,53 din lățime) ajunge la mijloc
CX, CY = 290, 3840 - CH
GRADE = (f"crop={CW}:{CH}:{CX}:{CY},scale=1080:1920:flags=lanczos,fps=30,"
         "eq=contrast=1.06:brightness=0.01:saturation=1.02,"
         "colorbalance=rs=-0.03:bs=0.04:rm=-0.02:bm=0.03")
parts = []
for i, (a, b) in enumerate(KEEP):
    parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:d=0.01,afade=t=out:st={b - a - 0.012:.3f}:d=0.012[a{i}]")
n = len(KEEP)
fc = ";".join(parts) + ";" + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a];[v]{GRADE}[vg]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", fc, "-map", "[vg]", "-an",
                "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", str(P / "edit/cut.mp4"),
                "-map", "[a]", "-ar", "48000", "-ac", "2", str(P / "edit/voice.wav")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / "edit/cut.mp4"), "-i", str(P / "edit/voice.wav"),
                "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "26", "-c:a", "aac", "-b:a", "128k", "-shortest",
                "-movflags", "+faststart", str(P / "edit/cut_preview.mp4")], check=True)
print("segmente:", n, "durata:", round(sum(b - a for a, b in KEEP), 2))
for r in out: print(r)
