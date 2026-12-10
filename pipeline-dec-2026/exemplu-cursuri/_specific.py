from pathlib import Path
HEAD = r'''"""DRAFT 1 · CURSURI (8 dec): „Firma care face Claude dă cursurile gratis”. Stilul din 2 dec: tu întreg, fundalul real, cardurile deasupra
capului, fără decupaj și fără stratul cu mâinile. Cifrele sunt de pe academy.claude.com/courses (8 dec); capturile sunt reale.
Intrări: ../edit/cut.json, ../edit/edl.json, assets/cut.mp4, assets/img/*.   Rulare: python3 _build.py && python3 gen.py"""
import json, re, html, sys
from pathlib import Path
sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-white/scripts")
from fs_theme_white import FS_CSS, SVG_DEFS
C = Path(__file__).resolve().parent
P = C.parent
CUT = json.loads((P / "edit/cut.json").read_text())
W_ = CUT["words"]
DUR = CUT["duration"]
T = [w["start"] for w in W_]
EXPECT = {5: "AI?", 9: "Claude", 13: "gratuite", 17: "20", 20: "Dar", 33: "Se", 36: "Academy", 45: "Anthropic.", 46: "Fiecare", 49: "lecții",
          52: "test", 55: "insignă", 58: "Primul", 61: "101.", 65: "jumătate", 72: "Al", 76: "Cowork.", 83: "fișierele", 85: "Dar",
          88: "faza?", 89: "Că", 91: "treilea", 96: "firmele", 98: "Se", 101: "Fluency", 105: "8", 107: "Te", 111: "dai", 116: "ceri",
          119: "verifici", 122: "Singura", 128: "engleză.", 132: "Claude.", 135: "Tu", 137: "plătit", 144: "Scrie", 145: "CURSURI", 152: "gratuite."}
for i, t in EXPECT.items():
    assert W_[i]["word"] == t, f"ancora {i}: aștept {t!r}, am {W_[i]['word']!r}"
SHOW = {}
def m0(i): return round(T[i] - 0.04, 3)
MODES = [("face", 0.0, m0(20)), ("face", m0(20), m0(33)), ("behind", m0(33), m0(85)), ("face", m0(85), m0(89)),
         ("behind", m0(89), m0(135)), ("face", m0(135), m0(144)), ("behind", m0(144), DUR)]
def mode_at(t):
    for m, a, b in MODES:
        if a <= t < b: return m
    return MODES[-1][0]
EDL = json.loads((P / "edit/edl.json").read_text())
BOUNDS, acc = [], 0.0
for a, b in EDL[:-1]:
    acc += b - a; BOUNDS.append(round(acc, 3))
MSTARTS = [a for _, a, _ in MODES[1:]]
JUMPS = [j for j in BOUNDS if all(abs(j - s) > 0.35 for s in MSTARTS)]
HOOK_END = MODES[0][2]
HOOK_Y = 0
BEH_Y = 0
GR = {
    "lime": "linear-gradient(100deg,#F4FF4A 0%,#C6FF3A 50%,#7CF04A 100%)",
    "fs": "linear-gradient(110deg,#19E4F8 0%,#3C6CF0 52%,#B04BFF 100%)",
    "claude": "linear-gradient(100deg,#F6B394 0%,#E08A64 45%,#D97757 100%)",
    "amber": "linear-gradient(100deg,#FFE27A 0%,#FFB020 55%,#FF8A00 100%)",
}
GLOW = {"lime": "200,255,60", "fs": "70,140,255", "claude": "217,119,87", "amber": "255,176,32"}
def tx(i):
    w = SHOW.get(i, W_[i]["word"])
    return w.rstrip(".,:") if not w.endswith("?") else w
def mic(*ix, hl=()): return ("mic", [(tx(i), i, "hl" if i in hl else "") for i in ix])
def mare(*ix): return ("mare", [(tx(i), i, "") for i in ix])
B = [
    ([mic(0, 1)], "fs"), ([mic(2, 3, 4), mare(5)], "amber"), ([mic(6, 7, 8), mare(9)], "claude"), ([mic(10, 11, 12), mare(13)], "lime"),
    ([mic(14, 15, 16)], "fs"), ([mare(17), mic(18, 19)], "lime"),
    ([mic(20, 21, 22)], "fs"), ([mic(23, 24)], "fs"), ([mic(25, 26, 27), mare(28)], "fs"), ([mic(29, 30, 31), mare(32)], "amber"),
    ([mic(33, 34)], "fs"), ([mare(35, 36)], "claude"), ([mic(37, 38, 39)], "fs"), ([mic(40, 41, 42)], "fs"), ([mic(43, 44), mare(45)], "claude"),
    ([mic(46, 47, 48)], "fs"), ([mare(49)], "fs"), ([mic(50, 51), mare(52)], "fs"), ([mic(53, 54), mare(55)], "lime"), ([mic(56, 57)], "fs"),
    ([mic(58, 59)], "fs"), ([mare(60, 61)], "claude"), ([mic(62, 63, 64), mare(65)], "amber"), ([mic(66, 67)], "fs"), ([mic(68, 69, 70, 71)], "fs"),
    ([mic(72, 73, 74)], "fs"), ([mare(75, 76)], "claude"), ([mic(77, 78, 79), mare(80)], "fs"), ([mare(81)], "lime"),
    ([mic(82), mare(83)], "fs"), ([mic(84)], "fs"),
    ([mic(85, 86, 87), mare(88)], "lime"),
    ([mic(89, 90), mare(91)], "fs"), ([mic(92, 93, 94)], "fs"), ([mic(95), mare(96, 97)], "amber"), ([mic(98, 99)], "fs"), ([mare(100, 101)], "fs"),
    ([mic(102, 103, 104)], "fs"), ([mare(105, 106)], "lime"),
    ([mic(107, 108)], "fs"), ([mic(109, 110), mare(111)], "amber"), ([mic(112), mare(113)], "fs"), ([mic(114, 115), mare(116)], "amber"),
    ([mic(117, 118), mare(119)], "lime"), ([mic(120, 121)], "fs"),
    ([mic(122), mare(123)], "amber"), ([mic(124, 125, 126, 127)], "fs"), ([mare(128)], "amber"), ([mic(129, 130, 131), mare(132)], "claude"),
    ([mic(133, 134)], "fs"),
    ([mic(135, 136), mare(137)], "amber"), ([mic(138, 139, 140)], "fs"), ([mic(141, 142), mare(143)], "fs"),
    ([mic(144), mare(145)], "lime"), ([mic(146, 147, 148)], "fs"), ([mare(149, 150)], "fs"), ([mic(151), mare(152)], "lime"),
]
for lines, _ in B:
    assert sum(len(toks) for _, toks in lines) <= 4, f"bloc prea lung: {lines}"
seen = [t[1] for b in B for _, toks in b[0] for t in toks]
assert seen == list(range(len(W_))), f"cuvinte lipsă/dublate: {sorted(set(range(len(W_))) - set(seen))}"
FRONT = set(range(6))
starts = [min(T[t[1]] for _, toks in b[0] for t in toks) for b in B]
ends = [starts[k + 1] - 0.05 for k in range(len(B) - 1)] + [DUR]
modes = [mode_at(s + 0.02) for s in starts]

'''
SCREENS = r'''
GEM = None
def num(sel, a, b, t, dur, ease="power2.out"):
    js.append(f"(function(){{const o={{n:{a}}};const el=document.querySelector({J(sel)});"
              f"tl.to(o,{{n:{b},duration:{dur:.3f},ease:'{ease}',immediateRender:false,onUpdate:()=>{{"
              f"el.textContent=String(Math.round(o.n));}}}},{t:.3f});}})();")
s1, e1 = SEGS[0]
s2, e2 = SEGS[1]
c2 = round(T[46] - 0.08, 3)
c3 = round(T[58] - 0.08, 3)
c4 = round(T[72] - 0.08, 3)
c6 = round(T[107] - 0.08, 3)
c7 = round(T[122] - 0.08, 3)
def step(k): return f'<i class="stp b">{k}/3</i>'

# 1. Claude Academy (captură reală, 8 dec)
screen("k1", s1, c2, '<div class="brw" id="ac"><div class="brb"><i></i><i></i><i></i><span>academy.claude.com</span></div>'
       '<img src="assets/img/ac_top.png"/></div><i class="chip" id="free">✓ gratuit · de la Anthropic</i>', first=True)
ft("#ac", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "expo.out"}, s1 + 0.02)
punch("#ac", T[36] - 0.03, 1.03); sf("pop", T[36] - 0.03, -16)
pop("#free", T[45] - 0.06, -15)

# 2. lecții · test · insignă
IC = [("📚", "lecții scurte", 49), ("✅", "un test", 52), ("🏅", "insignă la final", 55)]
screen("k2", c2, c3, '<div class="ics">' + "".join(f'<div class="ic" id="ic{k}"><b>{e}</b><span>{t}</span></div>' for k, (e, t, _) in enumerate(IC)) + '</div>')
for k, (_, _, i) in enumerate(IC):
    ft(f"#ic{k}", {"opacity": 0, "y": 50, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "back.out(1.8)"}, T[i] - 0.06)
    sf("pop", T[i] - 0.06, -15)

# 3. Claude 101 (cardul real)
screen("k3", c3, c4, '<div class="crs" id="cr1"><img src="assets/img/c101.png"/></div>' + step(1) + '<i class="chip" id="h25">⏱ 2,5 ore</i>')
ft("#cr1", {"opacity": 0, "y": 50, "rotation": -3}, {"opacity": 1, "y": 0, "rotation": 0, "duration": 0.36, "ease": "back.out(1.6)"}, T[60] - 0.06)
pop("#h25", T[65] - 0.06, -15)

# 4. Claude Cowork (cardul real)
screen("k4", c4, e1, '<div class="crs" id="cr2"><img src="assets/img/ccw.png"/></div>' + step(2) + '<i class="chip" id="fis">📁 lucrează cu fișierele tale</i>', last=True)
ft("#cr2", {"opacity": 0, "y": 50, "rotation": 3}, {"opacity": 1, "y": 0, "rotation": 0, "duration": 0.36, "ease": "back.out(1.6)"}, T[75] - 0.06)
pop("#fis", T[83] - 0.06, -15)

# 5. AI Fluency for small businesses (8 lecții + test)
screen("k5", s2, c6,
       '<div class="big3" id="b3"><div class="b3t"><span>AI Fluency</span><b>for small businesses</b></div>'
       '<div class="b3n"><span id="b3n">0</span><small>lecții · 1 test · gratuit</small></div></div>'
       + step(3) + '<i class="stampx" id="fm">pentru firme mici</i>', first=True)
ft("#b3", {"opacity": 0, "y": 50, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.38, "ease": "back.out(1.6)"}, T[91] - 0.05)
sf("whoosh", T[91] - 0.1, -13)
ft("#fm", {"opacity": 0, "scale": 2.4, "rotation": -16}, {"opacity": 1, "scale": 1, "rotation": -6, "duration": 0.2, "ease": "back.out(2)"}, T[96] - 0.05)
sf("stamp", T[96] - 0.08, -10)
ft("#b3n", {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2)"}, T[105] - 0.08)
num("#b3n", 0, 8, T[105] - 0.08, 0.35); sf("ding", T[105] - 0.05, -14)
punch("#b3", T[106], 1.04)

# 6. ce să-i dai · cum să-i ceri · cum verifici
LR = [("🤝", "ce să-i dai lui AI", 111), ("✍️", "cum să-i ceri", 116), ("🔍", "cum verifici ce-ți dă", 119)]
screen("k6", c6, c7, '<div class="card" id="lr"><div class="ch">📘 <b>Ce înveți</b><small>AI Fluency</small></div>'
       + "".join(f'<div class="lrr" id="lr{k}"><b>{e}</b><span>{t}</span></div>' for k, (e, t, _) in enumerate(LR)) + '</div>')
ft("#lr", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "expo.out"}, c6 + 0.02)
for k, (_, _, i) in enumerate(LR):
    slide(f"#lr{k}", T[i] - 0.08, -15)

# 7. sunt în engleză → le traduci cu Claude
screen("k7", c7, e2, '<div class="tr2" id="tr2"><div class="lang" id="en">🇬🇧 English</div><b id="arw">→</b><div class="lang ro" id="ro">🇷🇴 Română</div></div>'
       '<i class="chip" id="cl">' + CL() + ' le traduce Claude</i>', last=True)
ft("#en", {"opacity": 0, "x": -60}, {"opacity": 1, "x": 0, "duration": 0.3, "ease": "expo.out"}, T[128] - 0.08); sf("pop", T[128] - 0.08, -15)
ft("#arw", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "back.out(2)"}, T[130] - 0.05)
ft("#ro", {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0, "duration": 0.3, "ease": "back.out(1.6)"}, T[130] + 0.1); sf("whoosh", T[130], -15)
pop("#cl", T[132] - 0.06, -15)

# 8. CTA: comentariu CURSURI → DM
s9, e9 = SEGS[2]
screen("k9", s9, e9,
       '<div class="dmn" id="dmn"><img class="fsl" src="assets/logos/flowstone.png"/><div><b>flowstoneagy</b>'
       '<p>Uite cele 3 cursuri gratuite 👇</p></div></div>'
       '<div class="igs" id="igs"><div class="igt">Comentarii</div>'
       '<div class="igc" id="ign"><span class="av">T</span><div><b>tu</b><p>CURSURI</p></div></div>'
       '<div class="igin"><span class="av">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span><span id="igtx" class="on"></span></div>'
       '<b class="postb" id="postb">Postează</b></div></div>', first=True, last=True)
ft("#igs", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0, "duration": 0.38, "ease": "expo.out"}, s9 + 0.02)
st("#igph", {"display": "none"}, T[145] - 0.12); typewrite("#igtx", "CURSURI", T[145] - 0.1, 0.3)
ft("#postb", {"opacity": 0.4}, {"opacity": 1, "duration": 0.1}, T[145] + 0.25)
ft("#ign", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.26, "ease": "back.out(1.8)"}, T[146])
st("#igtx", {"display": "none"}, T[146]); st("#igph", {"display": "inline"}, T[146]); sf("pop", T[146], -15)
ft("#dmn", {"opacity": 0, "y": -60}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "back.out(1.6)"}, T[149] - 0.06); sf("ding", T[149] - 0.06, -14)
punch("#dmn", T[152], 1.04)

for cid, a, b in SPANS:
    js.append(f'tl.fromTo("#{cid}",{{scale:1}},{{scale:1.035,duration:{b - a:.3f},ease:"none",immediateRender:false}},{a:.3f});')
'''
VIDEO = r'''
# ================================================================== VIDEO: tăieturile mascate cu zoom, accentele pe cuvinte
J_ = js.append
J_(f'tl.set(".cam",{{transformOrigin:"50% 36%",y:{HOOK_Y}}},0);')
J_('tl.fromTo(".cam",{scale:1.55,filter:"blur(14px)"},{scale:1,filter:"blur(0px)",duration:.5,ease:"expo.out"},0);')
sf("whoosh", 0.0, -9)
for (m, a, b) in MODES[1:]:
    sf("whoosh", a - 0.1, -11)
for k, j in enumerate(JUMPS):
    J_(f'tl.set(".cam",{{scale:{1.06 if k % 2 == 0 else 1.0}}},{j:.3f});')
    sf("k_switch_002", j - 0.02, -24)
J_(f'tl.to(".cam",{{scale:1.1,duration:.26,ease:"power2.out"}},{T[88] - 0.05:.3f});')     # „faza?”
J_(f'tl.to(".cam",{{scale:1,duration:.2,ease:"power2.out"}},{MODES[4][1] - 0.22:.3f});')
J_(f'tl.to(".cam",{{scale:1.07,duration:.24,ease:"power2.out"}},{T[137] - 0.04:.3f});')    # „PLĂTIT”
J_(f'tl.to(".cam",{{scale:1,duration:.2,ease:"power2.out"}},{MODES[6][1] - 0.3:.3f});')
sf("boom", T[85] - 0.08, -18)

# ================================================================== HOOK: curs de AI · lei → GRATIS, 20+ cursuri
def kick(t, k=1.04):
    J_(f'tl.fromTo(".cam",{{scale:1}},{{scale:{k},duration:.07,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.5):
    ft("#wfl", {"opacity": o}, {"opacity": 0, "duration": 0.16, "ease": "power2.out", "immediateRender": False}, t)
ft("#hc", {"opacity": 0, "y": -40, "scale": 1.08}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "expo.out"}, 0.02)
pop("#hcl", T[9] - 0.06, -15)
ft("#hsl", {"scaleX": 0}, {"scaleX": 1, "duration": 0.18, "ease": "power2.out"}, T[13] - 0.08)
ft("#hfree", {"opacity": 0, "scale": 2.4, "rotation": -16}, {"opacity": 1, "scale": 1, "rotation": -7, "duration": 0.2, "ease": "back.out(2)"}, T[13] - 0.02)
sf("stamp", T[13] - 0.06, -10); flash(T[13] - 0.02, 0.3); kick(T[13] - 0.02, 1.05)
to("#hc", {"y": -60, "opacity": 0, "scale": 0.92, "duration": 0.28, "ease": "power2.in"}, T[16] - 0.25)
to("#hfree", {"y": -60, "opacity": 0, "duration": 0.28, "ease": "power2.in"}, T[16] - 0.25)
ft("#h20", {"opacity": 0, "scale": 0.7}, {"opacity": 1, "scale": 1, "duration": 0.32, "ease": "back.out(1.8)"}, T[16] - 0.05)
num("#h20n", 0, 20, T[16] - 0.05, 0.5, "power3.out"); sf("tick", T[16], -16)
pop("#h20p", T[17] + 0.4, -15)
FLY = HOOK_END - 0.22
to("#h20", {"y": -380, "opacity": 0, "duration": 0.4, "ease": "power2.in"}, FLY)
to(".wbg", {"opacity": 0, "duration": 0.35}, FLY)
J_(f'tl.set("#wall",{{display:"none"}},{HOOK_END + 0.4:.3f});')

'''
CSS_DUO = (Path(__file__).parent / "_css_common.txt").read_text() + r'''
/* --- hook --- */
#hc{position:absolute;left:170px;right:170px;top:160px;border-radius:30px;background:#fff;padding:24px 30px;opacity:0;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.35)}
.hct{font-size:32px;font-weight:800;color:#6b7385}
.hcp{position:relative;display:inline-block;margin-top:6px;font-family:"Inter";font-size:120px;font-weight:900;letter-spacing:-5px;color:#0B0F17;line-height:1}
#hsl{position:absolute;left:-10px;right:-10px;top:52%;height:14px;border-radius:7px;background:#FF3B5C;transform-origin:0 50%;transform:scaleX(0)}
#hcl{position:absolute;left:-24px;top:-24px;display:flex;align-items:center;gap:10px;font-family:"Inter";font-size:30px;font-weight:900;color:#D97757;
  background:#fff;border:2px solid #F3D9CC;border-radius:16px;padding:6px 14px;opacity:0;box-shadow:0 12px 30px rgba(0,0,0,.25)}#hcl .lg{width:32px;height:32px}
#hfree{position:absolute;left:0;right:0;top:470px;margin:0 auto;width:max-content;font-family:"Inter";font-size:72px;font-weight:900;color:#0B0F17;
  border-radius:24px;padding:8px 30px;opacity:0;background:linear-gradient(100deg,#F4FF4A,#7CF04A);box-shadow:0 16px 40px rgba(124,240,74,.45)}
#h20{position:absolute;left:0;right:0;top:170px;text-align:center;opacity:0}
#h20 .lg{width:110px;height:110px}
#h20n{display:block;font-family:"Inter";font-size:260px;font-weight:900;letter-spacing:-12px;line-height:.9;color:#fff;text-shadow:0 10px 40px rgba(0,0,0,.45)}
#h20p{display:inline-block;font-family:"Inter";font-size:54px;font-weight:900;color:#fff;background:rgba(217,119,87,.92);border-radius:20px;padding:6px 22px;opacity:0}
/* --- carduri --- */
.chip{position:absolute;font-style:normal;font-family:"Inter";font-size:36px;font-weight:900;color:#0B0F17;background:#fff;border-radius:18px;padding:8px 18px;opacity:0;
  box-shadow:0 14px 34px rgba(11,15,23,.2);display:flex;align-items:center;gap:10px}.chip .lg{width:36px;height:36px}
.brw{position:absolute;left:50px;right:50px;top:120px;border-radius:26px;overflow:hidden;background:#fff;opacity:0;box-shadow:0 26px 64px rgba(11,15,23,.2)}
.brb{display:flex;align-items:center;gap:9px;height:50px;padding:0 18px;background:#EEF0F4}.brb i{width:13px;height:13px;border-radius:50%;background:#cfd3dc}
.brb span{margin-left:14px;font-size:22px;font-weight:700;color:#6b7385;background:#fff;border-radius:10px;padding:3px 14px}
.brw img{display:block;width:100%}
#free{left:0;right:0;margin:0 auto;width:max-content;top:640px;background:linear-gradient(100deg,#F4FF4A,#7CF04A)}
.ics{position:absolute;left:0;right:0;top:200px;display:flex;justify-content:center;gap:26px}
.ic{width:290px;height:290px;border-radius:34px;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;opacity:0;
  box-shadow:0 24px 56px rgba(11,15,23,.2)}.ic b{font-size:110px;line-height:1}.ic span{font-family:"Inter";font-size:32px;font-weight:900;text-align:center;padding:0 14px}
.crs{position:absolute;left:0;right:0;top:150px;margin:0 auto;width:760px;border-radius:30px;overflow:hidden;opacity:0;background:#fff;padding:12px;box-shadow:0 26px 64px rgba(11,15,23,.22)}
.crs img{display:block;width:100%;border-radius:22px}
.stp.b{left:60px;top:110px}
#h25{right:120px;top:640px}#fis{left:0;right:0;margin:0 auto;width:max-content;top:640px}
.big3{position:absolute;left:0;right:0;top:140px;margin:0 auto;width:860px;border-radius:34px;background:#fff;padding:30px 36px;opacity:0;
  box-shadow:0 0 0 6px #7CF04A,0 30px 70px rgba(11,15,23,.22)}
.b3t span{display:block;font-family:Georgia,serif;font-size:58px;font-weight:700;color:#0B0F17}.b3t b{display:block;font-family:Georgia,serif;font-size:50px;color:#D97757}
.b3n{display:flex;align-items:baseline;gap:18px;margin-top:10px}.b3n span{display:inline-block;opacity:0;font-family:"Inter";font-size:150px;font-weight:900;letter-spacing:-6px;line-height:1;color:#139A5A}
.b3n small{font-size:34px;font-weight:800;color:#6b7385}
.stampx{position:absolute;right:70px;top:560px;font-style:normal;font-family:"Inter";font-size:50px;font-weight:900;color:#0B0F17;border-radius:20px;padding:8px 22px;opacity:0;
  background:linear-gradient(100deg,#F4FF4A,#7CF04A);box-shadow:0 16px 40px rgba(124,240,74,.4)}
.card{position:absolute;left:40px;right:40px;top:130px;border-radius:30px;background:#fff;padding:22px 28px;opacity:0;box-shadow:0 26px 64px rgba(11,15,23,.16);border:1px solid #eef0f4}
.ch{display:flex;align-items:center;gap:12px;font-size:34px;padding-bottom:14px;border-bottom:1px solid #eef0f4;margin-bottom:8px}.ch b{font-weight:900}
.ch small{margin-left:auto;font-size:26px;font-weight:700;color:#8a91a1}
.lrr{display:flex;align-items:center;gap:20px;height:110px;border-bottom:1px solid #f2f3f6;opacity:0}.lrr b{font-size:56px}.lrr span{font-family:"Inter";font-size:44px;font-weight:900;letter-spacing:-1px}
.tr2{position:absolute;left:0;right:0;top:220px;display:flex;justify-content:center;align-items:center;gap:30px}
.lang{font-family:"Inter";font-size:52px;font-weight:900;background:#fff;border-radius:26px;padding:26px 34px;opacity:0;box-shadow:0 22px 50px rgba(11,15,23,.2)}
.lang.ro{box-shadow:0 0 0 5px #7CF04A,0 22px 50px rgba(11,15,23,.2)}
#arw{font-family:"Inter";font-size:80px;color:#fff;opacity:0;text-shadow:0 6px 20px rgba(0,0,0,.4)}
#cl{left:0;right:0;margin:0 auto;width:max-content;top:470px;color:#D97757}
'''
WALL = r'''WALL = ('<div id="wall"><div class="wbg"></div>'
        '<div id="hc"><i id="hcl">' + CL() + 'Claude</i><div class="hct">curs de AI</div><div class="hcp">??? lei<i id="hsl"></i></div></div>'
        '<div id="hfree">GRATIS</div>'
        '<div id="h20">' + CL() + '<span id="h20n">0</span><b id="h20p">+ cursuri</b></div></div>')
# --- efecte sonore: variante în rotație, ca același sunet să nu se repete la rând; fără două lovituri în 0,1 s
VAR = {"whoosh": [("whoosh", 0), ("whoosh1", 5), ("whsnap", -3), ("whoosh2", 10)],
       "pop": [("pop", 0), ("k_toggle_002", -8), ("k_select_003", -9), ("k_maximize_002", -9), ("k_drop_002", -8), ("k_pluck_001", -7)],
       "tick": [("k_select_001", -19), ("k_select_002", -19), ("k_toggle_004", -18)],
       "stamp": [("stamp", 0), ("k_confirmation_002", -5)],
       "ding": [("k_confirmation_001", -4), ("k_bong_001", -4), ("ding", 0)],
       "boom": [("thud", -2)]}
_cnt, _out = {}, []
for name, t, db in sorted(sfx, key=lambda x: x[1]):
    if name in VAR:
        k = _cnt.get(name, 0); _cnt[name] = k + 1
        name, off = VAR[name][k % len(VAR[name])]; db += off
    if _out and abs(_out[-1][1] - t) < 0.1 and _out[-1][0] == name: continue
    _out.append((name, t, db))
sfx[:] = _out
'''
