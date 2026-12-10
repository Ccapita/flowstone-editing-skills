#!/usr/bin/env python3
"""Final-cut transcript (Fish) -> two files:
  cutF_fix.json  same words/text, zero-width and drifted times repaired on the cut's 10 ms RMS map (card anchors)
  cutF_cap.json  caption words: spelling fixed, merged/split tokens, gradient payoffs (captions.py)
Text decided from 3 Fish passes (full raw, raw slices, slowed slices) + the teleprompter script."""
import json, copy
T = "edit/tF/transcripts/cutF.json"
d = json.load(open(T))
W = [w for w in d["words"] if w.get("type") == "word"]
assert len(W) == 115, len(W)

# --- time repairs (index: (start, end)), read off edit/cutrms.npy -----------------------------
TIMES = {
    0: (0.06, 0.32), 5: (1.68, 1.80), 6: (1.80, 1.86),
    14: (3.84, 4.16), 15: (4.16, 4.36), 16: (4.36, 4.72), 17: (4.72, 4.86),
    18: (4.88, 5.48), 19: (5.48, 5.72), 20: (5.86, 6.14),
    37: (12.32, 12.42), 38: (12.42, 12.96),
    72: (22.88, 23.36), 73: (23.36, 23.52), 74: (23.52, 24.00),
    79: (26.04, 26.18), 80: (26.18, 26.66),
    91: (30.35, 30.86),
    98: (32.88, 33.16), 99: (33.16, 33.34),
    111: (37.14, 37.50), 112: (37.50, 37.78), 113: (37.78, 37.86), 114: (37.86, 38.20),
}
fx = copy.deepcopy(d)
FW = [w for w in fx["words"] if w.get("type") == "word"]
for i, (a, b) in TIMES.items():
    FW[i]["start"], FW[i]["end"] = a, b
for i, w in enumerate(FW):
    assert w["end"] > w["start"], (i, w)
    if i: assert w["start"] >= FW[i - 1]["start"], (i, w)
json.dump(fx, open("edit/tF/transcripts/cutF_fix.json", "w"), ensure_ascii=False, indent=1)

# --- caption text: index -> replacement. str = rename; list = split the word's span; None = drop ---
GRAD = {26, 87}                      # asistentul, dormi
TXT = {
    5: "să-i", 6: None, 7: "pui",
    28: "tale", 30: "conectează-i", 31: "mailul",
    35: "îl", 36: "întrebi", 38: ["întâlniri", "ai"], 39: "mâine", 43: "clienți",
    44: "n-ai", 45: None, 47: "răspuns",
    49: "fă-i", 54: "tale",
    60: ["Îi", "ceri"], 61: ["o", "ofertă"], 62: ["și-o", "scrie"], 65: "tale", 69: "tău",
    72: "programează-i", 74: "sarcină",
    79: "îți", 80: "pregătește", 87: "dormi", 89: "bei",
    92: "CLAUDE", 93: "și-ți", 94: "trimit", 95: "ghidul", 97: "prompturile", 98: "gata",
    105: "legat", 107: "CRM-ul",
}
MERGE_END = {44: 45, 5: 6}           # merged word keeps the dropped neighbour's end
cap = []
for i, w in enumerate(FW):
    r = TXT.get(i, w["text"])
    if r is None:
        continue
    a, b = w["start"], FW[MERGE_END[i]]["end"] if i in MERGE_END else w["end"]
    parts = r if isinstance(r, list) else [r]
    n = sum(max(2, len(p)) for p in parts); t = a
    for p in parts:
        e = t + (b - a) * max(2, len(p)) / n
        ent = {"text": p, "start": round(t, 3), "end": round(e, 3), "type": "word"}
        if i in GRAD: ent["color"] = "grad"
        cap.append(ent); t = e
json.dump({"words": cap}, open("edit/tF/transcripts/cutF_cap.json", "w"), ensure_ascii=False, indent=1)
print(" ".join(c["text"] for c in cap))
print(len(cap), "caption words")
