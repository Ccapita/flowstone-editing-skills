"""edit/words.json = per-sentence whisper passes (each EDL range transcribed alone, so every sentence starts on its onset),
text fixed (încasat, facturile, service, să-ți, ERP, anunțurile) and the times hand-set where the energy dips disagree
(hook 0-3 s, „Un ERP personalizat”, „Se leagă … WhatsApp”, „la service”). Check: python lucru/words_final.py"""
import json
W = json.load(open('edit/rs/seg_words.json'))['words']
out = []
i = 0
while i < len(W):
    w = dict(W[i]); t = w['text']
    if t == 'în' and i + 1 < len(W) and W[i + 1]['text'] == 'casa,':
        w = {**w, 'text': 'încasat,', 'end': W[i + 1]['end']}; i += 1
    elif t == 'să' and i + 1 < len(W) and W[i + 1]['text'] == 'te':
        w = {**w, 'text': 'să-ți', 'end': W[i + 1]['end']}; i += 1
    out.append(w); i += 1
FIX_TEXT = {'factorile': 'facturile', 'WhatsApp?': 'WhatsApp,', 'La': 'la', 'servici,': 'service,', 'NREP': 'ERP',
            'anunțile': 'anunțurile', 'vizionare': 'vizionare,', 'apartamentul': 'apartamentul,', 'normal': 'normal,', 'magazin': 'magazin,'}
for w in out:
    w['text'] = FIX_TEXT.get(w['text'], w['text'])
def setw(txt, start, end=None, nth=0):
    hits = [w for w in out if w['text'] == txt]
    w = hits[nth]; w['start'] = start
    if end is not None: w['end'] = end
# hook (energy dips 1.72 / 2.07 / 3.05)
setw('încasat,', 1.20, 1.66); setw('deschizi', 1.66, 2.08); setw('5', 2.10, 2.26); setw('aplicații,', 2.27, 3.05)
# „clienți … WhatsApp,”: onset 3.16, the chunk pass matches the dips here
for txt, a, b, n in [('clienți', 3.16, 3.44, 0), ('în', 3.46, 3.56, 0), ('Excel,', 3.57, 3.96, 0), ('facturile', 3.98, 4.30, 0),
                     ('în', 4.31, 4.37, 1), ('alt', 4.38, 4.53, 0), ('program', 4.54, 4.76, 0), ('și', 4.78, 4.92, 0),
                     ('discuțiile', 4.93, 5.38, 0), ('pe', 5.39, 5.48, 0), ('WhatsApp,', 5.49, 5.93, 0)]:
    setw(txt, a, b, n)
setw('la', 6.11, 6.32, 0); setw('service,', 6.33, 6.66)
# „Un ERP personalizat fix” (onset 12.26, dip 12.72, pause 13.40-13.58)
setw('Un', 12.26, 12.35); setw('ERP', 12.36, 12.72); setw('personalizat', 12.74, 13.22); setw('fix', 13.23, 13.40)
# „Se leagă … și” (syllable dips 15.24 / 15.44 / 15.60 / 15.88 / 16.51 pause / 17.18 / 17.76 / 18.19)
for txt, a, b, n in [('Se', 14.74, 14.95, 0), ('leagă', 14.96, 15.26, 0), ('de', 15.27, 15.43, 1), ('ce', 15.44, 15.51, 0),
                     ('ai', 15.52, 15.66, 1), ('deja,', 15.68, 15.88, 0), ('facturare,', 15.90, 16.51, 0), ('SPV,', 16.60, 17.17, 0),
                     ('bancă,', 17.18, 17.75, 0), ('WhatsApp', 17.76, 18.18, 0), ('și', 18.19, 18.27, 1), ('multe', 18.27, 18.48, 0),
                     ('alte', 18.49, 18.69, 0), ('aplicații', 18.70, 19.12, 0)]:
    setw(txt, a, b, n)
setw('În', 23.37, 23.43)
for k in range(len(out) - 1):                 # no overlaps, no zero-width words
    out[k]['end'] = min(out[k]['end'], out[k + 1]['start'])
    if out[k]['end'] - out[k]['start'] < 0.05: out[k]['end'] = min(out[k + 1]['start'], out[k]['start'] + 0.08)
words = [{'text': w['text'], 'start': round(w['start'], 3), 'end': round(w['end'], 3), 'type': 'word'} for w in out]
json.dump({'words': words}, open('edit/words.json', 'w'), ensure_ascii=False, indent=0)
for k, w in enumerate(words): print(k, w['text'], w['start'], w['end'])
