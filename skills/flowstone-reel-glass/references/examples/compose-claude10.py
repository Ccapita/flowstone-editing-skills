#!/usr/bin/env python3
"""Final composite for "Îl folosești la 10%": face (bottom) + cards (top band) + Higgsfield B-roll over
"cât tu încă dormi" + karaoke captions, then voice (loudnorm) + music (6%) + SFX cues in one audio pass.
Usage (from the project folder): python compose.py [crop_y=590]"""
import json, subprocess, sys, os
CY = int(sys.argv[1]) if len(sys.argv) > 1 else 590
SKILL = "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"
MUSIC = os.environ.get("MUSIC", f"{SKILL}/assets/bg-music.m4a")
MUSIC_VOL = os.environ.get("MUSIC_VOL", "0.06")
OUT = "renders/claude-10-FINAL.mp4"
tm = json.load(open("cards/timing.json"))
A, B = tm["broll"]                       # B-roll window = next beat start, so the faded card never flashes
BR_IN = 2.50                             # best slice of broll/dormi.mp4 (cyan -> violet rim light)
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit/cutF.mp4"],
                           capture_output=True, text=True).stdout)
os.makedirs("renders", exist_ok=True)

fc = (f"[0:v]scale=1080:-2,crop=1080:1056:0:{CY}[v];color=c=black:s=1080x1920:r=25[bg];[bg][v]overlay=0:864:shortest=1[stage];"
      f"[1:v]crop=1080:864:0:0[ctop];[stage][ctop]overlay=0:0[wc];"
      f"color=c=black:s=1080x864:r=25[blk];[wc][blk]overlay=0:0:shortest=1:enable='between(t,{A},{B})'[wcb];"
      f"[3:v]trim={BR_IN}:{BR_IN + B - A + 0.1:.2f},setpts=PTS-STARTPTS,fps=25,scale=-2:864,crop=1080:864,setsar=1,setpts=PTS+{A}/TB[bv];"
      f"[wcb][bv]overlay=0:0:eof_action=pass:enable='between(t,{A},{B})'[wb];[wb][2:v]overlay=0:78[final]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "edit/cutF.mp4", "-i", "cards/cards_all.mp4", "-framerate", "12", "-i", "edit/capt/%05d.png",
                "-i", "broll/dormi.mp4", "-filter_complex", fc, "-map", "[final]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-pix_fmt", "yuv420p", "-r", "25", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT + ".noaudio.mp4"], check=True)

# ---- SFX cues (file, time, volume): times = card tween starts (cards/gen.py), cut timeline ----
P, W, TH, CL = "sfx/pop.mp3", "sfx/whoosh-snap.mp3", "sfx/thud.wav", "sfx/caption-mouse-down.wav"
CUES = [(W, 2.04, 0.18), (P, 3.80, 0.32),                                   # hook: meter starts, 10% lands
        (P, 6.02, 0.24), (P, 6.38, 0.24), (P, 6.78, 0.24), (W, 7.40, 0.22), (P, 7.50, 0.28),   # 1-2-3 -> Claude
        (P, 9.98, 0.28), (P, 10.78, 0.28),                                  # Gmail, Calendar
        (CL, 11.62, 0.10), (CL, 11.95, 0.10), (CL, 12.30, 0.10), (CL, 12.65, 0.10),          # typing
        (P, 12.94, 0.2), (P, 13.34, 0.2), (P, 13.74, 0.2),                  # answer rows
        (W, 15.14, 0.22), (TH, 16.52, 0.22), (TH, 16.90, 0.22), (TH, 18.04, 0.22),          # folder + files
        (W, 18.58, 0.18), (CL, 19.44, 0.16), (CL, 20.08, 0.16), (P, 21.34, 0.2),            # offer
        (W, 22.86, 0.26), (P, 23.50, 0.2)] + [(CL, 24.00 + k * 0.07, 0.09) for k in range(7)] + [   # schedule, weekdays
        (W, 25.02, 0.24), (W, 26.16, 0.18), (P, 26.46, 0.18), (P, 26.79, 0.18), (P, 27.12, 0.18),  # clock + report
        (W, 28.02, 0.2),                                                    # B-roll in
        (P, 30.38, 0.3), (TH, 30.82, 0.42), (W, 32.10, 0.24),               # CTA: bubble, CLAUDE, guide
        (CL, 33.36, 0.16), (CL, 33.44, 0.16), (CL, 33.52, 0.16),            # copy -> checks
        (P, 33.80, 0.24), (P, 35.18, 0.24), (P, 36.22, 0.24), (TH, 37.12, 0.4), (P, 37.84, 0.28)]   # final
inputs = ["-i", OUT + ".noaudio.mp4", "-i", MUSIC]
for f, _, _ in CUES:
    inputs += ["-i", f]
parts = [f"[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[vo]",
         f"[1:a]atrim=start=4,asetpts=PTS-STARTPTS,volume={MUSIC_VOL},afade=in:st=0:d=0.5,afade=out:st={max(0, DUR - 2):.2f}:d=2[m]"]
for k, (_, t, v) in enumerate(CUES):
    ms = int(t * 1000)
    parts.append(f"[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=mono,volume={v},adelay={ms}|{ms}[s{k}]")
mix = "[vo][m]" + "".join(f"[s{k}]" for k in range(len(CUES)))
parts.append(f"{mix}amix=inputs={len(CUES) + 2}:normalize=0:duration=first,alimiter=limit=0.891:level=false[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
os.remove(OUT + ".noaudio.mp4")
print("DONE ->", OUT, f"({len(CUES)} SFX cues, crop_y={CY}, B-roll {A}-{B})")
