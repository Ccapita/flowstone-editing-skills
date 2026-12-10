#!/usr/bin/env python3
"""Pause-anchored word times for a FINAL cut (19 Oct 2026 lesson).

Whisper word timings on a whole 35 s cut drifted by up to 0.5 s against the audio (two passes disagreed by 0.3-0.5 s,
whisper.cpp DTW was later still). Re-transcribing short chunks split at real pauses pins every chunk's first word on its
energy onset and keeps the drift inside a chunk small. Verified on fricatives (ș/ci/s bursts) on the 53-sec reel.

usage: python align_chunks.py edit/cutF.mp4 edit/tF/transcripts/cutF.json edit/words.json
Writes {"words":[{text,start,end,type}]} with the ORIGINAL transcript's text (index by index) and the chunk times.
If the word counts differ (a chunk dropped/merged a word) it prints the chunk words and stops: map them by hand.
Pauses = >= 0.08 s below -40 dBFS (10 ms frames). Needs whisper-cli + the HyperFrames large-v3-turbo model.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np

cut, orig_p, out_p = sys.argv[1:4]
M = os.path.expanduser("~/.cache/hyperframes/whisper/models/ggml-large-v3-turbo.bin")
td = tempfile.mkdtemp()
wav = os.path.join(td, "a16.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-ac", "1", "-ar", "16000", wav], check=True)
w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
sr, n, hop = 16000, 320, 160
db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + n] ** 2)) + 1e-9) for i in range(0, len(a) - n, hop)])
q = db < -40; gaps = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) * 0.01 >= 0.08: gaps.append((i * 0.01, j * 0.01))
        i = j
    else: i += 1
dur = len(a) / sr
cuts = [0.0] + [round((g0 + g1) / 2, 2) for g0, g1 in gaps if 0.3 < (g0 + g1) / 2 < dur - 0.3] + [round(dur, 2)]
words = []
for k in range(len(cuts) - 1):
    s, e = cuts[k], cuts[k + 1]
    if e - s < 0.25: continue
    f = os.path.join(td, f"c{k:02d}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(e - s + 0.02), "-i", wav, f], check=True)
    subprocess.run(["whisper-cli", "-m", M, "-l", "ro", "-f", f, "-ojf", "-of", f[:-4], "-ml", "1", "-sow", "-np"], check=True, capture_output=True)
    for seg in json.load(open(f[:-4] + ".json"))["transcription"]:
        t = seg["text"].strip()
        if t: words.append({"text": t, "start": round(s + seg["offsets"]["from"] / 1000, 3), "end": round(s + seg["offsets"]["to"] / 1000, 3)})
orig = [x for x in json.load(open(orig_p))["words"] if x.get("type", "word") == "word"]
if len(orig) != len(words):
    print(f"count mismatch: transcript {len(orig)} vs chunks {len(words)}")
    print(" ".join(f"{i}:{x['text']}[{x['start']:.2f}]" for i, x in enumerate(words)))
    sys.exit(1)
res = [{"text": o["text"], "start": c["start"], "end": c["end"], "type": "word"} for o, c in zip(orig, words)]
for i in range(len(res) - 1): res[i]["end"] = min(res[i]["end"], res[i + 1]["start"])
json.dump({"words": res}, open(out_p, "w"), ensure_ascii=False, indent=0)
print(f"{len(res)} words, {len(cuts) - 1} chunks -> {out_p}")
