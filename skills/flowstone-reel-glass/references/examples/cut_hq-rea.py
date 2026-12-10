"""Same EDL as cutF, video only, 1440x2560 (zoomed modes stay sharp) -> edit/cutHQ.mp4."""
import json, subprocess, os
E = json.load(open("edit/edl.json")); src = E["sources"]["src"]; os.makedirs("edit/_hq", exist_ok=True); segs = []
for i, r in enumerate(E["ranges"]):
    a, b = r["start"], r["end"]; out = f"edit/_hq/s{i:02d}.mov"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.4f}", "-i", src, "-t", f"{b - a:.4f}", "-an", "-vf", "scale=1440:2560:flags=lanczos,fps=30",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True); segs.append(out)
inp = sum([["-i", s] for s in segs], [])
fc = "".join(f"[{i}:v]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                "-pix_fmt", "yuv420p", "-r", "30", "edit/cutHQ.mp4"], check=True)
for p in ("edit/cutF.mp4", "edit/cutHQ.mp4"):
    print(p, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets,duration",
                             "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
