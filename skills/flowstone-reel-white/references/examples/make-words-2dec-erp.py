"""Textul canonic (ce a spus Codrin) pe timpii puși de mână pe timeline-ul tăiat -> edit/words.json + edit/cut.json.
Surse: gropile de energie din edit/voice.wav (10 ms; închiderile de p/t/c/d și fricativele s/ș/f), bucățile scurte
(edit/tF/chunks.json) și ferestrele mici din edit/probe.py, acolo unde cele două treceri whisper difereau cu 0,2–0,6 s.
END = sfârșitul real al vorbirii la final de frază (altfel: începutul cuvântului următor).   Rulare: python3 edit/make_words.py"""
import json
from pathlib import Path
E = Path(__file__).resolve().parent
W = [("Cine", 0.04), ("nu", 0.33), ("mi-a", 0.56), ("plătit", 0.95), ("luna", 1.38), ("asta", 1.66), ("facturile?", 2.20),
     ("Asta", 2.78), ("îi", 3.03), ("scriu", 3.28), ("ERP-ului,", 3.58), ("ca", 4.36), ("unui", 4.62), ("om,", 5.00),
     ("și,", 5.40), ("sincer,", 5.82), ("chiar", 6.16), ("îmi", 6.38), ("răspunde.", 6.60),
     ("Dar", 7.14), ("stai", 7.34), ("puțin", 7.48), ("să-ți", 7.76), ("arăt", 7.98), ("mai", 8.15), ("exact", 8.30), ("ce", 8.63), ("face.", 8.82),
     ("Unu.", 9.30), ("Îți", 9.76), ("răspunde", 10.00), ("din", 10.84), ("datele", 11.02), ("pe", 11.60), ("care", 11.70), ("le", 11.86),
     ("ai,", 11.97), ("facturi", 12.12), ("din", 12.48), ("SmartBill,", 12.68), ("din", 13.28), ("e-mail", 13.44), ("și", 13.88),
     ("ce", 14.03), ("ai", 14.16), ("în", 14.30), ("SPV,", 14.43), ("fără", 14.80), ("să", 15.06), ("cauți", 15.17), ("tu", 15.44),
     ("prin", 15.55), ("tabele.", 15.72),
     ("Doi.", 16.27), ("Clientul", 16.70), ("care", 17.13), ("întârzie", 17.44), ("îi", 17.88), ("scrie", 17.98), ("un", 18.23),
     ("mesaj", 18.36), ("pe", 18.66), ("WhatsApp", 18.84), ("politicos.", 19.18),
     ("Tu", 20.02), ("doar", 20.11), ("apeși,", 20.30), ("trimite.", 20.88),
     ("Dar", 21.44), ("care", 21.58), ("este", 21.80), ("faza?", 22.22),
     ("Trei,", 22.75), ("cea", 23.08), ("mai", 23.26), ("importantă,", 23.40), ("în", 24.05), ("fiecare", 24.18), ("dimineață", 24.61),
     ("îți", 25.16), ("trimite", 25.41), ("pe", 25.82), ("scurt", 25.93), ("ziua", 26.33), ("de", 26.60), ("ieri.", 26.75),
     ("Ce", 27.33), ("a", 27.50), ("intrat,", 27.58), ("ce", 28.10), ("a", 28.22), ("ieșit", 28.28), ("și", 28.75), ("cu", 29.00),
     ("ce", 29.18), ("stoc", 29.36), ("se", 29.62), ("termină", 29.86), ("ziua.", 30.45),
     ("Cât", 30.89), ("timp", 31.16), ("pierzi", 31.36), ("pe", 31.76), ("săptămână", 31.90), ("căutând", 32.62), ("o", 33.08),
     ("simplă", 33.22), ("factură?", 33.68),
     ("Scrie", 34.30), ("ERP", 34.63), ("și-ți", 35.14), ("trimit", 35.40), ("gratis", 35.73), ("cu", 36.06), ("lista", 36.14),
     ("cu", 36.44), ("ce", 36.56), ("putem", 36.74), ("lega", 37.15), ("la", 37.72), ("firma", 38.00), ("ta.", 38.50)]
END = {6: 2.66, 10: 4.30, 13: 5.30, 14: 5.72, 18: 7.02, 27: 9.22, 28: 9.70, 30: 10.74, 36: 12.08, 39: 13.24, 46: 14.78,
       52: 16.15, 63: 19.88, 66: 20.78, 67: 21.33, 71: 22.62, 75: 23.94, 85: 27.20, 88: 28.05, 91: 28.72, 98: 30.80, 107: 34.25, 121: 38.88}
DUR = 38.93
words = []
for i, (w, s) in enumerate(W):
    e = END.get(i, W[i + 1][1] - 0.01 if i + 1 < len(W) else DUR)
    words.append({"word": w, "start": s, "end": round(e, 3)})
for a, b in zip(words, words[1:]):
    assert a["start"] < b["start"] and a["end"] <= b["start"] + 1e-6, (a, b)
EDL = json.loads((E / "edl.json").read_text())
segs = [[r["cut_start"], round(r["cut_start"] + r["end"] - r["start"], 3)] for r in EDL["ranges"]]
(E / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
(E / "cut.json").write_text(json.dumps({"segments": segs, "duration": DUR, "words": words}, ensure_ascii=False, indent=1))
print("cuvinte", len(words), "durata", DUR)
