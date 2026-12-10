"""edit/words.json = corrected text (kit transcript of the same take, 5 nov) + full-pass times on cutF, with sentence
onsets moved onto the real energy dips (the full pass starts words up to 0.25 s early after a pause)."""
import json, difflib, unicodedata
import numpy as np
def fold(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn").strip(".,!?:")
full = json.load(open("edit/tF/transcripts/cutF.json"))["words"]
kit = json.load(open("/Users/Codrin/editare-video-ai/proiecte/reel-5-nov/transcript.json"))
kit = kit["words"] if isinstance(kit, dict) else kit
TXT = [x["text"] for x in kit]
sm = difflib.SequenceMatcher(None, [fold(t) for t in TXT], [fold(x["text"]) for x in full], autojunk=False)
st = [None] * len(TXT)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (i2 - i1) == (j2 - j1):
        for k in range(i2 - i1): st[i1 + k] = full[j1 + k]["start"]
    else:
        print("map", tag, TXT[i1:i2], [x["text"] for x in full[j1:j2]])
        if j2 > j1: st[i1] = full[j1]["start"]       # first word keeps the onset, the rest is interpolated
fr = np.load("edit/cut_db.npy"); q = fr < 8; dips = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= 7: dips.append((i / 100, j / 100))
        i = j
    else: i += 1
moved = []
for a, b in dips:
    for k in range(1, len(TXT)):
        if st[k] is None: continue
        if a <= st[k] < b or (a - 0.12 <= st[k] < a and TXT[k - 1][-1] in ".,?!"):
            moved.append((TXT[k], st[k], b)); st[k] = b
print("moved", moved)
FIX = {17: 5.33, 18: 5.56, 19: 5.68, 44: 12.94, 45: 13.22, 57: 16.70}
for k, v in FIX.items(): st[k] = v
# interpolate gaps (None) between known onsets
k = 0
while k < len(st):
    if st[k] is None:
        j = k
        while st[j] is None: j += 1
        a, b = st[k - 1], st[j]
        for m in range(k, j): st[m] = a + (b - a) * (m - k + 1) / (j - k + 1)
        k = j
    k += 1
for k in range(1, len(st)):
    if st[k] < st[k - 1] + 0.05: st[k] = st[k - 1] + 0.05
END = 51.10
words = [{"text": TXT[k], "start": round(st[k], 2), "end": round(min(st[k + 1] - 0.02 if k + 1 < len(st) else END, st[k] + 0.9), 2), "type": "word"}
         for k in range(len(TXT))]
json.dump({"words": words}, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
print(len(words)); print(" ".join(f"{i}:{x['text']}[{x['start']:.2f}]" for i, x in enumerate(words)))
