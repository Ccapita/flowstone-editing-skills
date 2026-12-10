"""python edit/probe.py t0 t1 [...]: transcrie ferestre mici din edit/voice.wav (timeline-ul tăiat), singure."""
import json, subprocess, os, sys
v = [float(x) for x in sys.argv[1:]]
for a, b in zip(v[::2], v[1::2]):
    d = f"edit/probe/c_{a:.2f}_{b:.2f}"; os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", "edit/voice.wav", "-ac", "1", "-ar", "16000",
                    "-af", "apad=pad_dur=0.6", f"{d}/a.wav"], check=True)
    if not os.path.exists(f"{d}/transcript.json"):
        subprocess.run(["npx", "--yes", "hyperframes", "transcribe", f"{d}/a.wav", "-m", "large-v3-turbo", "-l", "ro", "-o", f"{d}/transcript.json"], capture_output=True)
    print(f"== {a}-{b}: " + "  ".join(f"{w['text']}[{w['start'] + a:.2f}-{w['end'] + a:.2f}]" for w in json.load(open(f"{d}/transcript.json"))), flush=True)
