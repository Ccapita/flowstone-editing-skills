"""Vocea (loudnorm -16 LUFS) + SFX (edit/sfx_cues.json), fără muzică -> edit/mix.wav; apoi DRAFT N la 1,08× (+ telefon).
Ultimul cadru ține 0,4 s după „bun.”. Accelerarea e pe randarea terminată (setpts + atempo: tonul vocii rămâne).
Rulare: .venv/bin/python edit/mix.py <N>   (după `npx hyperframes render -o ../renders/vN.mp4` din comp/)"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent.parent
N = sys.argv[1] if len(sys.argv) > 1 else "1"
HOLD = 0.4
SPEED = 1.08
SFX = Path("/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-tierlist/assets/sfx")
cues = json.loads((P / "edit/sfx_cues.json").read_text())
inp = ["-i", str(P / "edit/voice.wav")]
parts = [f"[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[v]"]
for k, c in enumerate(cues, 1):
    inp += ["-i", str(SFX / f"{c['sfx']}.mp3")]
    ms = max(0, int(c["t"] * 1000))
    parts.append(f"[{k}:a]aresample=48000,volume={c['db']}dB,adelay={ms}|{ms}[s{k}]")
mixin = "[v]" + "".join(f"[s{k}]" for k in range(1, len(cues) + 1))
parts.append(f"{mixin}amix=inputs={len(cues) + 1}:normalize=0:duration=first,alimiter=limit=0.891:level=false[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(parts), "-map", "[a]", "-ac", "2",
                str(P / "edit/mix_raw.wav")], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(P / "edit/mix_raw.wav")],
                           capture_output=True, text=True).stdout)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / "edit/mix_raw.wav"), "-af", "apad", "-t", f"{dur + HOLD:.3f}",
                str(P / "edit/mix.wav")], check=True)
out = P / f"GOOGLE DRAFT {N}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / f"renders/v{N}.mp4"), "-i", str(P / "edit/mix.wav"),
                "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={HOLD},setpts=PTS/{SPEED},fps=30[v];[1:a]atempo={SPEED}[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "libx264", "-crf", "26", "-preset", "medium",
                "-vf", "scale=720:-2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                str(P / f"GOOGLE DRAFT {N} (telefon).mp4")], check=True)
print(out)
