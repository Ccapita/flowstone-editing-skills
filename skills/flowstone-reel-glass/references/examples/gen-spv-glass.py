#!/usr/bin/env python3
"""„Facturile din SPV” (FlowStone, glass, CTA SPV). HyperFrames cards on the full 1080x1920 navy plate.

Modes (compose.py puts the video on top): Face = video full screen · Split = cards in y 280-800, video below the seam
(y 910) · Full = cards in y 280-1170, caption lane y ~1250 stays clear.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html, subprocess
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

WS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))["words"]
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {0: "Iar", 6: "SPV?", 7: "Eu", 14: "ora", 15: "7,", 17: "citite,", 19: "mail.", 20: "De", 22: "astăzi", 25: "12",
          26: "facturi,", 29: "doar", 30: "40", 32: "secunde,", 33: "și", 37: "niciuna.", 38: "La", 40: "7", 43: "sistem",
          44: "automatizat", 46: "ia", 48: "SPV,", 49: "AI-ul", 50: "citește", 52: "factură", 55: "pune", 59: "contabilitate",
          62: "achiziții.", 63: "Apoi", 66: "rezumatul", 71: "plată", 73: "până", 74: "când.", 75: "Contabila", 76: "are",
          79: "iar", 80: "eu", 83: "cafeaua", 86: "Câte", 90: "pierzi", 94: "Iar", 98: "sistem", 102: "firma", 104: "scrie",
          105: "SPV", 107: "comentarii", 110: "te", 112: "contacta."}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

EDL = json.load(open("../edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def snap(t, tol=0.1):                 # put a mode switch on a jump cut when one is close (hides the cut)
    j = min(JOINS, key=lambda x: abs(x - t)); return j if abs(j - t) <= tol else t
_m = [0.0, snap(T(7) - 0.04), snap(T(20) - 0.06), T(33) - 0.07, snap(T(38) - 0.06), snap(T(75) - 0.04), snap(T(86) - 0.06),
      T(94) - 0.07, TOTAL]
MODES = [(k, round(x, 3), round(y, 3)) for k, x, y in
         zip(["full", "split", "full", "face", "full", "split", "face", "full"], _m, _m[1:])]
json.dump(MODES, open("../edit/modes.json", "w"))

clips, js, cues = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
def clip(cid, s, e, inner, track, cls=""):
    clips.append(f'<div class="beat clip {cls}" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">{inner}</div>')
def typewrite(sel, text, t, dur, clicks=True):
    js.append(f"(function(){{const o={{n:0}};const el=document.querySelector({J(sel)});const s={J(text)};"
              f"tl.to(o,{{n:s.length,duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{t:.3f});}})();")
    if clicks:
        k = 0
        while k * 0.12 < dur - 0.04:
            sfx("caption-mouse-down.wav", t + k * 0.12, 0.10); k += 1
POP_A = {"opacity": 0, "scale": 0.5, "y": 30}
POP_B = {"opacity": 1, "scale": 1, "y": 0, "duration": 0.32, "ease": "back.out(2)"}
def pop(sel, t, s=True, vol=0.26, ir=None):
    ft(sel, POP_A, POP_B, t, ir)
    if s: sfx("pop.mp3", t, vol)
def enter(sel, t, dy=40):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "power3.out"}, t)
def leave(cid, t):
    to(f"#{cid}", {"opacity": 0, "duration": 0.14, "ease": "power2.in"}, t - 0.14)
def tap(sel, t, vol=0.45):
    ft(sel, {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.6, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, vol)
def punch(sel, t, s=1.12, d=0.14):
    ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1, "ease": "power2.out"}, t, ir=False)
def esc(s): return html.escape(s)
TILE = '<img src="assets/logos/flowstone.png" class="fstile"/>'
DOTS = '<i></i><i></i><i></i>'
IC = "assets/icons/"

# ------------------------------------------------------------------ 1. hook: the accountant's WhatsApp chat (full, no face)
s, e = 0.0, MODES[0][2]
msgs = [("b1", "Îmi trimiți facturile din SPV?", "10:14", 0.0), ("b2", "?", "10:14", 0.5), ("b3", "Azi, te rog 🙏", "10:15", 1.0)]
bub = "".join(f'<div class="wb in{" q" if tx == "?" else ""}" id="{bid}"><span>{esc(tx)}</span><em>{hm}</em></div>' for bid, tx, hm, _ in msgs)
clip("hook", s, e,
     f'<div class="wawin fsedge abs" id="wawin"><div class="wah"><span class="back">‹</span><span class="cav">C</span>'
     f'<div class="wahn"><b>Contabila</b><i>online</i></div><span class="wacall">📞</span></div>'
     f'<div class="wab" id="wab"><div class="wdate">Astăzi</div>{bub}</div>'
     f'<div class="wain"><span class="waf">Mesaj</span><span class="wamic">🎤</span></div></div>'
     f'<div class="waic" id="waic"><img src="assets/logos/whatsapp.svg"/>'
     f'<span class="bdg" id="bdg"><span id="bd1">1</span><span id="bd2">2</span><span id="bd3">3</span></span>'
     f'<span class="bring" id="bring"></span></div>', 2)
ft("#wawin", {"scale": 0.96}, {"scale": 1, "duration": 0.5, "ease": "power2.out"}, 0.0, ir=False)
for k, (bid, tx, hm, t) in enumerate(msgs):
    a = {"opacity": 0.55, "scale": 0.9, "y": 16} if t == 0 else {"opacity": 0, "scale": 0.6, "y": 40}
    ft(f"#{bid}", {**a, "transformOrigin": "0% 100%"}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.26, "ease": "back.out(2)"}, t)
    sfx("pop.mp3", t + 0.01, 0.3)
    if k: st(f"#bd{k}", {"display": "none"}, t); st(f"#bd{k + 1}", {"display": "inline"}, t)
    ft("#bdg", {"scale": 1.0 if k else 0.75}, {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t, ir=(k == 0))
    if k: punch("#bdg", t, 1.25, 0.1)
T_RED = 2.0                                           # the badge hits 3 hard on „SPV?”
ft("#bdg", {"scale": 1}, {"scale": 1.55, "duration": 0.16, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T_RED, ir=False)
ft("#bring", {"opacity": 0.9, "scale": 0.6}, {"opacity": 0, "scale": 2.4, "duration": 0.5, "ease": "power2.out"}, T_RED, ir=False)
ft("#wawin", {"x": 0}, {"x": -10, "duration": 0.04, "yoyo": True, "repeat": 5, "ease": "none"}, T_RED, ir=False)
sfx("thud.wav", T_RED, 0.4)

# ------------------------------------------------------------------ 2. alarm 07:00 -> summary mail arrives (split)
s, e = MODES[1][1], MODES[1][2]
clip("alarm", s, e,
     f'<div class="alw" id="alw"><span class="arc" id="ar1"></span><span class="arc" id="ar2"></span>'
     f'<img src="{IC}alarm_clock.png" class="alc" id="alc"/></div>'
     f'<div class="atime" id="atime"><span class="aw">07:00</span><span class="ag fsg" id="ag">07:00</span></div>'
     f'<div class="mnot fsedge abs ui" id="mnot"><img src="{IC}incoming_envelope.png" class="mic"/>'
     f'<div class="mtx"><b>Rezumat facturi</b><p>12 facturi citite azi</p></div><i class="mtm">07:01</i><span class="mdot" id="mdot"></span></div>', 3)
enter("#alw", s, 30); enter("#atime", s + 0.05, 30)
sfx("whoosh-snap.mp3", s, 0.16)
t_r = T(14)
ft("#alc", {"rotation": -9}, {"rotation": 9, "duration": 0.06, "yoyo": True, "repeat": 11, "ease": "none"}, t_r, ir=False)
to("#alc", {"rotation": 0, "duration": 0.05}, t_r + 0.72)
for k, sel in enumerate(("#ar1", "#ar2")):
    ft(sel, {"opacity": 0.85, "scale": 0.7}, {"opacity": 0, "scale": 1.5, "duration": 0.42, "repeat": 1, "ease": "power2.out"}, t_r + k * 0.2, ir=False)
ft("#ag", {"opacity": 0}, {"opacity": 1, "duration": 0.18}, T(15) - 0.04)
punch("#atime", T(15) - 0.04, 1.08, 0.12)
sfx("ring.wav", t_r, 0.3)
ft("#mnot", {"opacity": 0, "y": -260, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.34, "ease": "back.out(1.6)"}, T(17))
sfx("whoosh-snap.mp3", T(17), 0.2)
to("#alw", {"opacity": 0.45, "duration": 0.25}, T(17)); to("#atime", {"opacity": 0.45, "duration": 0.25}, T(17))
punch("#mnot", T(19), 1.05, 0.12)
ft("#mdot", {"opacity": 0, "scale": 0.2}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(3)"}, T(19))
sfx("ding.wav", T(19), 0.3)

# ------------------------------------------------------------------ 3. split-flap counters 12 facturi / 40 s (full)
s, e = MODES[2][1], MODES[2][2]
def flap(tid, seq, t0, dt, x, y):
    spans = "".join(f'<span class="dg" id="{tid}d{k}" style="display:{"block" if k == 0 else "none"}">{v}</span>' for k, v in enumerate(seq))
    for k in range(1, len(seq)):
        tk = t0 + (k - 1) * dt
        st(f"#{tid}d{k - 1}", {"display": "none"}, tk); st(f"#{tid}d{k}", {"display": "block"}, tk)
        ft(f"#{tid}d{k}", {"scaleY": 0.12, "opacity": 0.4}, {"scaleY": 1, "opacity": 1, "duration": 0.06, "ease": "power2.out"}, tk)
        ft(f"#{tid} .flp", {"opacity": 0.75}, {"opacity": 0, "duration": 0.07}, tk, ir=False)
    return f'<div class="tile fsedge abs" id="{tid}" style="left:{x}px;top:{y}px">{spans}<i class="flp"></i><i class="hinge"></i></div>'
def steps(t0, t1, n): return t0, (t1 - t0) / max(1, n - 1)
n_top = 9; a0, dt0 = steps(T(22), T(25) + 0.02, n_top - 1)
n_bot = 7; b0, dt1 = steps(T(29), T(30) + 0.02, n_bot - 1)
tiles = (flap("f1", ["0", "7", "3", "9", "5", "8", "2", "6", "1"], a0, dt0, 258, 300)
         + flap("f2", ["0", "4", "8", "1", "6", "3", "9", "5", "2"], a0 + 0.03, dt0, 552, 300)
         + flap("f3", ["0", "6", "2", "9", "7", "1", "4"], b0, dt1, 258, 740)
         + flap("f4", ["0", "3", "8", "5", "2", "7", "0"], b0 + 0.03, dt1, 552, 740))
clip("flap", s, e,
     f'<span class="burst" id="bu1" style="top:455px"></span><span class="burst" id="bu2" style="top:895px"></span>{tiles}'
     f'<div class="flab" id="fl1" style="top:622px">facturi</div><div class="flab" id="fl2" style="top:1062px">secunde</div>', 4)
for sel, t in (("#f1", s), ("#f2", s + 0.04), ("#f3", s + 0.08), ("#f4", s + 0.12)):
    ft(sel, {"opacity": 0, "y": 40, "rotationX": -50}, {"opacity": 1, "y": 0, "rotationX": 0, "duration": 0.3, "ease": "power3.out"}, t)
sfx("whoosh-snap.mp3", s, 0.18)
ft(".flab", {"opacity": 0}, {"opacity": 0.45, "duration": 0.2}, s + 0.15)
for k in range(n_top - 1): sfx("caption-mouse-down.wav", a0 + k * dt0, 0.13)
for k in range(n_bot - 1): sfx("caption-mouse-down.wav", b0 + k * dt1, 0.13)
for tiles_, lab, bu, t in ((("#f1", "#f2"), "#fl1", "#bu1", T(25) + 0.04), (("#f3", "#f4"), "#fl2", "#bu2", T(30) + 0.04)):
    for sel in tiles_:
        ft(sel, {"scale": 1}, {"scale": 1.08, "duration": 0.12, "yoyo": True, "repeat": 1}, t, ir=False)
        ft(sel, {"boxShadow": "0 0 0 0 rgba(60,108,240,0)"}, {"boxShadow": "0 0 70px 8px rgba(60,108,240,0.55)", "duration": 0.3}, t, ir=False)
    ft(lab, {"opacity": 0.45, "scale": 0.9}, {"opacity": 1, "scale": 1, "duration": 0.24, "ease": "back.out(2.5)"}, t, ir=False)
    ft(bu, {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.3, "duration": 0.55, "ease": "power2.out"}, t, ir=False)
    sfx("thud.wav", t, 0.38)

# ------------------------------------------------------------------ 5. n8n workflow: 07:00 -> SPV (full)
s, e = MODES[4][1], T(49) - 0.05
P = [(190, 240), (500, 240), (810, 240), (345, 580), (655, 580)]          # node centres in canvas coords (two rows)
HB = 95
nodes = [("alarm_clock.png", "07:00", "trig"), ("classical_building.png", "SPV", ""), ("robot.png", "AI", ""),
         ("file_folder.png", "Foldere", ""), ("incoming_envelope.png", "Mail", "")]
PATHS = [f"M {P[0][0] + HB} 240 L {P[1][0] - HB} 240", f"M {P[1][0] + HB} 240 L {P[2][0] - HB} 240",
         f"M {P[2][0] + HB} 240 C 975 240 975 418 880 418 L 260 418 C 165 418 165 580 {P[3][0] - HB} 580",
         f"M {P[3][0] + HB} 580 L {P[4][0] - HB} 580"]
lines = "".join(f'<path d="{d}" class="nl"/>' for d in PATHS)
flows = "".join(f'<path d="{PATHS[k]}" class="nf" id="nf{k}" pathLength="1"/>' for k in range(2))
nh = "".join(f'<div class="nn" id="nn{k}" style="left:{x - HB}px;top:{y - HB}px"><div class="nb {cls}"><img src="{IC}{ic}"/>'
             f'<span class="nck" id="nc{k}">✓</span></div><i>{esc(lab)}</i></div>' for k, ((x, y), (ic, lab, cls)) in enumerate(zip(P, nodes)))
rc = "".join(f'<img src="{IC}receipt.png" class="rcp" id="rc{k}" style="left:{P[1][0] - 34}px;top:{P[1][1] - 34}px"/>' for k in range(3))
clip("n8n", s, e,
     f'<div class="n8 fsedge abs ui" id="n8"><div class="n8h"><img src="assets/logos/n8n.svg" class="n8l"/><b>Facturi SPV</b>'
     f'<span class="sep">·</span>{TILE.replace("fstile", "n8t")}<b>FlowStone</b>'
     f'<div class="tg"><span class="tl">Active</span><span class="sw"><i></i></span></div></div>'
     f'<div class="n8c"><svg class="n8s" viewBox="0 0 1000 764">{lines}{flows}</svg>{nh}{rc}'
     f'<span class="items" id="items" style="left:{(P[1][0] + P[2][0]) // 2 - 75}px;top:198px">12 items</span></div></div>', 5)
ft("#n8", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s + 0.02)
sfx("whoosh-snap.mp3", s + 0.02, 0.18)
def light(k, t, vol=0.2):
    ft(f"#nn{k} .nb", {"boxShadow": "0 0 0 2px rgba(255,255,255,0.12)"}, {"boxShadow": "0 0 0 4px #2ab27b,0 0 40px rgba(42,178,123,0.55)", "duration": 0.18}, t)
    ft(f"#nc{k}", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t + 0.04)
    punch(f"#nn{k} .nb", t, 1.1, 0.12)
    sfx("pop.mp3", t, vol)
light(0, T(40) - 0.04, 0.26)
ft("#nn0 img", {"rotation": -10}, {"rotation": 10, "duration": 0.06, "yoyo": True, "repeat": 5, "ease": "none"}, T(40) - 0.04, ir=False)
sfx("caption-mouse-down.wav", T(40) - 0.04, 0.4)
ft("#nf0", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": T(46) - T(43), "ease": "none"}, T(43))
sfx("whoosh-snap.mp3", T(43), 0.14)
light(1, T(46) - 0.02, 0.28)
for k in range(3):
    ft(f"#rc{k}", {"opacity": 0, "x": 0, "scale": 0.4}, {"opacity": 1, "x": 150, "scale": 1, "duration": 0.32, "ease": "power2.out"}, T(46) + 0.06 + k * 0.1)
    to(f"#rc{k}", {"opacity": 0, "duration": 0.12}, T(48) + 0.1 + k * 0.05)
    sfx("pop.mp3", T(46) + 0.06 + k * 0.1, 0.12)
ft("#nf1", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.3, "ease": "power1.out"}, T(48) - 0.05)
ft("#items", {"opacity": 0, "y": 20, "scale": 0.7}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(2.5)"}, T(48))
sfx("ding.wav", T(48), 0.25)
leave("n8n", e)

# ------------------------------------------------------------------ 6. AI reads the invoice, files fly into their folders (full)
s, e = T(49) - 0.05, snap(T(63) - 0.04)
fields = [("Furnizor", "Exemplu Energie SRL", "f_sup", True), ("Nr. factură", "EXM 004127", "f_nr", True),
          ("Total", "1.240,00 lei", "f_tot", True), ("Scadență", "24.10.2026", "f_due", False)]
fr = "".join(f'<div class="ivr" id="{fid}"><span>{esc(lab)}</span><b class="{"blr" if blur else ""}">{esc(val)}</b><i class="hl"></i></div>'
             for lab, val, fid, blur in fields)
paper = (f'<div class="inv" id="inv"><div class="ivh"><b>FACTURĂ</b><span class="efac">e-Factura</span></div>{fr}'
         f'<div class="scan" id="scan"></div></div>')
FOLD = [(300, "Contabilitate", 3, "fdA"), (780, "Achiziții", 2, "fdB")]
fold = "".join(f'<div class="fold" id="{fid}" style="left:{x - 150}px"><img src="{IC}file_folder.png" class="fc"/>'
               f'<img src="{IC}open_file_folder.png" class="fo"/><b>{esc(lab)}</b>'
               f'<span class="fbd">{"".join(f"<i id={fid}n{k}>{k}</i>" for k in range(n + 1))}</span></div>' for x, lab, n, fid in FOLD)
minis = "".join(f'<span class="mini" id="mi{k}"><i></i><i></i><i></i></span>' for k in range(5))
clip("scanf", s, e,
     f'<div class="ivstk" id="ivstk"><span class="sp2 s1" id="sp1"></span><span class="sp2 s2" id="sp2"></span>{paper}'
     f'<div class="aib" id="aib"><img src="{IC}robot.png"/></div></div>{minis}{fold}', 6)
ft("#ivstk", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "power3.out"}, s)
pop("#aib", T(49), vol=0.3)
ft("#scan", {"top": 70, "opacity": 1}, {"top": 450, "opacity": 1, "duration": T(52) - T(50) + 0.15, "ease": "none"}, T(50))
to("#scan", {"opacity": 0, "duration": 0.12}, T(52) + 0.15)
sfx("whoosh-snap.mp3", T(50), 0.16)
for k, (_, _, fid, _) in enumerate(fields):
    tk = T(50) + (T(52) + 0.15 - T(50)) * (0.12 + 0.24 * k)
    ft(f"#{fid} .hl", {"opacity": 0, "scaleX": 0.3}, {"opacity": 1, "scaleX": 1, "duration": 0.18, "ease": "power2.out"}, tk)
    sfx("caption-mouse-down.wav", tk, 0.14)
ft("#sp1", {"rotation": -4}, {"rotation": -11, "x": -40, "duration": 0.3, "ease": "power2.out"}, T(51), ir=False)
ft("#sp2", {"rotation": 4}, {"rotation": 11, "x": 40, "duration": 0.3, "ease": "power2.out"}, T(51), ir=False)
to("#ivstk", {"y": -40, "scale": 0.78, "duration": 0.32, "ease": "power3.inOut"}, T(55) - 0.05)
for k, (x, lab, n, fid) in enumerate(FOLD):
    pop(f"#{fid}", T(55) + 0.04 + k * 0.1, vol=0.22)
for k, (x, lab, n, fid) in enumerate(FOLD):
    t0 = T(59) if k == 0 else T(62)
    st(f"#{fid} .fc", {"display": "none"}, t0); st(f"#{fid} .fo", {"display": "block"}, t0)
    for j in range(n):
        mi = j if k == 0 else 3 + j
        tj = t0 + j * 0.13
        ft(f"#mi{mi}", {"opacity": 1, "x": 0, "y": 0, "scale": 1, "rotation": 0},
           {"opacity": 1, "x": x - 540, "y": 470, "scale": 0.45, "rotation": -8 if k == 0 else 8, "duration": 0.34, "ease": "power2.in"},tj, ir=False)
        st(f"#mi{mi}", {"opacity": 0}, tj + 0.34)
        st(f"#{fid}n{j}", {"display": "none"}, tj + 0.34); st(f"#{fid}n{j + 1}", {"display": "inline"}, tj + 0.34)
        if j == 0: ft(f"#{fid} .fbd", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "back.out(3)"}, tj + 0.34)
        else: punch(f"#{fid} .fbd", tj + 0.34, 1.35, 0.1)
        sfx("pop.mp3", tj + 0.34, 0.24)
    ft(f"#{fid}", {"boxShadow": "0 0 0 0 rgba(60,108,240,0)"}, {"boxShadow": "0 0 60px 6px rgba(60,108,240,0.45)", "duration": 0.25, "yoyo": True, "repeat": 1}, t0 + 0.34 + (n - 1) * 0.13, ir=False)
    sfx("whoosh-snap.mp3", t0, 0.14)
leave("scanf", e)

# ------------------------------------------------------------------ 7. the summary mail: what to pay and by when (full)
s, e = snap(T(63) - 0.04), MODES[4][2]
rows = [("Exemplu Energie SRL", "1.240,00 lei", "20 oct"), ("Soft Cloud SRL", "349,00 lei", "24 oct"),
        ("Curier Rapid SRL", "186,50 lei", "28 oct"), ("Chirie birou", "2.500,00 lei", "31 oct")]
tr = "".join(f'<div class="mr" id="mr{k}"><span class="blr">{esc(a)}</span><b class="amt"><em class="blr">{esc(b)}</em></b>'
             f'<i class="due" id="du{k}">{esc(c)}</i></div>' for k, (a, b, c) in enumerate(rows))
clip("mail", s, e,
     f'<div class="mwin fsedge abs ui" id="mwin"><div class="mbar">{DOTS}<span class="murl">Inbox</span></div>'
     f'<div class="mhd"><span class="mav"><img src="{IC}robot.png"/></span><div><b>Sistem facturi</b><i>către mine · 07:01</i></div></div>'
     f'<div class="msub">Rezumat facturi · azi</div><div class="mtxt">Ai 4 facturi de plată:</div>'
     f'<div class="mth"><span>Furnizor</span><b>Sumă</b><i>Scadență</i></div>{tr}'
     f'<div class="mtot"><span>Total de plată</span><b><em class="blr">4.275,50 lei</em></b></div></div>', 7)
ft("#mwin", {"opacity": 0, "y": 70, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, s + 0.02)
sfx("whoosh-snap.mp3", s + 0.02, 0.2)
for k in range(4):
    ft(f"#mr{k}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.22, "ease": "power2.out"}, T(66) + k * 0.09)
    sfx("caption-mouse-down.wav", T(66) + k * 0.09, 0.12)
ft(".mtot", {"opacity": 0}, {"opacity": 1, "duration": 0.2}, T(66) + 0.4)
ft(".amt", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.35, "ease": "power2.out", "stagger": 0.06}, T(71) - 0.03)
sfx("whoosh-snap.mp3", T(71) - 0.03, 0.14)
for k in range(4):
    tk = T(73) + k * 0.09
    ft(f"#du{k}", {"scale": 1, "color": "#c9d2e3"}, {"scale": 1.12, "color": "#ffffff", "duration": 0.14, "yoyo": True, "repeat": 1}, tk, ir=False)
    ft(f"#du{k}", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.2, "ease": "power2.out"}, tk)
    sfx("caption-mouse-down.wav", tk, 0.16)
sfx("ding.wav", T(74), 0.22)

# ------------------------------------------------------------------ 8. the accountant has everything, I have my coffee (split)
s, e = MODES[5][1], MODES[5][2]
clip("calm", s, e,
     f'<div class="wa2 fsedge abs ui" id="wa2"><div class="wah sm"><span class="back">‹</span><span class="cav">C</span>'
     f'<div class="wahn"><b>Contabila</b><i>online</i></div></div>'
     f'<div class="wab2"><div class="wb in old"><span>Azi, te rog 🙏</span><em>10:15</em></div>'
     f'<div class="wb in" id="thx"><span>Mersi, le-am primit! 🙌</span><em>07:03</em></div></div></div>'
     f'<div class="desk" id="desk"><img src="{IC}man_technologist.png" class="dman" id="dman"/>'
     f'<div class="cup" id="cup"><i class="stm" id="sm0"></i><i class="stm" id="sm1"></i><i class="stm" id="sm2"></i>'
     f'<img src="{IC}hot_beverage.png"/></div></div>', 8)
ft("#wa2", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, s)
ft("#thx", {"opacity": 0, "scale": 0.6, "y": 40, "transformOrigin": "0% 100%"}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.3, "ease": "back.out(2)"}, T(76) - 0.04)
sfx("pop.mp3", T(76) - 0.04, 0.3); sfx("ding.wav", T(76) + 0.1, 0.22)
to("#wa2", {"scale": 0.7, "x": -20, "duration": 0.36, "ease": "power3.inOut"}, T(79) - 0.1)
ft("#desk", {"opacity": 0, "x": 120}, {"opacity": 1, "x": 0, "duration": 0.32, "ease": "power3.out"}, T(80) - 0.05)
sfx("whoosh-snap.mp3", T(80) - 0.05, 0.16)
pop("#cup", T(83) - 0.02, vol=0.3)
for k in range(3):
    t0 = T(83) + 0.15 + k * 0.28
    ft(f"#sm{k}", {"opacity": 0, "y": 0, "scaleY": 0.6}, {"opacity": 0.75, "y": -40, "scaleY": 1, "duration": 0.45, "ease": "sine.out"}, t0)
    to(f"#sm{k}", {"opacity": 0, "y": -90, "duration": 0.5, "ease": "sine.in"}, t0 + 0.45)
    ft(f"#sm{k}", {"opacity": 0, "y": 0, "scaleY": 0.6}, {"opacity": 0.7, "y": -40, "scaleY": 1, "duration": 0.45, "ease": "sine.out"}, t0 + 0.95, ir=False)
    to(f"#sm{k}", {"opacity": 0, "y": -90, "duration": 0.5, "ease": "sine.in"}, t0 + 1.4)
ft("#dman", {"rotation": 0}, {"rotation": -4, "duration": 0.5, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, T(84), ir=False)

# ------------------------------------------------------------------ 10. CTA: mini system -> IG comments typing SPV -> DM (full)
s, e = MODES[7][1], TOTAL
mini = "".join(f'<span class="mn" id="mn{k}"><img src="{IC}{ic}"/></span>' + (f'<i class="ml" id="ml{k}"></i>' if k < 4 else "")
               for k, (ic, _, _) in enumerate(nodes))
DM = "Salut! 👋 Ca să-ți spun cum ar arăta sistemul în firma ta, spune-mi…"
clip("cta", s, e,
     f'<div class="msys" id="msys">{mini}</div><i class="mdrop" id="mdrop"></i>'
     f'<div class="firm" id="firm"><img src="{IC}office_building.png"/><b>Firma ta</b></div>'
     f'<div class="dmn ui" id="dmn">{TILE}<div><b>flowstoneagy</b><p>{esc(DM)}</p></div><i>acum</i></div>'
     f'<div class="igs ui" id="igs"><div class="igbar"></div><div class="igt">Comentarii</div>'
     f'<div class="igc new" id="ign"><span class="av g1 sm">T</span><div><b>tu</b><p>SPV</p></div><i>♡</i></div>'
     f'<div class="igold" id="igold"><div class="igc"><span class="av g0 sm">A</span><div><b>andrei.firma</b><p>Exact asta îmi trebuia 🔥</p></div><i>♡</i></div>'
     f'<div class="igc"><span class="av g2 sm">M</span><div><b>maria.contabil</b><p>Merge și pentru PFA?</p></div><i>♡</i></div></div>'
     f'<div class="igin"><span class="av g1 sm">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span>'
     f'<span id="igtx" class="on"></span><span class="cur" id="igcur">▍</span></div>'
     f'<b class="post" id="post">Postează</b><span class="rip" id="rp4"></span></div></div>', 9)
ft("#msys", {"opacity": 0, "y": 40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, s + 0.04)
sfx("whoosh-snap.mp3", s + 0.04, 0.18)
for k in range(5):
    tk = T(98) - 0.1 + k * 0.1
    ft(f"#mn{k}", {"boxShadow": "0 0 0 2px rgba(255,255,255,0.14)"}, {"boxShadow": "0 0 0 4px #5ED3E6,0 0 34px rgba(60,108,240,0.6)", "duration": 0.16}, tk)
    if k < 4: ft(f"#ml{k}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.1, "ease": "none"}, tk + 0.04)
    sfx("pop.mp3", tk, 0.14)
ft("#mdrop", {"scaleY": 0}, {"scaleY": 1, "duration": 0.18, "ease": "none"}, T(102) - 0.2)
pop("#firm", T(102) - 0.04, vol=0.3)
to("#firm", {"opacity": 0, "scale": 0.8, "duration": 0.16}, T(104) - 0.16); to("#mdrop", {"opacity": 0, "duration": 0.16}, T(104) - 0.16)
to("#msys", {"y": -270, "scale": 0.82, "duration": 0.36, "ease": "power3.inOut"}, T(104) - 0.14)
ft("#igs", {"y": 1450}, {"y": 0, "duration": 0.38, "ease": "power3.out"}, T(104) - 0.12)
sfx("whoosh-snap.mp3", T(104) - 0.12, 0.22)
st("#igph", {"display": "none"}, T(105) - 0.06)
typewrite("#igtx", "SPV", T(105) - 0.05, 0.3)
ft("#post", {"opacity": 0.4}, {"opacity": 1, "duration": 0.12}, T(105) + 0.26)
tap("#rp4", T(107) - 0.02)
ft("#ign", {"opacity": 0, "x": -50, "scale": 0.9}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(107) + 0.08)
st("#igtx", {"display": "none"}, T(107) + 0.1); st("#igph", {"display": "inline"}, T(107) + 0.1)
ft("#igold", {"y": -114}, {"y": 0, "duration": 0.3, "ease": "power3.out"}, T(107) + 0.08)
sfx("ding.wav", T(107) + 0.08, 0.32)
to("#msys", {"opacity": 0, "y": -300, "duration": 0.16}, T(110) - 0.12)
ft("#dmn", {"opacity": 0, "y": -140}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "back.out(1.6)"}, T(110) - 0.04)
sfx("ding.wav", T(110) - 0.04, 0.35)
punch("#dmn", T(112), 1.04, 0.14)

# mode-change whooshes (full <-> split slides)
for k in range(1, len(MODES)):
    if {MODES[k - 1][0], MODES[k][0]} == {"full", "split"}: sfx("whoosh-snap.mp3", MODES[k][1], 0.14)

# ------------------------------------------------------------------ background layer
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 60) % 1800}px;width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px;opacity:{0.12 + 0.2 * ((k * 7) % 5) / 5:.2f}"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{160 + k * 420}px"></span>' for k in range(4))
bg = ['tl.to("#glow",{x:120,y:60,scale:1.15,duration:6,yoyo:true,repeat:9,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:10},0);']
for k in range(NP):
    du = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{120 + (k % 4) * 60},duration:{du},ease:"none",repeat:{int(TOTAL / du) + 1}}},0);')
    bg.append(f'tl.to("#pt{k}",{{opacity:0,duration:{du},yoyo:true,repeat:{int(TOTAL / du) + 1},ease:"sine.inOut"}},0);')
for k in range(4):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:9}},{k * 1.5});')

CSS = """
@font-face{font-family:"Montserrat";src:url("assets/fonts/Montserrat-VariableFont_wght.ttf") format("truetype");font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0B0F17;font-family:"Montserrat",sans-serif;color:#fff}
#root{position:relative;width:1080px;height:1920px}
#bgz{position:absolute;inset:0;overflow:hidden}
#grid{position:absolute;inset:-40px;background-size:110px 110px}
#glow{position:absolute;top:260px;left:280px;width:560px;height:560px;border-radius:50%;filter:blur(24px)}
.pt{position:absolute;border-radius:50%;background:%A%;box-shadow:0 0 12px %A%}
.stk{position:absolute;left:0;width:520px;height:2px;opacity:0.3}
.beat{position:absolute;inset:0}
.ui,.ui *{font-family:-apple-system,"SF Pro Text","Helvetica Neue",system-ui,sans-serif}
.cur{color:%A%;animation:blink 1s steps(1) infinite;font-weight:300}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:64px;height:64px;font-size:30px;flex:none}
.av.g0{background:linear-gradient(135deg,#19E4F8,#3C6CF0)}.av.g1{background:linear-gradient(135deg,#3C6CF0,#8828DE)}.av.g2{background:linear-gradient(135deg,#ff8a5c,#ff5470)}
.av.sm{width:58px;height:58px;font-size:24px}
.blr{filter:blur(9px);opacity:0.9}
.mbar{height:56px;display:flex;align-items:center;gap:12px;padding:0 22px;flex:none}
.mbar i{width:16px;height:16px;border-radius:50%;background:#ff5f57;flex:none}
.mbar i:nth-child(2){background:#febc2e}.mbar i:nth-child(3){background:#28c840}
/* 1. WhatsApp hook */
.wawin{position:absolute;left:70px;right:70px;top:320px;height:870px;border-radius:40px;background:#0b141a;overflow:hidden;box-shadow:0 40px 100px rgba(0,0,0,0.55),0 0 90px rgba(60,108,240,0.18)}
.wah{height:130px;background:#1f2c33;display:flex;align-items:center;gap:20px;padding:0 30px}
.wah .back{font-size:70px;color:#e9edef;font-weight:300;margin-top:-10px}
.cav{width:84px;height:84px;border-radius:50%;background:linear-gradient(135deg,#ff8a5c,#ff5470);display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800;color:#fff;flex:none}
.wahn b{display:block;font-size:40px;color:#e9edef}.wahn i{font-style:normal;font-size:26px;color:#8696a0}
.wacall{margin-left:auto;font-size:40px;filter:grayscale(1) brightness(1.6)}
.wab{padding:26px 34px;display:flex;flex-direction:column;gap:16px}
.wdate{align-self:center;background:#182229;color:#8696a0;font-size:26px;border-radius:12px;padding:8px 18px;font-weight:600}
.wb{position:relative;align-self:flex-start;max-width:86%;background:#1f2c33;border-radius:8px 30px 30px 30px;padding:20px 28px 40px;font-size:50px;line-height:1.28;color:#e9edef;font-weight:500}
.wb.q{padding-right:110px}
.wb em{position:absolute;right:22px;bottom:10px;font-style:normal;font-size:24px;color:#8696a0}
.wain{position:absolute;left:24px;right:24px;bottom:24px;height:96px;border-radius:48px;background:#1f2c33;display:flex;align-items:center;padding:0 34px}
.waf{font-size:34px;color:#8696a0}.wamic{margin-left:auto;font-size:36px;filter:grayscale(1) brightness(1.5)}
.waic{position:absolute;left:44px;top:236px;width:150px;height:150px;border-radius:36px;background:#25D366;padding:24px;box-shadow:0 20px 50px rgba(0,0,0,0.5),0 0 0 6px #0B0F17;z-index:5}
.waic img{width:100%;height:100%;filter:brightness(0) invert(1)}
.bdg{position:absolute;right:-26px;top:-26px;min-width:76px;height:76px;border-radius:38px;background:#ff3b30;color:#fff;font-size:46px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 6px #0B0F17,0 0 40px rgba(255,59,48,0.6);font-family:"Montserrat",sans-serif}
#bd2,#bd3{display:none}
.bring{position:absolute;right:-40px;top:-40px;width:104px;height:104px;border-radius:50%;border:6px solid #ff3b30;opacity:0}
/* 2. alarm + mail notification */
.alw{position:absolute;left:96px;top:300px;width:250px;height:250px}
.alc{position:absolute;inset:0;width:250px;height:250px;transform-origin:50% 60%}
.arc{position:absolute;left:-30px;top:-30px;width:310px;height:310px;border-radius:50%;border:5px solid %A%;opacity:0}
.atime{position:absolute;left:380px;top:300px;height:250px;display:flex;align-items:center;font-size:200px;font-weight:900;letter-spacing:-4px;line-height:1}
.atime .ag{position:absolute;left:0;top:0;height:250px;display:flex;align-items:center;opacity:0}
.mnot{position:absolute;left:60px;right:60px;top:590px;height:180px;border-radius:36px;background:rgba(30,37,54,0.96);display:flex;align-items:center;gap:26px;padding:0 34px;box-shadow:0 30px 70px rgba(0,0,0,0.5)}
.mic{width:110px;height:110px;flex:none}
.mtx b{display:block;font-size:44px;font-weight:800;color:#fff}.mtx p{font-size:36px;color:#c9d2e3;margin-top:6px;font-weight:600}
.mtm{margin-left:auto;align-self:flex-start;margin-top:34px;font-style:normal;font-size:28px;color:#8b93a3}
.mdot{position:absolute;right:38px;bottom:40px;width:28px;height:28px;border-radius:50%;background:%GRAD%;box-shadow:0 0 20px rgba(60,108,240,0.8);opacity:0}
/* 3. split-flap */
.tile{position:absolute;width:270px;height:310px;border-radius:30px;background:linear-gradient(180deg,#1d2537 0%,#171e2d 50%,#111723 50%,#0e1420 100%);overflow:hidden;perspective:600px;box-shadow:0 30px 60px rgba(0,0,0,0.45)}
.dg{position:absolute;inset:0;text-align:center;font-size:262px;font-weight:900;line-height:310px;color:#fff;letter-spacing:-6px}
.flp{position:absolute;left:0;right:0;top:0;height:50%;background:#0b0f17;opacity:0}
.hinge{position:absolute;left:0;right:0;top:calc(50% - 3px);height:6px;background:#0b0f17;box-shadow:0 1px 0 rgba(255,255,255,0.06)}
.flab{position:absolute;left:0;right:0;text-align:center;font-size:66px;font-weight:900;opacity:0}
.burst{position:absolute;left:340px;width:400px;height:400px;margin-top:-200px;border-radius:50%;border:8px solid %A%;opacity:0;box-shadow:0 0 60px rgba(60,108,240,0.6)}
/* 5. n8n */
.n8{position:absolute;left:40px;right:40px;top:320px;height:850px;border-radius:30px;background:#232428;background-image:radial-gradient(rgba(255,255,255,0.09) 1.5px,transparent 1.5px);background-size:26px 26px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,0.5)}
.n8h{height:86px;background:#2e2f34;display:flex;align-items:center;gap:14px;padding:0 26px;font-size:30px}
.n8l{width:60px;height:32px;object-fit:contain}.n8t{width:44px;height:44px;border-radius:10px}.sep{color:#7d818a}
.tg{margin-left:auto;display:flex;align-items:center;gap:12px}.tl{font-size:26px;font-weight:700;color:#2ab27b}
.sw{position:relative;width:92px;height:46px;border-radius:23px;background:#2ab27b}.sw i{position:absolute;left:50px;top:4px;width:38px;height:38px;border-radius:50%;background:#fff}
.n8c{position:absolute;left:0;right:0;top:86px;bottom:0}
.n8s{position:absolute;left:0;top:0;width:1000px;height:764px}
.nl{stroke:#5a5f6a;stroke-width:6;fill:none}
.nf{stroke:#2ab27b;stroke-width:7;fill:none;stroke-dasharray:1;stroke-dashoffset:1}
.nn{position:absolute;width:190px;display:flex;flex-direction:column;align-items:center;gap:14px}
.nb{position:relative;width:190px;height:190px;border-radius:32px;background:#313338;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px rgba(255,255,255,0.12)}
.nb.trig{border-radius:95px 32px 32px 95px}
.nb img{width:112px;height:112px;object-fit:contain}
.nck{position:absolute;right:-16px;top:-16px;width:56px;height:56px;border-radius:50%;background:#2ab27b;font-size:34px;font-weight:900;display:flex;align-items:center;justify-content:center;opacity:0}
.nn i{font-style:normal;font-size:38px;font-weight:700;color:#dfe3ea;white-space:nowrap}
.rcp{position:absolute;width:68px;height:68px;opacity:0}
.items{position:absolute;width:150px;text-align:center;font-size:25px;font-weight:700;color:#2ab27b;opacity:0;white-space:nowrap}
/* 6. invoice + folders */
.ivstk{position:absolute;left:270px;top:330px;width:540px;height:470px;transform-origin:50% 0}
.sp2{position:absolute;inset:0;border-radius:22px;background:#d9dde6}
.sp2.s1{transform:rotate(-4deg)}.sp2.s2{transform:rotate(4deg);background:#c9ced9}
.inv{position:absolute;inset:0;border-radius:22px;background:#f6f7fb;padding:34px 38px;color:#141a28;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,0.5)}
.ivh{display:flex;align-items:center;justify-content:space-between;margin-bottom:22px}.ivh b{font-size:46px;font-weight:900;letter-spacing:1px}
.efac{background:#1a56db;color:#fff;font-size:22px;font-weight:800;border-radius:10px;padding:6px 14px}
.ivr{position:relative;display:flex;flex-direction:column;gap:4px;padding:10px 14px;margin-bottom:6px;border-radius:12px}
.ivr span{font-size:22px;font-weight:700;color:#6b7385}.ivr b{font-size:32px;font-weight:800;color:#141a28}
.hl{position:absolute;inset:0;border-radius:12px;border:4px solid #3C6CF0;background:rgba(60,108,240,0.08);opacity:0;transform-origin:0 50%}
.scan{position:absolute;left:0;right:0;top:70px;height:6px;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);box-shadow:0 0 30px 8px rgba(60,108,240,0.55);opacity:0}
.aib{position:absolute;right:-50px;top:-50px;width:130px;height:130px;border-radius:50%;background:#111724;padding:20px;box-shadow:0 0 0 5px #3C6CF0,0 0 50px rgba(60,108,240,0.7)}
.aib img{width:100%;height:100%}
.fold{position:absolute;top:800px;width:300px;height:330px;border-radius:32px;display:flex;flex-direction:column;align-items:center;gap:6px;padding-top:6px;opacity:0}
.fold img{width:230px;height:230px}.fold .fo{display:none}
.fold b{font-size:44px;font-weight:900;white-space:nowrap}
.fbd{position:absolute;right:20px;top:18px;opacity:0;width:74px;height:74px;border-radius:50%;background:%GRAD%;display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900;box-shadow:0 0 0 5px #0B0F17}
.fbd i{font-style:normal;display:none}.fbd i:first-child{display:inline}
.mini{position:absolute;left:480px;top:470px;width:120px;height:150px;border-radius:12px;background:#f6f7fb;padding:18px 14px;display:flex;flex-direction:column;gap:12px;opacity:0;box-shadow:0 12px 30px rgba(0,0,0,0.45)}
.mini i{display:block;height:12px;border-radius:6px;background:#b9c0cf}.mini i:first-child{width:70%;background:#141a28}
/* 7. summary mail */
.mwin{position:absolute;left:50px;right:50px;top:310px;height:840px;border-radius:32px;background:#151b28;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,0.5)}
.mbar{background:#1d2535}.murl{margin-left:16px;font-size:26px;color:#aeb8cc;font-weight:700}
.mhd{display:flex;align-items:center;gap:20px;padding:26px 36px 0}
.mav{width:76px;height:76px;border-radius:50%;background:#26304a;padding:12px;flex:none}.mav img{width:100%;height:100%}
.mhd b{display:block;font-size:32px;font-weight:800}.mhd i{font-style:normal;font-size:24px;color:#8b93a3}
.msub{padding:22px 36px 0;font-size:46px;font-weight:800;line-height:1.2}
.mtxt{padding:14px 36px 18px;font-size:32px;color:#c9d2e3;font-weight:600}
.mth,.mr,.mtot{display:flex;align-items:center;gap:18px;margin:0 28px;padding:0 18px}
.mth{height:52px;font-size:24px;font-weight:700;color:#8b93a3;border-bottom:2px solid #2a3348}
.mth span,.mr span,.mtot span{flex:1}.mth b,.mr b,.mtot b{width:250px;text-align:right}.mth i,.mr i{width:170px;text-align:center;font-style:normal}
.mr{height:96px;border-bottom:2px solid #222b3e;font-size:32px;font-weight:700}
.mr span{color:#e3e8f2}.mr b{font-weight:800;border-radius:10px;padding:6px 8px;background:linear-gradient(90deg,rgba(25,228,248,0.4),rgba(136,40,222,0.4)) no-repeat;background-size:0% 100%}
.mr b em,.mtot b em{font-style:normal;display:inline-block}
.due{display:inline-block;border-radius:30px;padding:8px 0;font-weight:800;color:#c9d2e3;background:%GRAD% no-repeat;background-size:0% 100%}
.mtot{height:100px;font-size:34px;font-weight:900}
/* 8. calm: chat + coffee */
.wa2{position:absolute;left:60px;right:60px;top:300px;height:480px;border-radius:36px;background:#0b141a;overflow:hidden;transform-origin:0% 50%;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.wah.sm{height:110px}
.wab2{padding:26px 30px;display:flex;flex-direction:column;gap:18px}
.wb.old{opacity:0.5;font-size:40px}
#thx{font-size:50px}
.desk{position:absolute;left:700px;top:300px;width:360px;height:480px}
.dman{position:absolute;left:0;top:40px;width:290px;height:290px;transform-origin:50% 100%}
.cup{position:absolute;left:150px;top:300px;width:170px;height:170px}
.cup img{position:absolute;left:0;bottom:0;width:170px;height:170px}
.stm{position:absolute;bottom:130px;width:14px;height:70px;border-radius:7px;background:linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.75));opacity:0}
#sm0{left:44px}#sm1{left:76px}#sm2{left:108px}
/* 10. CTA */
.msys{position:absolute;left:0;right:0;top:600px;display:flex;align-items:center;justify-content:center}
.mn{width:150px;height:150px;border-radius:32px;background:#1b2232;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px rgba(255,255,255,0.14)}
.mn img{width:92px;height:92px}
.mdrop{position:absolute;left:537px;top:750px;width:6px;height:110px;background:linear-gradient(180deg,#19E4F8,#8828DE);transform-origin:50% 0;transform:scaleY(0)}
.firm{position:absolute;left:390px;top:860px;width:300px;display:flex;flex-direction:column;align-items:center;gap:8px;opacity:0}
.firm img{width:170px;height:170px}.firm b{font-size:50px;font-weight:900}
.ml{display:block;width:40px;height:6px;background:linear-gradient(90deg,#19E4F8,#8828DE);transform-origin:0 50%;transform:scaleX(0)}
.dmn{position:absolute;left:70px;right:70px;top:300px;min-height:190px;border-radius:36px;background:rgba(38,38,38,0.97);display:flex;align-items:center;gap:24px;padding:24px 30px;opacity:0;box-shadow:0 30px 70px rgba(0,0,0,0.5),0 0 60px rgba(60,108,240,0.25)}
.dmn .fstile{width:96px;height:96px;flex:none}
.dmn b{font-size:32px;color:#fff}.dmn p{font-size:31px;color:#e8e8e8;line-height:1.3;margin-top:6px}
.dmn>i{align-self:flex-start;font-style:normal;font-size:24px;color:#a8a8a8;white-space:nowrap}
.igs{position:absolute;left:70px;right:70px;top:540px;height:600px;border-radius:44px 44px 0 0;background:#262626;padding:16px 36px;overflow:hidden}
.igbar{width:90px;height:8px;border-radius:4px;background:#5a5a5a;margin:0 auto 14px}
.igt{text-align:center;font-size:34px;font-weight:800;padding-bottom:18px;border-bottom:1px solid #3a3a3a;margin-bottom:22px}
.igc{display:flex;align-items:center;gap:18px;margin-bottom:18px;height:96px;overflow:hidden}
.igc b{font-size:26px;color:#f5f5f5}.igc p{font-size:34px;color:#f5f5f5;margin-top:2px}.igc>i{margin-left:auto;font-style:normal;font-size:32px;color:#a8a8a8}
.igc.new p{font-weight:900;font-size:40px;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent}
.igin{position:absolute;left:24px;right:24px;bottom:34px;display:flex;align-items:center;gap:16px}
.igf{flex:1;border:2px solid #4a4a4a;border-radius:40px;padding:18px 26px;font-size:32px}
.igf .ph{color:#8e8e8e}.igf .on{color:#fff;font-weight:900}
.post{font-size:30px;color:#0095f6;opacity:0.4}.igin .rip{right:-20px;top:-30px}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD, "%CARD%": CARD}.items():
    CSS = CSS.replace(k, v)
body = "".join(c for c in clips if c)
HTML = f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
{FS_CSS}
html,body{{background:#0B0F17 !important}}
#bgz{{background:radial-gradient(640px 520px at 8% 12%,rgba(25,228,248,0.18),transparent 70%),radial-gradient(700px 600px at 96% 70%,rgba(136,40,222,0.20),transparent 70%),#0B0F17}}
.bdg,.dg,.flab,.atime,.fbd,.fold b,.firm b{{font-family:"Montserrat",sans-serif !important}}
</style></head><body>{SVG_DEFS}
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bgz" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="0"><div id="grid"></div><div id="glow"></div>{streaks}{parts}</div>
  {body}
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(bg)}
{chr(10).join(js)}
window.__timelines["main"]=tl;</script></body></html>'''
open("index.html", "w").write(HTML)
json.dump(sorted(cues, key=lambda c: c["t"]), open("../edit/sfx_cues.json", "w"), indent=0)
print(f"{len([c for c in clips if c])} clips, {len(cues)} sfx cues, total {TOTAL}")
print("modes", MODES)
