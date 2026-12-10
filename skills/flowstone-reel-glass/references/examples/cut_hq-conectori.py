"""HQ video-only copy (1440x2560) that has EXACTLY the frame count of edit/cutF.mp4.
cutF is joined with the concat FILTER on video+audio, which pads video at joins where a segment's audio is longer
(conectori reel: 1899 frames vs 1895 for a video-only concat = 4 frames of lip drift by the end). So concat the HQ
video of every segment with the AUDIO of the matching edit/_segs segment, then throw the audio away."""
import json, subprocess, os, glob
E = json.load(open("edit/edl.json")); src = E["sources"]["src"]; os.makedirs("edit/_hq", exist_ok=True)
for i, r in enumerate(E["ranges"]):
    a, b = r["start"], r["end"]; out = f"edit/_hq/s{i:02d}.mov"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.4f}", "-i", src, "-t", f"{b - a:.4f}", "-an", "-vf", "scale=1440:2560:flags=lanczos,fps=30",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
A = sorted(glob.glob("edit/_segs/s*.mov")); B = sorted(glob.glob("edit/_hq/s*.mov")); N = len(A); inp = []
for x, y in zip(B, A): inp += ["-i", y, "-i", x]
fc = "".join(f"[{2 * i + 1}:v][{2 * i}:a]" for i in range(N)) + f"concat=n={N}:v=1:a=1[v][a];[a]anullsink"
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                "-pix_fmt", "yuv420p", "-r", "30", "edit/cutHQ.mp4"], check=True)
for p in ("edit/cutF.mp4", "edit/cutHQ.mp4"):
    print(p, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets",
                             "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
