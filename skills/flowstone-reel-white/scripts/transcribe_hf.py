#!/usr/bin/env python3
"""Local Romanian transcription through HyperFrames (whisper large-v3-turbo), in the SAME output shape as
transcribe.py (ElevenLabs Scribe): <edit-dir>/transcripts/<stem>.json = {"words":[{"text","start","end","type":"word"}]}.

FlowStone default (ReelEditor CLAUDE.md, Oct 2026): `npx hyperframes transcribe <file> -m large-v3-turbo -l ro`.
The model and language are never omitted: the HyperFrames default (small.en) breaks Romanian.
No API key needed. Usage (same CLI as transcribe.py):
    python transcribe_hf.py <video> --edit-dir edit [--language ro] [--model large-v3-turbo]
A re-cut file with the same name is always re-transcribed (no cache), so a stale transcript can't survive a re-cut.
"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("video", type=Path)
ap.add_argument("--edit-dir", type=Path, default=None)
ap.add_argument("--language", default="ro")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--num-speakers", default=None, help="accepted for CLI compatibility, ignored")
a = ap.parse_args()

video = a.video.resolve()
edit_dir = (a.edit_dir or video.parent / "edit").resolve()
out = edit_dir / "transcripts" / f"{video.stem}.json"
out.parent.mkdir(parents=True, exist_ok=True)

with tempfile.TemporaryDirectory() as td:
    r = subprocess.run(["npx", "--yes", "hyperframes", "transcribe", str(video), "-m", a.model, "-l", a.language, "-d", td],
                       capture_output=True, text=True)
    src = Path(td) / "transcript.json"
    if r.returncode != 0 or not src.exists():
        sys.exit(f"hyperframes transcribe failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    raw = json.loads(src.read_text())

items = raw["words"] if isinstance(raw, dict) else raw
words = [{"text": w["text"].strip(), "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "type": "word"}
         for w in items if w.get("text", "").strip()]
out.write_text(json.dumps({"words": words, "source": "hyperframes", "model": a.model, "language": a.language},
                          ensure_ascii=False, indent=1))
print(f"{len(words)} words -> {out}")
