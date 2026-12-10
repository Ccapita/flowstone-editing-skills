"""Vocea (loudnorm -16 LUFS) + SFX (edit/sfx_cues.json), fără muzică -> edit/mix.wav; apoi DRAFT N (+ telefon).
Ultimul cadru ține 0,4 s după „începi.”. Rulare: python3 edit/mix.py <N>   (după `npx hyperframes render -o ../renders/vN.mp4`)"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent.parent
N = sys.argv[1] if len(sys.argv) > 1 else "1"
HOLD = 0.4
SFX = Path("/Volumes/SSD-Mac/ReelEditor/content/2026-12-02-saptamana/tools/sfx")
import os
cues = json.loads((P / "edit" / os.environ.get("CUES", "sfx_cues.json")).read_text())
inp = ["-i", str(P / "edit/voice.wav")]
parts = [f"[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad=pad_dur={HOLD}[v]"]
for k, c in enumerate(cues, 1):
    inp += ["-i", str(SFX / f"{c['sfx']}.mp3")]
    ms = max(0, int(c["t"] * 1000))
    parts.append(f"[{k}:a]aresample=48000,volume={c['db']}dB,adelay={ms}|{ms}[s{k}]")
mixin = "[v]" + "".join(f"[s{k}]" for k in range(1, len(cues) + 1))
parts.append(f"{mixin}amix=inputs={len(cues) + 1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(parts), "-map", "[a]", "-ac", "2",
                str(P / "edit/mix.wav")], check=True)
out = P / f"CURSURI DRAFT {N}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / f"renders/v{N}.mp4"), "-i", str(P / "edit/mix.wav"),
                "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={HOLD}[v]",
                "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "libx264", "-crf", "26", "-preset", "medium",
                "-vf", "scale=720:-2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                str(P / f"CURSURI DRAFT {N} (telefon).mp4")], check=True)
print(out)
