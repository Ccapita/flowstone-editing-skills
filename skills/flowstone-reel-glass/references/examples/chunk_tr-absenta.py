import subprocess, json, sys, os
# transcribe the raw in chunks split at sure silences -> accurate word times on the raw timeline
B=[0,3.53,7.63,15.30,22.65,24.90,33.00,38.70,44.60,47.95,53.40]
os.makedirs('edit/rawch',exist_ok=True); out=[]
for i in range(len(B)-1):
    a,b=B[i],B[i+1]; w=f'edit/rawch/c{i:02d}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i','edit/mov.wav',w],check=True)
    subprocess.run(['npx','hyperframes','transcribe',w,'-m','large-v3-turbo','-l','ro','-d',f'edit/rawch/c{i:02d}'],capture_output=True)
    for x in json.load(open(f'edit/rawch/c{i:02d}/transcript.json')):
        out.append({'text':x['text'],'start':round(a+x['start'],3),'end':round(a+x['end'],3),'chunk':i})
json.dump(out,open('edit/raw_words.json','w'),ensure_ascii=False,indent=0)
for w in out: print(f"{w['chunk']:2d} {w['start']:6.2f}-{w['end']:6.2f} {w['text']}")
