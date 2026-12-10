"""Fish Audio TTS, zero-shot clone of Codrin's voice from a clean slice of the same take.
usage: fish_tts.py <ref.wav> <ref_text> <text> <out.wav> [model] [n_takes]"""
import sys, ormsgpack, requests
sys.path.insert(0, "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-dark/scripts")
from fish_audio import load_api_key

ref, ref_text, text, out = sys.argv[1:5]
model = sys.argv[5] if len(sys.argv) > 5 else "s2.1-pro"
n = int(sys.argv[6]) if len(sys.argv) > 6 else 1
body = {"text": text, "references": [{"audio": open(ref, "rb").read(), "text": ref_text}],
        "format": "wav", "sample_rate": 44100, "temperature": 0.7, "top_p": 0.7,
        "prosody": {"speed": 1, "volume": 0, "normalize_loudness": True}, "latency": "normal"}
key = load_api_key()
for i in range(n):
    r = requests.post("https://api.fish.audio/v1/tts", data=ormsgpack.packb(body), timeout=300,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/msgpack", "model": model})
    if r.status_code != 200:
        sys.exit(f"HTTP {r.status_code}: {r.text[:300]}")
    p = out if n == 1 else out.replace(".wav", f"_{i+1}.wav")
    open(p, "wb").write(r.content)
    print("saved", p, len(r.content))
