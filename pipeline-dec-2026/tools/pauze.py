"""Pauzele dintr-o filmare: nivel RMS pe 20 ms, prag dB; tipărește pauzele >= MIN s cu cuvintele din jur.
Rulare: python3 pauze.py <proiect> [prag_dB=-34] [min=0.3]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
P = Path(sys.argv[1]); TH = float(sys.argv[2]) if len(sys.argv) > 2 else -34; MIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "edit/audio.wav"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); F = 320
n = len(x) // F; db = 20 * np.log10(np.sqrt((x[:n * F].reshape(n, F) ** 2).mean(1)) + 1e-9)
np.save(P / "edit/db20.npy", db)
w = json.loads((P / "edit/transcript.json").read_text()); w = w if isinstance(w, list) else w["words"]
sp = db > TH
print("podea (p10):", round(float(np.percentile(db, 10)), 1), "dB · vârf (p95):", round(float(np.percentile(db, 95)), 1))
k = 0; out = []
while k < n:
    if not sp[k]:
        j = k
        while j < n and not sp[j]: j += 1
        a, b = k * 0.02, j * 0.02
        if b - a >= MIN:
            pre = [q["text"] for q in w if q["end"] <= a + 0.15][-2:]
            nxt = [q["text"] for q in w if q["start"] >= b - 0.25][:2]
            out.append((a, b)); print(f"{a:6.2f} → {b:6.2f}  ({b - a:.2f})  „{' '.join(pre)}” → „{' '.join(nxt)}”")
        k = j
    else: k += 1
print("durata:", round(n * 0.02, 2))
