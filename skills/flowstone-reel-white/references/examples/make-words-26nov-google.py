"""edit/tF/chunks.json -> edit/words.json + edit/cut.json: textul corect (ce a spus Codrin) pe timpii bucăților,
plus reparațiile de mână pe energie (10 ms) unde whisper a lipit sau a mutat cuvinte.   Rulare: .venv/bin/python edit/make_words.py"""
import json
from pathlib import Path

E = Path(__file__).resolve().parent
CH = json.loads((E / "tF/chunks.json").read_text())
EDL = json.loads((E / "edl.json").read_text())
DUR = round(sum(r["end"] - r["start"] for r in EDL["ranges"]), 3)

# textul canonic, în ordine; None = se ia din bucăți
TEXT = ("Concurența îți ia clienții de pe Google, iar chiar acum cineva caută pe Google exact ceea ce vinzi tu și dă click "
        "pe reclama concurenței. Dar stai puțin să-ți arăt cum îl aduci la tine. Întâi site-ul trebuie făcut astfel încât "
        "să transforme pe cel care intră în client. Apoi avem Google Ads, care duce omul direct pe pagina cu ce-a căutat. "
        "Dar care este faza? Noi numărăm fiecare cerere, deci vezi ce îți aduce fiecare leu. Un client de-al nostru a scos "
        "de 10 ori cât a investit într-o lună. Câți clienți ți-a luat concurența doar luna aceasta? Scrie GOOGLE și promit "
        "că mă uit gratis peste ce ai acum și cu ce putem veni mai bun.").split()

# bucățile, cu lipiturile desfăcute: „zici”+„ce” = „10”, „cliențiți-a” = „clienți” + „ți-a”
src = []
for w in CH:
    t = w["text"]
    if t == "cliențiți-a":
        src += [dict(w, text="clienți"), dict(w, text="ți-a")]
    elif t == "ce" and src and src[-1]["text"] == "zici":
        continue
    else:
        src.append(w)
assert len(src) == len(TEXT), (len(src), len(TEXT))
words = [{"word": t, "start": s["start"], "end": s["end"]} for t, s in zip(TEXT, src)]

# reparații pe energie (voice.wav, 10 ms): (start, end)
FIX = {
    0: (0.04, 0.60), 35: (10.98, 11.17),               # „Întâi”: Î moale, energia urcă la 11,0
    19: (5.40, 5.59), 20: (5.60, 5.74),           # „tu” 5,21–5,35, apoi „și” (ș slab), „dă” la 5,60
    29: (8.93, 9.33),                              # „arăt” după tăietura de la 8,89
    66: (21.04, 21.20),                            # „Noi” pornește chiar pe tăietură (n la 23,37 în filmare)
    77: (25.41, 25.46), 78: (25.46, 25.80),        # „Un” are onset la 25,41
    83: (26.63, 26.72), 84: (26.78, 27.04), 85: (27.17, 27.48),   # „de 10 ori”: ze-ce 26,78–27,02, „ori” 27,17
    86: (27.62, 27.77), 87: (27.78, 27.86), 88: (27.86, 28.47),   # „cât a investit”
    91: (29.37, 29.56), 92: (29.60, 29.96), 93: (29.97, 30.12), 94: (30.12, 30.30),
    104: (34.15, 34.22), 105: (34.22, 34.32), 106: (34.33, 34.76),
    117: (36.87, 37.10),
}
for i, (s, e) in FIX.items():
    words[i]["start"], words[i]["end"] = s, e
for a, b in zip(words, words[1:]):
    assert a["start"] < b["start"], (a, b)
    if a["end"] > b["start"]: a["end"] = b["start"]
    assert b["end"] - b["start"] >= 0.04, b
(E / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
segs = [[r["cut_start"], round(r["cut_start"] + r["end"] - r["start"], 3)] for r in EDL["ranges"]]
(E / "cut.json").write_text(json.dumps({"segments": segs, "duration": DUR, "words": words}, ensure_ascii=False, indent=1))
print("cuvinte", len(words), "durata", DUR)
for i, w in enumerate(words): print(i, w["word"], w["start"], w["end"], end=" | ")
