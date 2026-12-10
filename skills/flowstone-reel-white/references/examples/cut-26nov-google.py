"""Tăietura aprobată (25 nov): toate pauzele ≥ 0,18 s strânse (0,08 s aer după cuvânt, 0,06 s înainte), fără „Faptul că”.
Scrie edit/cut.mp4 (1080x1920, 30 fps, zoom 1,3× lipit jos, fața centrată, gradare naturală ca la SEO, fără audio),
edit/voice.wav și edit/edl.json (bucățile păstrate, cu începutul lor pe tăietură).   Rulare: .venv/bin/python edit/cut.py"""
import json, subprocess
from pathlib import Path

P = Path(__file__).resolve().parent.parent
SRC = P / "src/v.MP4"
# pauzele măsurate pe energie (-36 dB, ferestre de 10 ms); al doilea capăt = începutul vorbirii (verificat și pe >3,5 kHz)
GAPS = [(4.68, 4.88), (9.19, 9.63), (9.94, 10.14), (11.47, 11.84), (12.62, 12.88), (15.04, 15.33),
        (16.80, 17.23), (21.31, 21.68), (22.72, 23.43), (25.61, 26.08), (27.86, 28.13), (31.91, 32.16)]
# (22,72; 23,43) scoate și „Faptul că”: „faza?” se termină la 22,72, „noi” începe la 23,37 (de la 23,36 se aude doar „noi numărăm”)
# „tu și” (5,8), „luat concurența” (33,2), „Scrie” (35,2) și „fiecare” (24,0): sub 0,1 s de câștigat sau fricative la început, rămân
KEEP, s = [], 0.32
for a, b in GAPS:
    KEEP.append((s, round(a + 0.08, 2)))
    s = round(b - 0.06, 2)
KEEP.append((s, 40.08))
out, c = [], 0.0
for a, b in KEEP:
    out.append({"start": a, "end": b, "cut_start": round(c, 3)}); c += b - a
(P / "edit/edl.json").write_text(json.dumps({"sources": {"src": str(SRC)}, "ranges": out}, indent=1))

# zoom 1,3×: fereastră 1662×2954 din 2160×3840, lipită jos și în stânga (fața e la ~0,38 din lățime -> ajunge la mijloc)
CW, CH = 1662, 2954
CX, CY = 0, 3840 - CH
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
print("segmente:", n, "durata:", round(sum(b - a for a, b in KEEP), 2))
for r in out: print(r)
