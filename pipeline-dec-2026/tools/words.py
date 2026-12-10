"""edit/cut.json din edit/tp/transcript.json (transcrierea tăieturii): corecturi, despărțiri și începuturi mutate pe vocea reală
(după o tăcere de >= 60 ms sub prag, începutul cuvântului = primul cadru de 10 ms peste prag). Corecturile stau în edit/fix.json:
{"fix": {"clod": "Claude"}, "split": {"Eun": ["E", "un"]}, "dur": 38.8}.   Rulare: python3 words.py <proiect>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
P = Path(sys.argv[1]).resolve(); E = P / "edit"; TH = -34
cfg = json.loads((E / "fix.json").read_text())
raw = json.loads((E / "tp/transcript.json").read_text()); raw = raw if isinstance(raw, list) else raw["words"]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(E / "voice.wav"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True).stdout, np.float32)
F = 160; n = len(x) // F
db = 20 * np.log10(np.sqrt((x[:n * F].reshape(n, F) ** 2).mean(1)) + 1e-9); sp = db > TH
DUR = round(n * 0.01, 2)
out = []
IF = cfg.get("ifix", {})
for n_, w in enumerate(raw):
    t, a, b = IF.get(str(n_), w["text"]), round(w["start"], 2), round(w["end"], 2)
    if t == "": continue
    if t in cfg.get("split", {}):
        parts = cfg["split"][t]; L = sum(len(p) for p in parts); c = a
        for p in parts:
            d = round((b - a) * len(p) / L, 2); out.append({"word": p, "start": c, "end": round(c + d, 2)}); c = round(c + d, 2)
    else:
        t = cfg.get("fix", {}).get(t, t)
        if t: out.append({"word": t, "start": a, "end": b})
for t, a, b in cfg.get("insert", []):
    out.append({"word": t, "start": a, "end": b})
out.sort(key=lambda w: w["start"])
moved = []
for i, w in enumerate(out):
    lo = int(max((out[i - 1]["start"] + 0.05) if i else 0, w["start"] - 0.3) * 100); hi = int(min(w["start"] + 0.25, DUR) * 100)
    seg = sp[lo:hi]
    if len(seg) == 0: continue
    k = len(seg) - 1
    # ultima tăcere de >= 6 cadre înainte de hi → începutul e primul cadru de voce după ea
    run, best = 0, None
    for j in range(len(seg)):
        if not seg[j]: run += 1
        else:
            if run >= 6: best = j
            run = 0
    if best is not None:
        ns = round((lo + best) / 100, 2)
        if abs(ns - w["start"]) > 0.03: moved.append((w["word"], w["start"], ns)); w["start"] = ns
for a, b in zip(out, out[1:]):
    if b["start"] <= a["start"]: b["start"] = round(a["start"] + 0.05, 2)
    a["end"] = round(min(max(a["end"], a["start"] + 0.06), b["start"]), 2)
out[-1]["end"] = min(max(out[-1]["end"], out[-1]["start"] + 0.06), DUR)
(E / "cut.json").write_text(json.dumps({"duration": DUR, "words": out}, ensure_ascii=False, indent=0))
print("durata", DUR, "cuvinte", len(out)); print("mutate:", moved)
print(" ".join(f'{i}:{w["word"]}@{w["start"]}' for i, w in enumerate(out)))
