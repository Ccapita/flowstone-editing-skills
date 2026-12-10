#!/usr/bin/env python3
"""Repair the recurring whisper errors before generating cards or captions.

Run this after EVERY re-transcribe. Whisper renders the same things differently from
pass to pass, and each variant breaks either the karaoke text or the card anchors:

  * hyphen-led tokens        "day" "-to" "-day"  -> three captions, two starting with "-"
  * split compound words     "comment" heard as "come in" / "come and" (2 tokens, not 1)
  * mangled proper nouns     "Slop" -> "slob",  "Reel" -> "real"
  * dropped/!changed plurals  "emails" -> "email"

The word-index shift from a split compound is the dangerous one: it silently moves every
card anchor after it by one.

usage:
    python fix_transcript.py in.json out.json [subs.json]

subs.json (optional, per project; start from references/examples/subs-ro.json):
{
  "merge":   [["flow", "stone", "FlowStone"], ["claude", "cod", "Claude Code"]],
  "rename":  {"fapturile": "facturile", "cpf": "SPV"},
  "context": [["despre", "ei", "AI"], ["cu", "ea", "AI"]]
}

FlowStone / Romanian (CLAUDE.md):
  * "AI" comes back as "ei" / "ea" / "ai". Fix it ONLY by context: a "context" rule [prev, word, into] renames
    `word` when the word before it is `prev` ("despre ei" -> "despre AI"). Never rename a lone "ei".
  * Brand names are always spelled: Codrin, FlowStone, stoneflow.ro, Claude, Claude Code, SPV, ANAF
    (the BRAND map below is applied on every run).
  * Never fold diacritics: "să", "și", "ț" stay.
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
subs = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
BRAND_MERGE = [["flow", "stone", "FlowStone"], ["stone", "flow", "stoneflow"], ["claude", "cod", "Claude Code"],
               ["claude", "code", "Claude Code"], ["clod", "code", "Claude Code"]]
BRAND = {"flowstone": "FlowStone", "flostone": "FlowStone", "stoneflow.ro": "stoneflow.ro", "claude": "Claude",
         "clod": "Claude", "spv": "SPV", "anaf": "ANAF", "codrin": "Codrin", "chatgpt": "ChatGPT", "n8n": "n8n"}
merge = BRAND_MERGE + subs.get("merge", [])
rename = {**BRAND, **{k.lower(): v for k, v in subs.get("rename", {}).items()}}
context = [(a.lower(), b.lower(), into) for a, b, into in subs.get("context", [])]

d = json.load(open(src, encoding="utf-8"))
w = d["words"]
notes = []


def bare(x):
    return x.lower().strip().rstrip(",.;:!?")


# 1) hyphen-led tokens
for i, x in enumerate(w):
    if x["text"].startswith("-") and len(x["text"]) > 1:
        x["text"] = x["text"].lstrip("-")
        notes.append(f"hyphen@{i}")

# 2) merge split compounds (every match, keeps punctuation off the joint)
for a, b, into in merge:
    i = 0
    while i < len(w) - 1:
        if bare(w[i]["text"]) == a.lower() and bare(w[i + 1]["text"]) == b.lower():
            tail = w[i + 1]["text"][len(bare(w[i + 1]["text"])):]
            w[i] = {"text": into + tail, "start": w[i]["start"],
                    "end": w[i + 1]["end"], "type": "word"}
            del w[i + 1]
            notes.append(f"merge {a}+{b}->{into}@{i}")
        i += 1

# 2b) context renames: "despre ei" -> "despre AI" (never a lone "ei")
for i in range(1, len(w)):
    for a, b, into in context:
        if bare(w[i - 1]["text"]) == a and bare(w[i]["text"]) == b:
            tail = w[i]["text"][len(b):]
            w[i]["text"] = into + tail
            notes.append(f"{a} {b}->{into}@{i}")

# 3) renames, preserving trailing punctuation
for x in w:
    k = bare(x["text"])
    if k in rename:
        tail = x["text"][len(k):] if x["text"].lower().startswith(k) else ""
        new = rename[k] + tail
        if new != x["text"]:
            x["text"] = new
            notes.append(rename[k])

json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(w)} words -> {dst}   fixes: {', '.join(notes) or 'none'}")

flags = [(i, x) for i, x in enumerate(w)
         if x["end"] - x["start"] > 0.9 or x["end"] <= x["start"]]
for i, x in flags:
    print(f"  ! word {i} {x['text']!r} spans {x['end']-x['start']:.2f}s "
          f"({x['start']:.2f}-{x['end']:.2f}) - check it with speech_map.py; "
          f"whisper hangs pauses on the neighbouring word")
