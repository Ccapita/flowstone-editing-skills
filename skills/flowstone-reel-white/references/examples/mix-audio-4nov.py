#!/usr/bin/env python3
"""edit/mix.wav = the voice (loudnorm, dialog level) + the SFX cues from edit/sfx_cues.json, limited to -1 dBTP, padded to TOTAL.
No music (Codrin adds it from the Instagram library)."""
import json, subprocess
cues = json.load(open("edit/sfx_cues.json")); TOTAL = json.load(open("edit/modes.json"))["total"]
args = ["ffmpeg", "-v", "error", "-y", "-i", "edit/cutF.mp4"]
fc = ["[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[v]"]
for k, c in enumerate(cues):
    args += ["-i", f"sfx/{c['file']}"]; ms = max(0, round(c["t"] * 1000))
    fc.append(f"[{k + 1}:a]aresample=48000,aformat=channel_layouts=mono,volume={c['vol']},adelay={ms}|{ms}[s{k}]")
fc.append("[v]" + "".join(f"[s{k}]" for k in range(len(cues))) + f"amix=inputs={len(cues) + 1}:normalize=0:duration=first,alimiter=limit=0.891:level=false[a]")
subprocess.run(args + ["-filter_complex", ";".join(fc), "-map", "[a]", "-ac", "1", "-ar", "48000", "edit/mix_raw.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "edit/mix_raw.wav", "-af", "apad", "-t", f"{TOTAL:.3f}", "edit/mix.wav"], check=True)
print("mix.wav", TOTAL, "s,", len(cues), "cues")
