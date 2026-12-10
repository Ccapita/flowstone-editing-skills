#!/usr/bin/env python3
"""Romanian word-level transcription through HyperFrames (CLAUDE.md rule: never the default small.en).

Runs `npx hyperframes transcribe <video> -m large-v3-turbo -l ro` in a scratch folder and converts its
output (a list of {text,start,end,id}) to the shape every script in this skill reads:
    { "language": "ro", "words": [ { "text": "...", "start": 0.04, "end": 0.36, "type": "word" }, ... ] }

usage: python transcribe_ro.py <video> <out.json>

Then ALWAYS run fix_transcript.py (brand names, "AI" heard as "ei/ea/ai", split words) and check the word
edges after pauses with silencedetect / speech_map.py: whisper glues a pause onto the next word's start.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
video, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
if not video.exists():
    sys.exit(f"missing input: {video}")

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["npx", "--yes", "hyperframes", "transcribe", str(video),
                    "-m", "large-v3-turbo", "-l", "ro", "-d", tmp], check=True)
    raw = json.loads((Path(tmp) / "transcript.json").read_text(encoding="utf-8"))

words = raw["words"] if isinstance(raw, dict) else raw
data = {"language": "ro", "words": [
    {"text": w["text"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "type": "word"}
    for w in words if str(w.get("text", "")).strip()]}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(data['words'])} words -> {out}")
