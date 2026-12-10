"""Voice (cut, loudnorm -16) + music (placeholder, 6%) + SFX cues (edit/sfx_cues.json + CTA) -> edit/mix.wav."""
import json, subprocess, os
SK = "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-glass/assets"
MUSIC = os.environ.get("MUSIC", f"{SK}/bg-music.m4a"); MV = os.environ.get("MUSIC_VOL", "0.06")
W = json.load(open("edit/words.json"))["words"]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit/cutF.mp4"], capture_output=True, text=True).stdout)
cues = json.load(open("edit/sfx_cues.json")) + [{"file": "pop.mp3", "t": W[97]["start"] - 0.02, "vol": 0.32}, {"file": "thud.wav", "t": W[97]["start"], "vol": 0.2}]
files = sorted({c["file"] for c in cues})
inp = ["-i", "edit/cutF.mp4", "-i", MUSIC] + sum([["-i", f"{SK}/sfx/{f}"] for f in files], [])
parts = ["[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[vo]",
         f"[1:a]atrim=start=4,asetpts=PTS-STARTPTS,volume={MV},afade=in:st=0:d=0.5,afade=out:st={max(0, DUR - 1.5):.2f}:d=1.5[m]"]
for j, f in enumerate(files):
    ks = [k for k, c in enumerate(cues) if c["file"] == f]
    parts.append(f"[{j + 2}:a]aformat=sample_rates=48000:channel_layouts=mono,asplit={len(ks)}" + "".join(f"[r{k}]" for k in ks))
    for k in ks:
        ms = max(0, int(cues[k]["t"] * 1000)); parts.append(f"[r{k}]volume={cues[k]['vol']},adelay={ms}|{ms}[s{k}]")
parts.append("[vo][m]" + "".join(f"[s{k}]" for k in range(len(cues))) + f"amix=inputs={len(cues) + 2}:normalize=0:duration=first,alimiter=limit=0.891:level=false[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(parts), "-map", "[a]", "-ac", "2", "-ar", "48000", "edit/mix.wav"], check=True)
print("mix ok", len(cues), "cues")
