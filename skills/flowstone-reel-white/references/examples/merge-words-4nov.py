"""Final word list for cutF: corrected text (Romanian, brand names) + chunk-pass onsets (pause-anchored), hand-mapped."""
import json, re
C = {int(m.group(1)): float(m.group(3)) for m in re.finditer(r"(\d+):(\S+?)\[([\d.]+)\]", open("edit/chunks.txt").read())}
# text as spoken (fixed: „a implementat AI”, „tot tu”, „uz”, „facturi”, „scrie AI”), chunk index for its onset (None = interpolate)
T = [("Toată",0),("lumea",1),("zice",2),("că",3),("a",4),("implementat",5),("AI",None),("în",None),("firmă.",None),("Fals.",7),
("Stai",8),("puțin",9),("totuși",10),("să-ți",11),("explic.",12),("Un",13),("ChatGPT",14),("deschis",16),("în",17),("browser",18),
("nu",19),("este",20),("o",21),("implementare",22),("AI.",23),("Tu",24),("îl",25),("întrebi,",26),("dar",27),("tot",28),("tu",29),
("faci",30),("munca.",31),("Și",32),("pe",33),("un",34),("cont",35),("obișnuit,",36),("datele",37),("firmei",38),("tale",39),("pot",40),
("ajunge",41),("la",42),("antrenarea",43),("lui.",44),("O",45),("implementare",46),("AI",47),("în",48),("firmă",49),("poate",50),
("însemna",51),("mai",52),("multe",53),("lucruri.",54),("O",55),("platformă",56),("a",57),("ta",58),("pentru",59),("uz",60),("intern,",61),
("unde",62),("vezi",63),("absolut",64),("tot.",65),("Clienți,",66),("comenzi,",67),("oferte,",68),("follow-up-uri,",69),("e-mailuri,",70),
("ba",71),("chiar",72),("și",73),("facturi.",74),("Și",78),("un",79),("asistent",80),("care",81),("știe",82),("tot",83),("despre",84),
("firma",85),("ta.",86),("De",87),("exemplu,",88),("îl",89),("întreb",90),("câte",91),("oferte",92),("am",93),("trimis",94),("astăzi",95),
("și",96),("îți",98),("va",99),("răspunde.",100),("Automatizări",101),("făcute",102),("pe",103),("munca",104),("ta",105),("repetitivă,",106),
("nu",107),("pe",108),("un",109),("șablon",110),("oarecare.",111),("Un",112),("agent",113),("care",114),("răspunde",115),("clienților",116),
("și",117),("pregătește",118),("ofertele",119),("absolut",120),("singur.",121),("O",122),("asemenea",123),("platformă",124),("o",125),
("au",126),("foarte",127),("puțini.",128),("Deci",129),("nu",130),("ești",131),("chiar",132),("în",133),("urmă.",134),("Dacă",135),("vrei",136),
("și",137),("tu",138),("astfel",139),("de",140),("implementare",141),("pentru",142),("firma",143),("ta,",144),("scrie",145),("AI",146),
("în",147),("comentarii",148),("sau",149),("dă-mi",150),("un",151),("mesaj",152),("în",153),("privat.",154)]
FIX = {6: 1.84, 7: 2.02, 8: 2.24, 9: 2.80, 68: 21.84, 76: 25.42}   # energy dips on cutF16 (hand-checked)
st = []
for k, (w, ci) in enumerate(T):
    st.append(FIX.get(k, C[ci] if ci is not None else None))
words = []
for k, (w, _) in enumerate(T):
    s = st[k]
    e = (st[k + 1] - 0.02) if k + 1 < len(T) else 49.80
    words.append({"text": w, "start": round(s, 2), "end": round(max(e, s + 0.06), 2), "type": "word"})
json.dump({"words": words}, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
print(len(words), "words"); print(" ".join(f"{i}:{x['text']}[{x['start']:.2f}]" for i, x in enumerate(words)))

# --- second pass: pick, per word, the onset (full pass vs chunk pass) that sits closer to a real energy onset ---
import difflib, unicodedata, wave
import numpy as np
def fold(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn").strip(".,!?:")
full = json.load(open("edit/tF/transcripts/cutF.json"))["words"]
sm = difflib.SequenceMatcher(None, [fold(w) for w, _ in T], [fold(x["text"]) for x in full], autojunk=False)
fmap = {}
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (i2 - i1) == (j2 - j1):
        for k in range(i2 - i1): fmap[i1 + k] = full[j1 + k]["start"]
w_ = wave.open("edit/cutF16.wav"); a = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(float) / 32768
db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(a) - 320, 160)])
low = db < -30; ons = [i / 100 for i in range(1, len(low)) if low[i - 1] and not low[i]]
def dist(t): return min(abs(t - o) for o in ons)
FIX2 = {6: 1.90, 7: 2.10, 8: 2.27, 9: 2.80, 68: 21.33, 69: 21.84, 76: 25.42}
out = []
for k in range(len(T)):
    if k in FIX2: out.append(FIX2[k]); continue
    cands = [c for c in (fmap.get(k), C.get(T[k][1]) if T[k][1] is not None else None) if c is not None]
    out.append(min(cands, key=dist))
for k in range(1, len(out)):                      # monotonic, ≥ 0.05 s apart
    if out[k] < out[k - 1] + 0.05: out[k] = round(out[k - 1] + 0.05, 2)
for k, x in enumerate(words):
    x["start"] = round(out[k], 2); x["end"] = round(max((out[k + 1] - 0.02) if k + 1 < len(out) else 49.80, out[k] + 0.06), 2)
json.dump({"words": words}, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
print("\nPASS2"); print(" ".join(f"{i}:{x['text']}[{x['start']:.2f}]" for i, x in enumerate(words)))

# --- third pass (final): the chunk pass is right almost everywhere (its onsets sit on the gap ends; the full pass runs
# ~0.35 s early). Hand fixes where the chunk pass merged or skipped words, checked on the cutF16 energy dips.
FIX3 = {6: 1.91, 7: 2.12, 8: 2.27, 9: 2.80, 47: 14.15, 57: 17.38, 58: 17.95, 59: 18.04, 60: 18.20, 61: 18.58, 62: 18.70,
        63: 19.04, 64: 19.25, 65: 19.66, 66: 20.10, 68: 21.33, 69: 21.84, 76: 25.42, 77: 25.50, 86: 28.12, 137: 45.08,
        138: 45.22, 139: 46.36}
out = [FIX3.get(k, C[ci] if ci is not None else None) for k, (w, ci) in enumerate(T)]
for k in range(1, len(out)):
    if out[k] < out[k - 1] + 0.05: out[k] = round(out[k - 1] + 0.05, 2)
for k, x in enumerate(words):
    x["start"] = round(out[k], 2); x["end"] = round(max((out[k + 1] - 0.02) if k + 1 < len(out) else 49.80, out[k] + 0.06), 2)
json.dump({"words": words}, open("edit/words.json", "w"), ensure_ascii=False, indent=0)
print("\nPASS3"); print(" ".join(f"{i}:{x['text']}[{x['start']:.2f}]" for i, x in enumerate(words)))
