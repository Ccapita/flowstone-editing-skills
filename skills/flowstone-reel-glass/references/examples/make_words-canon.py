#!/usr/bin/env python3
"""Per-segment whisper transcripts of the cut (edit/tF/sNN) -> edit/words.json on the cut timeline.
The spoken text is fixed below (CANON, checked by ear-proxy: slices + RMS); whisper only gives the times. Each canonical word
takes the times of its characters through a char-level alignment with the whisper words (robust to "chat GPT", "filmata",
"e-cogito"…). Words that start inside a silent run move to the real speech onset (10 ms RMS of the cut)."""
import json, subprocess, unicodedata, re, difflib
import numpy as np
CANON = ("Am întrebat ChatGPT ce agenție web recomandă în Piatra Neamț, iar prima de pe listă este agenția mea. "
         "Clienții nu te mai caută doar pe Google, unii îl întreabă direct pe ChatGPT. Vrei să-ți crești șansele să apari și tu? "
         "Uite trei lucruri pe care ți le recomand să le faci. Primul, scrie clar pe site ce servicii oferi și în ce oraș lucrezi. "
         "Al doilea, publică proiecte reale și recenzii de la clienți. Arăți concret ce ai făcut până acum. "
         "Iar al treilea, verifici partea tehnică: sitemap actualizat, pagini care pot fi indexate și acces permis pentru robotul "
         "de căutare de la ChatGPT sau alte AI. Asta nu-ți garantează primul loc, dar ajută ca informațiile tale despre firma ta "
         "să poată să fie găsite. Acum verifică și tu: deschizi o conversație nouă în incognito, activezi căutarea web și întrebi "
         "ca un simplu client: Ce firmă de curățenie îmi recomanzi în Iași, de exemplu? Apare firma ta acolo și ce spune despre ea? "
         "Scrie ChatGPT în comentarii și te putem ajuta să ajungi și tu primul în lista de căutare.").split()
edl = json.load(open("edit/edl.json"))
def vdur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                                          "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
acc = 0.0
for i, r in enumerate(edl["ranges"]):
    r["cut_start"] = round(acc, 4); acc += vdur(f"edit/_segs/s{i:02d}.mov")
edl["total"] = round(acc, 4); json.dump(edl, open("edit/edl.json", "w"), indent=1)
def key(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)
wch, wt = [], []                                   # whisper chars + their times (linear inside each word)
for i, r in enumerate(edl["ranges"]):
    w = json.load(open(f"edit/tF/s{i:02d}/transcript.json")); w = w["words"] if isinstance(w, dict) else w
    for x in w:
        k = key(x["text"]).replace("3", "trei")
        s, e = x["start"] + r["cut_start"], x["end"] + r["cut_start"]
        for j, c in enumerate(k):
            wch.append(c); wt.append(s + (e - s) * j / max(1, len(k)))
        if k: wt[-1] = (wt[-1], e)                  # last char carries the word end too
cch, cw = [], []
for n, t in enumerate(CANON):
    for c in key(t): cch.append(c); cw.append(n)
ct = [None] * len(cch)
for a, b, size in difflib.SequenceMatcher(None, cch, wch, autojunk=False).get_matching_blocks():
    for k in range(size): ct[a + k] = wt[b + k]
def tstart(v): return v[0] if isinstance(v, tuple) else v
def tend(v): return v[1] if isinstance(v, tuple) else v
words = []
for n, t in enumerate(CANON):
    idx = [k for k, w in enumerate(cw) if w == n]
    got = [ct[k] for k in idx if ct[k] is not None]
    words.append({"text": t, "start": tstart(got[0]) if got else None, "end": tend(got[-1]) if got else None})
for n, w in enumerate(words):                      # fill unmatched words between neighbours
    if w["start"] is None:
        p = next(x["end"] for x in reversed(words[:n]) if x["end"] is not None)
        q = next(x["start"] for x in words[n + 1:] if x["start"] is not None)
        w["start"], w["end"] = p, q
for n, w in enumerate(words):
    if n + 1 < len(words) and words[n + 1]["start"] is not None and w["end"] > words[n + 1]["start"]: w["end"] = words[n + 1]["start"]
    if w["end"] - w["start"] < 0.06: w["end"] = w["start"] + 0.06
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "edit/cutF.mp4", "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
nn = len(a) // 160; db = 20 * np.log10(np.sqrt((a[:nn * 160].reshape(nn, 160) ** 2).mean(1)) + 1e-9)
def onset(s, e):
    i0 = int(s * 100)
    if i0 >= len(db) or db[i0] >= -40: return s
    for k in range(i0, int((e - 0.05) * 100)):
        if db[k] >= -38: return round(k / 100, 3)
    return s
for w in words:
    w["start"] = round(onset(w["start"], w["end"]), 3); w["end"] = round(w["end"], 3)
for w in words:
    if w["text"] in ("agenția", "mea.") and w["start"] < 7: w["color"] = "grad"
    if w["text"] == "ChatGPT" and w["start"] > 48: w["color"] = "grad"
json.dump({"words": words}, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
for i, w in enumerate(words): print(i, f'{w["start"]:.2f}', w["text"], w.get("color", ""), end=" | ")
print("\ntotal", edl["total"], "words", len(words))
