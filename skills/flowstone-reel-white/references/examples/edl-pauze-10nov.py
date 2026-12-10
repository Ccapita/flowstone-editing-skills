"""EDL from the raw's real pauses: cut every pause >= 0.30 s (speech edges from the -38 dB envelope),
keep 0.10 s after the last word and 0.08 s before the next. Drops the first CTA take (56.2-59.1)."""
import json, numpy as np
db = np.load('edit/env_db.npy')           # 10 ms hops, 25 ms window
DUR = 63.78
sp = db > -36
def runs(mask, val):
    out=[]; st=None
    for i,v in enumerate(mask):
        if v==val and st is None: st=i
        if v!=val and st is not None: out.append((st,i)); st=None
    if st is not None: out.append((st,len(mask)))
    return out
for a,b in runs(sp, True):                       # speech blips < 0.10 s inside a pause = breath/click
    if b-a < 10: sp[a:b] = False
# speech blocks
blocks = []; s = None
for i, v in enumerate(sp):
    if v and s is None: s = i
    if not v and s is not None: blocks.append([s * .01, i * .01]); s = None
if s is not None: blocks.append([s * .01, len(sp) * .01])
# merge blocks separated by < 0.30 s
m = [blocks[0]]
for a, b in blocks[1:]:
    if a - m[-1][1] < 0.30: m[-1][1] = b
    else: m.append([a, b])
m = [x for x in m if x[1] - x[0] > 0.12]          # drop lone clicks/breaths
fr = lambda t: round(round(t * 30) / 30, 4)
R = []
for a, b in m:
    if 56.0 < a < 59.5: continue                      # first CTA take („…dacă se merită”), keep the second
    R.append({"start": fr(max(0, a - 0.08)), "end": fr(min(DUR, b + 0.10))})
R[0]["start"] = 0.0
R[-1]["end"] = fr(min(DUR, R[-1]["end"] + 0.25))     # protect the last word's release
# hand fixes from the hf (>3.5 kHz) check: the F of „Filmează” and the S of „Scrie-mi” start before the RMS rise
FIX = {43.4667: 43.4, 59.8667: 59.8}
for r in R:
    for k, v in FIX.items():
        if abs(r["start"] - k) < 0.02: r["start"] = v
# glue ranges that would overlap
out = [R[0]]
for r in R[1:]:
    if r["start"] <= out[-1]["end"]: out[-1]["end"] = r["end"]
    else: out.append(r)
for i, r in enumerate(out):
    nxt = out[i + 1]["start"] if i + 1 < len(out) else None
    print(f"{i:2d} {r['start']:6.2f}-{r['end']:6.2f}" + (f"   cut {nxt - r['end']:.2f}s" if nxt else ""))
json.dump({"sources": {"src": "/Users/Codrin/Downloads/2.MP4"}, "ranges": out}, open('edit/edl.json', 'w'), indent=1)
print('kept', round(sum(r['end'] - r['start'] for r in out), 2), 's of', DUR)
