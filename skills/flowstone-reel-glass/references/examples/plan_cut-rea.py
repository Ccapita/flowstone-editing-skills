"""Plan the tight cut: quiet runs (< -34 dB, >= 0.13 s) on the raw, breath check by >4 kHz share,
each run cut to 0.03 s tail + 0.03 s before the onset, frame-aligned (30 fps). Writes edit/edl.json + prints the map."""
import json, subprocess, numpy as np
SRC = "/Users/Codrin/Downloads/3.MP4"
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC,"-vn","-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32)
H = 480; n = len(a)//H; fr = a[:n*H].reshape(n,H)
db = 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
sp = np.abs(np.fft.rfft(fr*np.hanning(H),axis=1))**2; f = np.fft.rfftfreq(H,1/48000)
hf = sp[:,f>4000].sum(1)/(sp.sum(1)+1e-12)
q = db < -34; runs=[]; i=0
while i < n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        if j-i>=13: runs.append((i,j))
        i=j
    else: i+=1
cuts=[]
for s,e in runs:
    t0,t1=s/100,e/100
    if t0 < 0.05:  # lead-in
        cuts.append((0.0, round((t1-0.06)*30)/30)); continue
    if t1 > n/100-0.05: tail=(t0+0.25); cuts.append((round(tail*30)/30, None)); continue
    if hf[s:e].mean()>0.4 and t1-t0<0.16: continue   # fricative inside a word, not a pause
    pre=0.08 if hf[s:e].mean()>0.12 else 0.03
    r0,r1=t0+0.03,t1-pre
    if r1-r0>=0.05: cuts.append((round(r0*30)/30, round(r1*30)/30))
    print(f"run {t0:6.2f}-{t1:6.2f} {t1-t0:.2f}s  peak {db[s:e].max():5.1f} dB  hf {hf[s:e].mean():.2f}")
print("cuts", cuts)
dur = n/100
keep=[];t=0.0
for x,y in cuts:
    if y is None: keep.append((t,x)); t=None; break
    if x>t: keep.append((t,x))
    t=y
if t is not None: keep.append((t,dur))
keep=[(round(x,3),round(y,3)) for x,y in keep if y-x>0.05]
json.dump({"sources":{"src":SRC},"ranges":[{"start":x,"end":y} for x,y in keep]},open("edit/edl.json","w"),indent=1)
tot=sum(y-x for x,y in keep); print("keep",len(keep),"segments, total",round(tot,2),"s of",round(dur,2))
def m(tt):
    o=0.0
    for x,y in keep:
        if tt>=y: o+=y-x
        elif tt>x: o+=tt-x
    return round(o,2)
json.dump(keep,open("edit/keep.json","w"))
W=json.load(open("edit/hf_raw/transcript.json"))
print(" ".join(f"{w['text']}[{m(w['start'])}]" for w in W))
