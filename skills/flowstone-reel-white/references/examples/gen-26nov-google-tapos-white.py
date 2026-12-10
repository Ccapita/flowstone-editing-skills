"""DRAFT 1 · Reclama GOOGLE (joi 26 nov), tapos + white (memoria format-tapos-white), pornit din
content/2026-11-25-seo-aeo-geo/comp2/gen.py.
- Față: hook-ul cu căutarea Google pe perete (DEMO), „Dar stai puțin…”, „Dar care este faza?”, întrebarea.
- Split: placa albă cu carduri sus (y 150–770), tu sub cusătura de la y 960, blocurile navy deasupra cusăturii.
  1 site (momentum-wave.ro real, pastila vizitator → client) · 2 Google Ads (etichete pentru vin → reclama → pagina reală)
  · contorul de cereri formular / apel / WhatsApp (DEMO) · ×10 · comentariul GOOGLE → mesajul în privat.
Intrări: ../edit/cut.json, ../edit/edl.json, assets/{cut.mp4,person.webm,hands.webm,shots/}. Ieșiri: index.html,
../edit/sfx_cues.json.   Rulare: .venv/bin/python comp/gen.py"""
import json, re, html, sys
from pathlib import Path

sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-glass/scripts")
sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-white/scripts")
from fs_theme_white import FS_CSS, SVG_DEFS

C = Path(__file__).resolve().parent
P = C.parent
CUT = json.loads((P / "edit/cut.json").read_text())
EDL = json.loads((P / "edit/edl.json").read_text())
W_ = CUT["words"]
DUR = CUT["duration"]
T = [w["start"] for w in W_]
TE = [w["end"] for w in W_]
EXPECT = {0: "Concurența", 3: "clienții", 6: "Google,", 11: "caută", 13: "Google", 21: "click", 24: "concurenței.", 25: "Dar",
          26: "stai", 35: "Întâi", 36: "site-ul", 38: "făcut", 40: "încât", 43: "pe", 46: "intră", 48: "client.", 49: "Apoi",
          51: "Google", 52: "Ads,", 56: "direct", 58: "pagina", 61: "căutat.", 62: "Dar", 65: "faza?", 66: "Noi", 67: "numărăm",
          69: "cerere,", 76: "leu.", 77: "Un", 78: "client", 82: "scos", 84: "10", 88: "investit", 90: "lună.", 91: "Câți",
          95: "concurența", 99: "Scrie", 100: "GOOGLE", 101: "și", 106: "gratis", 116: "mai", 117: "bun."}
for i, t in EXPECT.items():
    assert W_[i]["word"] == t, f"ancora {i}: aștept {t!r}, am {W_[i]['word']!r}"

# ---------------------------------------------------------------- moduri (față / split), pe începutul blocurilor
def m0(i): return round(T[i] - 0.04, 3)
MODES = [("face", 0.0, m0(25)), ("face", m0(25), m0(35)), ("split", m0(35), m0(62)), ("face", m0(62), m0(66)),
         ("split", m0(66), m0(91)), ("face", m0(91), m0(99)), ("split", m0(99), DUR)]
def mode_at(t):
    for m, a, b in MODES:
        if a <= t < b: return m
    return MODES[-1][0]
JUMPS = [r["cut_start"] for r in EDL["ranges"][1:]]
SEAM = 960
HOOK_END = MODES[0][2]
HOOK_Y = 160                           # în hook cobori 160 px: deasupra capului rămâne perete pentru căutare (capul la y ≈ 610)
SPLIT_Y = 600                          # ochii (y ≈ 724 în cut.mp4) ajung la y ≈ 1324, capul sub cusătură (~1050)

# ---------------------------------------------------------------- culori (ca la SEO) + variante pentru placa albă
GR = {
    "rosu": "linear-gradient(100deg,#FF2D3A 0%,#FF6A1F 55%,#FFB020 100%)",
    "lime": "linear-gradient(100deg,#F4FF4A 0%,#C6FF3A 50%,#7CF04A 100%)",
    "fs": "linear-gradient(110deg,#19E4F8 0%,#3C6CF0 52%,#B04BFF 100%)",
    "google": "linear-gradient(100deg,#5B9BFF 0%,#4285F4 28%,#EA4335 48%,#FBBC05 68%,#34A853 90%)",
}
GR_SP = {**GR,
         "lime": "linear-gradient(100deg,#5CCB1E 0%,#22B35E 60%,#139A5A 100%)",
         "fs": "linear-gradient(110deg,#12C8E0 0%,#3C6CF0 50%,#8828DE 100%)"}
GLOW = {"rosu": "255,90,40", "lime": "200,255,60", "fs": "70,140,255", "google": "90,150,255"}

# ---------------------------------------------------------------- blocurile: 2–3 cuvinte (max 4)
def tx(i):
    w = W_[i]["word"]
    return w.rstrip(".,:") if not w.endswith("?") else w
def mic(*ix, hl=()): return ("mic", [(tx(i), i, "hl" if i in hl else "") for i in ix])
def mare(*ix, txt=None): return ("mare", [((txt or {}).get(i, tx(i)), i, "") for i in ix])
B = [
    ([mic(0, 1, 2), mare(3)], "rosu"),                 # Concurența îți ia / clienții
    ([mic(4, 5), mare(6)], "google"),                  # de pe / Google
    ([mic(7, 8, 9)], "lime"),
    ([mic(10, 11, hl=(11,))], "lime"),
    ([mic(12, 13, 14, hl=(13,))], "google"),
    ([mic(15, 16, 17, 18, hl=(17,))], "lime"),
    ([mic(19, 20, 21, hl=(21,))], "rosu"),
    ([mic(22, 23), mare(24)], "rosu"),                 # pe reclama / concurenței
    ([mic(25, 26, 27)], "lime"),
    ([mic(28, 29, hl=(29,))], "lime"),
    ([mic(30, 31, 32), mare(33, 34)], "lime"),         # cum îl aduci / la tine
    ([mic(35), mare(36)], "fs"),                       # Întâi / site-ul
    ([mic(37, 38)], "lime"),
    ([mic(39, 40)], "lime"),
    ([mic(41, 42, hl=(42,))], "lime"),
    ([mic(43, 44, 45, 46, hl=(46,))], "lime"),
    ([mic(47), mare(48)], "lime"),                     # în / client
    ([mic(49, 50), mare(51, 52)], "google"),           # Apoi avem / Google Ads
    ([mic(53, 54, 55)], "lime"),
    ([mic(56, 57), mare(58)], "fs"),                   # direct pe / pagina
    ([mic(59, 60, 61, hl=(61,))], "lime"),
    ([mic(62, 63, 64), mare(65)], "lime"),             # Dar care este / faza?
    ([mic(66, 67)], "lime"),
    ([mic(68), mare(69)], "lime"),                     # fiecare / cerere
    ([mic(70, 71)], "lime"),
    ([mic(72, 73, 74)], "lime"),
    ([mic(75), mare(76)], "lime"),                     # fiecare / leu
    ([mic(77, 78, 79, 80, hl=(80,))], "fs"),
    ([mic(81, 82, 83, 84, 85, hl=(84, 85))], "fs"),
    ([mic(86, 87, 88)], "lime"),
    ([mic(89, 90, hl=(90,))], "lime"),
    ([mic(91, 92, hl=(92,))], "rosu"),
    ([mic(93, 94), mare(95)], "rosu"),                 # ți-a luat / concurența
    ([mic(96, 97, 98)], "rosu"),
    ([mic(99), mare(100)], "fs"),                      # Scrie / GOOGLE
    ([mic(101, 102, 103)], "lime"),
    ([mic(104, 105), mare(106)], "lime"),              # mă uit / gratis
    ([mic(107, 108, 109, 110)], "lime"),
    ([mic(111, 112, 113, 114)], "lime"),
    ([mic(115), mare(116, 117)], "fs"),                # veni / mai bun
]
for lines, _ in B:
    assert sum(len(toks) for _, toks in lines) <= 5, f"bloc prea lung: {lines}"
FRONT = set(range(8)) | {21, 31, 32, 33}   # hook-ul, „faza?” și întrebarea: complet în față, fără mâini peste
starts = [min(T[t[1]] for _, toks in b[0] for t in toks) for b in B]
ends = [starts[k + 1] - 0.05 for k in range(len(B) - 1)] + [DUR]
modes = [mode_at(s + 0.02) for s in starts]

# ---------------------------------------------------------------- HTML helpers
clips, js, sfx = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sf(name, t, db): sfx.append((name, round(max(0.0, t), 3), db))
SPANS = []
def clip(cid, s, e, inner):
    SPANS.append((cid, s, e))
    clips.append(f'<div class="beat clip" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="3">{inner}</div>')
def pop(sel, t, db=-16, ir=None):
    ft(sel, {"opacity": 0, "scale": 0.6, "y": 24}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.3, "ease": "back.out(1.9)"}, t, ir)
    if db is not None: sf("pop", t, db)
def enter(sel, t):
    ft(sel, {"opacity": 0, "y": 80, "rotationX": 16, "scale": 0.94, "transformPerspective": 1400, "filter": "blur(8px)"},
       {"opacity": 1, "y": 0, "rotationX": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.46, "ease": "expo.out"}, t)
def whip_in(sel, t):
    ft(sel, {"x": 1150, "filter": "blur(16px)", "opacity": 1}, {"x": 0, "filter": "blur(0px)", "duration": 0.24, "ease": "power3.out"}, t)
def punch(sel, t, k=1.06, d=0.12):
    ft(sel, {"scale": 1}, {"scale": k, "duration": d, "yoyo": True, "repeat": 1, "ease": "power1.inOut"}, t, ir=False)
def typewrite(sel, text, t, dur, db=-22):
    js.append(f"(function(){{const o={{n:0}};const el=document.querySelector({J(sel)});const s={J(text)};"
              f"tl.to(o,{{n:s.length,duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{t:.3f});}})();")
    k = 0
    while k * 0.09 < dur - 0.03:
        sf("tick", t + k * 0.09, db); k += 1
def count(sel, a, b, t, dur):
    js.append(f"(function(){{const o={{n:{a}}};const el=document.querySelector({J(sel)});"
              f"tl.to(o,{{n:{b},duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=Math.round(o.n);}}}},{t:.3f});}})();")
def svg(name, cls="lg"):
    s = (C / "assets/logos" / name).read_text()
    s = re.sub(r'<svg ', f'<svg class="{cls}" ', s, count=1)
    return re.sub(r'\s(width|height)="1em"', "", s)
def esc(s): return html.escape(s)
GOO, CHK = svg("google-color.svg"), svg("bifa.svg")
WA = '<img class="lg" src="assets/logos/whatsapp.svg"/>'
DEMO = '<i class="demo">DEMO</i>'
CURSOR = ('<svg viewBox="0 0 28 36" class="cursor-svg"><path d="M2 2 L2 28 L9 21.5 L13.6 33 L18.4 31 L13.8 19.8 L23 19.8 Z" '
          'fill="#fff" stroke="#0B0F17" stroke-width="2.4" stroke-linejoin="round"/></svg>')
ICO_FORM = ('<svg viewBox="0 0 24 24" class="ico"><rect x="4" y="3" width="16" height="18" rx="3" fill="none" stroke="#3C6CF0" stroke-width="2.2"/>'
            '<path d="M8 8h8M8 12h8M8 16h5" stroke="#3C6CF0" stroke-width="2.2" stroke-linecap="round"/></svg>')
ICO_TEL = ('<svg viewBox="0 0 24 24" class="ico"><path d="M6.6 3.5l2.6-.6 1.8 4.4-2 1.5a12 12 0 006.2 6.2l1.5-2 4.4 1.8-.6 2.6a2 2 0 01-2 1.6'
           'A16.5 16.5 0 013 5.5a2 2 0 011.6-2z" fill="#0B0F17"/></svg>')

# ================================================================== CARDURILE (doar în split, pe placa albă, y 150–770)
SPL = [(a, b) for m, a, b in MODES if m == "split"]
c0, c1, c2 = SPL[0][0], round(T[49] - 0.12, 3), SPL[0][1]
c3, c4, c5 = SPL[1][0], round(T[77] - 0.1, 3), SPL[1][1]
c6, c7 = SPL[2]

# 1. SITE: telefonul cu momentum-wave.ro (real); vizitatorul intră și devine client
PH_W, PH_H = 330, 600                  # telefonul; ecranul 312 px lățime -> captura 1290x2796 la 0,2419
clip("k1", c0, c1,
     '<div class="stepc abs" id="sc1">1</div>'
     '<div class="phone abs" id="ph1"><div class="scr"><img id="sh1" src="assets/shots/home-top.png"/>'
     '<i class="waring" id="war"></i></div></div>'
     f'<div class="fchip abs" id="fc0"><span>⚡</span>Rapid pe telefon</div>'
     f'<div class="fchip abs" id="fc1">{WA}WhatsApp la un click</div>'
     '<div class="vis abs" id="vis"><span class="vg" id="vgr">👤 vizitator</span>'
     f'<span class="vc" id="vcl">{CHK}client</span></div>')
ft("#ph1", {"opacity": 0, "y": 140, "rotation": -4}, {"opacity": 1, "y": 0, "rotation": 0, "duration": 0.5, "ease": "expo.out"}, c0 + 0.02)
pop("#sc1", c0 + 0.1, None)
for k in range(2):
    ft(f"#fc{k}", {"opacity": 0, "x": 60}, {"opacity": 0.28, "x": 0, "scale": 0.94, "duration": 0.35, "ease": "expo.out"}, c0 + 0.15 + k * 0.08)
for k, i in ((0, 38), (1, 40)):
    to(f"#fc{k}", {"opacity": 1, "scale": 1, "duration": 0.18, "ease": "back.out(2)"}, T[i] - 0.03); punch(f"#fc{k}", T[i] - 0.03, 1.06); sf("pop", T[i] - 0.03, -16)
# vizitatorul: apare pe „pe cel care”, intră în telefon pe „intră”, devine client pe „client.”
ft("#vis", {"opacity": 0, "scale": 0.6, "x": 0, "y": 0}, {"opacity": 1, "scale": 1, "duration": 0.28, "ease": "back.out(1.8)"}, T[43] - 0.05)
sf("pop", T[43] - 0.05, -15)
to(".fchip", {"opacity": 0.35, "duration": 0.2}, T[45])
to("#sh1", {"y": -118, "duration": 0.5, "ease": "power2.inOut"}, T[45] - 0.05)
to("#vis", {"x": -372, "y": 118, "scale": 0.92, "duration": 0.42, "ease": "power3.inOut"}, T[46] - 0.06)
sf("whoosh", T[46] - 0.06, -16)
st("#vgr", {"display": "none"}, T[48] - 0.02); st("#vcl", {"display": "inline-flex"}, T[48] - 0.02)
punch("#vis", T[48] - 0.02, 1.16, 0.13)
ft("#war", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "back.out(2)"}, T[48] - 0.02)
sf("ding", T[48] - 0.04, -13)

# 2. GOOGLE ADS: „etichete pentru vin” → reclama [client] → pagina reală pentru vin
clip("k2", c1, c2,
     '<div class="stepc abs" id="sc2">2</div>'
     f'<div class="pn fsedge abs" id="pg"><div class="pnh">{GOO}<b>Google</b></div>'
     '<div class="sb"><span class="q" id="gq"></span><i class="cur"></i></div>'
     '<div class="res"><div class="adr" id="adr"><div class="adt"><b>Sponsorizat</b></div>'
     '<div class="adu"><img src="assets/logos/mw.png"/><span>momentum-wave.ro</span></div>'
     '<div class="adh" id="adh">Etichete vin personalizate, în rolă</div>'
     '<div class="add">Tipar digital în rolă, de la 500 de bucăți, gata în 24h.</div></div>'
     '<div class="sk" id="sk0"><i></i><i></i></div></div></div>'
     '<div class="phone abs" id="ph2"><div class="scr"><img id="sh2" src="assets/shots/vin-top.png"/>'
     '<i class="mark" id="mk"></i></div></div>'
     '<svg class="arr abs" id="arr" viewBox="0 0 300 200"><path id="arrp" d="M20 150 C 110 170, 200 120, 270 40" fill="none" '
     'stroke="url(#fsg)" stroke-width="10" stroke-linecap="round" stroke-dasharray="400" stroke-dashoffset="400"/>'
     '<path id="arrh" d="M240 40 L272 36 L266 70" fill="none" stroke="#8828DE" stroke-width="10" stroke-linecap="round" '
     'stroke-linejoin="round" opacity="0"/></svg>'
     f'<div class="cursor abs" id="cur2">{CURSOR}</div>')
whip_in("#k2", c1); sf("whoosh", c1 - 0.05, -11)
pop("#sc2", c1 + 0.1, None)
typewrite("#gq", "etichete pentru vin", T[49] + 0.06, 0.62)
ft("#adr", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "expo.out"}, T[52] - 0.05)
ft("#sk0", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0, "duration": 0.26}, T[52] + 0.05)
sf("pop", T[52] - 0.05, -15)
to("#adr", {"boxShadow": "0 0 0 4px #3C6CF0, 0 14px 34px rgba(60,108,240,0.25)", "duration": 0.2}, T[53])
ft("#cur2", {"opacity": 0, "x": 760, "y": 640}, {"opacity": 1, "x": 560, "y": 470, "duration": 0.6, "ease": "power2.out"}, T[53] - 0.05)
to("#cur2", {"x": 470, "y": 452, "duration": 0.3, "ease": "power2.inOut"}, T[55] - 0.05)
ft("#cur2", {"scale": 1}, {"scale": 0.8, "duration": 0.06, "yoyo": True, "repeat": 1, "immediateRender": False}, T[56] - 0.06)
to("#adr", {"backgroundColor": "rgba(60,108,240,0.12)", "duration": 0.08}, T[56] - 0.04)
sf("tick", T[56] - 0.06, -10)
# după click: căutarea se strânge în stânga, telefonul cu pagina de vin intră în dreapta, săgeata le leagă
X2 = T[56] + 0.08
to("#cur2", {"opacity": 0, "duration": 0.1}, X2)
to("#pg", {"x": -250, "y": 20, "scale": 0.56, "duration": 0.38, "ease": "power3.inOut"}, X2)
ft("#ph2", {"opacity": 0, "x": 420}, {"opacity": 1, "x": 0, "duration": 0.38, "ease": "power3.out"}, X2 + 0.06)
sf("whoosh", X2, -12)
ft("#arrp", {"strokeDashoffset": 400}, {"strokeDashoffset": 0, "duration": 0.35, "ease": "power2.out"}, T[58] - 0.12)
to("#arrh", {"opacity": 1, "duration": 0.1}, T[58] + 0.18)
# „cu ce-a căutat”: același text aprins în căutare și pe pagină
ft("#mk", {"opacity": 0, "scaleX": 0}, {"opacity": 1, "scaleX": 1, "duration": 0.28, "ease": "power2.out"}, T[61] - 0.05)
to("#gq", {"backgroundColor": "rgba(198,255,58,0.55)", "duration": 0.2}, T[61] - 0.05)
sf("pop", T[61] - 0.05, -15)

# 3. Contorul de cereri: formular · apel · WhatsApp (DEMO)
ROWS = [("form", ICO_FORM, "formular"), ("tel", ICO_TEL, "apel"), ("wa", WA, "WhatsApp")]
rows = "".join(f'<div class="rq" id="cr_{k}"><span class="ci">{ic}</span><b>{n}</b><em class="rqn" id="cn_{k}">0</em>'
               f'<i class="plus" id="pl_{k}">+1</i></div>' for k, ic, n in ROWS)
clip("k3", c3, c4,
     '<div class="pn fsedge abs" id="pc">'
     '<div class="ctop"><span>Cereri luna asta</span><b class="ctot fsg" id="ctot">0</b></div>'
     f'<div class="crows">{rows}</div>'
     '<div class="lei" id="lei"><span class="coin">lei</span><i class="la"></i><span class="lc">cereri</span></div>'
     + DEMO + '</div>')
enter("#pc", c3 + 0.02)
HITS = [("form", T[67] + 0.02), ("tel", T[67] + 0.28), ("wa", T[68] + 0.1), ("form", T[68] + 0.4), ("wa", T[69] + 0.1),
        ("tel", T[69] + 0.38), ("wa", T[70] + 0.05), ("form", T[71] + 0.1), ("wa", T[73])]
cnt = {"form": 0, "tel": 0, "wa": 0}
for n, (k, t) in enumerate(HITS):
    cnt[k] += 1
    count(f"#cn_{k}", cnt[k] - 1, cnt[k], t, 0.05)
    count("#ctot", n, n + 1, t, 0.05)
    ft(f"#pl_{k}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -46, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    punch(f"#cr_{k}", t, 1.04, 0.08)
    sf("tick", t, -13)
punch("#ctot", T[69], 1.12)
ft("#lei", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "back.out(1.7)"}, T[75] - 0.05)
to("#lei", {"boxShadow": "0 0 0 4px #3C6CF0, 0 14px 34px rgba(60,108,240,0.25)", "duration": 0.2}, T[76] - 0.04)
punch("#lei", T[76] - 0.04, 1.06); sf("pop", T[76] - 0.04, -14)

# 4. ×10: bara „a scos” crește de 10 ori bara „investit”; fără nume și fără cifre din cont
BH = 300
clip("k4", c4, c5,
     '<div class="pn fsedge abs" id="px">'
     '<div class="x10 fsg" id="x10">×10</div>'
     '<div class="bars"><div class="bcol"><div class="bar inv" id="binv"></div><span id="linv">investit</span></div>'
     '<div class="bcol"><div class="bar sc" id="bsc"></div><span id="lsc">a scos</span></div></div>'
     '<div class="cl1 abs" id="cl1"><img src="assets/logos/flowstone.png"/>un client de-al nostru</div>'
     '<div class="luna abs" id="luna">📅 într-o lună</div></div>')
whip_in("#k4", c4); sf("whoosh", c4 - 0.05, -11)
pop("#cl1", T[78] - 0.05, -16)
ft("#binv", {"height": 0}, {"height": BH / 10, "duration": 0.25}, c4 + 0.1)
ft("#bsc", {"height": 0}, {"height": BH / 10, "duration": 0.25}, c4 + 0.16)
to("#bsc", {"height": BH, "duration": 0.75, "ease": "power3.out"}, T[82] - 0.05)
ft("#x10", {"opacity": 0, "scale": 2.2, "filter": "blur(16px)"}, {"opacity": 1, "scale": 1, "filter": "blur(0px)", "duration": 0.32, "ease": "expo.out"}, T[84] - 0.06)
sf("boom", T[84] - 0.08, -12)
ft("#k4", {"y": 0}, {"y": 14, "duration": 0.05, "yoyo": True, "repeat": 3, "immediateRender": False}, T[84] + 0.18)
to("#linv", {"color": "#0B0F17", "duration": 0.15}, T[88] - 0.04); punch("#binv", T[88] - 0.04, 1.25)
pop("#luna", T[89] - 0.03, -15)
punch("#x10", T[90], 1.06)

# 5. CTA: comentariul GOOGLE → mesajul în privat
clip("k5", c6, c7,
     '<div class="dmn abs" id="dmn"><img class="fsl" src="assets/logos/flowstone.png"/><div><b>flowstoneagy</b>'
     '<p>Salut! 👋 Mă uit gratis pe ce ai acum și îți spun de unde aș începe.</p></div></div>'
     '<div class="igs abs fsedge" id="igs"><div class="igt">Comentarii</div>'
     '<div class="igc" id="ign"><span class="av">T</span><div><b>tu</b><p>GOOGLE</p></div></div>'
     '<div class="igin"><span class="av">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span><span id="igtx" class="on"></span></div>'
     '<b class="postb" id="postb">Postează</b></div></div>')
ft("#igs", {"opacity": 0, "y": 200}, {"opacity": 1, "y": 0, "duration": 0.38, "ease": "expo.out"}, c6 + 0.02)
st("#igph", {"display": "none"}, T[100] - 0.12); typewrite("#igtx", "GOOGLE", T[100] - 0.1, 0.36)
ft("#postb", {"opacity": 0.4}, {"opacity": 1, "duration": 0.1}, T[100] + 0.3)
ft("#ign", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.26, "ease": "back.out(1.8)"}, T[101])
st("#igtx", {"display": "none"}, T[101]); st("#igph", {"display": "inline"}, T[101]); sf("pop", T[101], -15)
to("#igs", {"y": 170, "duration": 0.32, "ease": "power3.inOut"}, T[106] - 0.12)
ft("#dmn", {"opacity": 0, "y": -60}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "back.out(1.6)"}, T[106] - 0.04); sf("ding", T[106] - 0.06, -13)
punch("#dmn", T[116], 1.04)

# împinge lent fiecare card; între două carduri din același split: whip (ieșire spre stânga)
SPLIT_ENDS = {round(b, 3) for m, a, b in MODES if m == "split"}
for cid, a, b in SPANS:
    js.append(f'tl.fromTo("#{cid}",{{scale:1}},{{scale:1.035,duration:{b - a:.3f},ease:"none",immediateRender:false}},{a:.3f});')
    if round(b, 3) not in SPLIT_ENDS:
        js.append(f'tl.to("#{cid}",{{x:-1150,filter:"blur(16px)",duration:0.16,ease:"power3.in"}},{b - 0.16:.3f});')

# ================================================================== VIDEO: față ↔ split
J_ = js.append
J_(f'tl.set(".cam",{{transformOrigin:"50% 36%",y:{HOOK_Y}}},0);')
J_('tl.set(".vw",{clipPath:"inset(0px 0px 0px 0px)"},0);')
J_('tl.fromTo(".cam",{scale:1.55,filter:"blur(14px)"},{scale:1,filter:"blur(0px)",duration:.5,ease:"expo.out"},0);')
sf("whoosh", 0.0, -9)
for (m, a, b) in MODES[1:]:
    t0 = a - 0.12
    if m == "split":
        J_(f'tl.to(".vw",{{clipPath:"inset({SEAM}px 0px 0px 0px)",duration:.42,ease:"power3.inOut"}},{t0:.3f});')
        J_(f'tl.to(".cam",{{y:{SPLIT_Y},scale:1,duration:.42,ease:"power3.inOut"}},{t0:.3f});')
        J_(f'tl.to("#seam",{{opacity:1,duration:.2}},{t0 + 0.3:.3f});')
    else:
        J_(f'tl.to("#seam",{{opacity:0,duration:.1}},{t0:.3f});')
        J_(f'tl.to(".vw",{{clipPath:"inset(0px 0px 0px 0px)",duration:.42,ease:"power3.inOut"}},{t0:.3f});')
        J_(f'tl.to(".cam",{{y:0,scale:1,duration:.42,ease:"power3.inOut"}},{t0:.3f});')
    sf("whoosh", t0, -10)
# tăieturile: încadrare alternată, ca să nu se vadă săritura (nu în primele 0,5 s după o schimbare de mod)
MCH = [a for _, a, _ in MODES[1:]]
alt = 0
for j in JUMPS:
    if any(-0.15 < j - a < 0.5 for a in MCH): continue
    alt ^= 1
    J_(f'tl.set(".cam",{{scale:{1.06 if alt else 1.0}}},{j:.3f});')
# punch-in-uri pe față: „stai”, „faza?”, „Câți”
for i, s in ((26, 1.07), (65, 1.12), (91, 1.1)):
    J_(f'tl.to(".cam",{{scale:{s},duration:.24,ease:"power2.out"}},{T[i] - 0.04:.3f});')
sf("whoosh", T[65] - 0.1, -9)
# întrebarea: vinietă roșie ușoară
ft("#fred", {"opacity": 0}, {"opacity": 0.45, "duration": 0.3}, T[91] - 0.05)
to("#fred", {"opacity": 0, "duration": 0.15}, MODES[5][2] - 0.15)

# ================================================================== HOOK pe perete: căutarea Google (DEMO)
def kick(t, k=1.035):
    J_(f'tl.fromTo(".cam",{{scale:1}},{{scale:{k},duration:.07,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},{t:.3f});')
    J_(f'tl.fromTo("#wtx",{{scale:1}},{{scale:{k + 0.02},duration:.07,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},{t:.3f});')
J_('tl.set("#wtx",{transformOrigin:"50% 30%"},0);')
ft("#gsw", {"opacity": 0, "y": -40, "scale": 1.08, "filter": "blur(12px)"}, {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.3, "ease": "expo.out"}, 0.02)
typewrite("#hq", "service auto Piatra Neamț", 0.12, 1.1)
for k in range(3):
    ft(f"#hr{k}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "expo.out"}, T[6] - 0.06 + k * 0.08)
kick(T[6] - 0.04, 1.03); sf("pop", T[6] - 0.06, -14)
punch("#gbar", T[3] - 0.02, 1.04)
to("#hr0", {"boxShadow": "0 0 0 4px #ff5470, 0 14px 34px rgba(255,84,112,0.3)", "duration": 0.2}, T[11] - 0.03)
ft("#hcur", {"opacity": 0, "x": 760, "y": 720}, {"opacity": 1, "x": 600, "y": 400, "duration": 0.7, "ease": "power2.out"}, T[10])
to("#hcur", {"x": 470, "y": 318, "duration": 0.5, "ease": "power2.inOut"}, T[13])
punch("#gbar", T[13] - 0.02, 1.04)
# click pe reclama concurenței: −1 CLIENT
ft("#hcur", {"scale": 1}, {"scale": 0.8, "duration": 0.06, "yoyo": True, "repeat": 1, "immediateRender": False}, T[21] - 0.04)
sf("tick", T[21] - 0.04, -9)
to("#hr0", {"backgroundColor": "rgba(255,84,112,0.14)", "duration": 0.1}, T[21] - 0.02)
ft("#m1", {"opacity": 0, "scale": 2.4, "rotation": -6, "filter": "blur(16px)"}, {"opacity": 1, "scale": 1, "rotation": -6, "filter": "blur(0px)", "duration": 0.26, "ease": "expo.out"}, T[21] + 0.04)
kick(T[21] + 0.06, 1.05); sf("stamp", T[21] + 0.02, -11); sf("boom", T[21] + 0.04, -17)
ft("#wred", {"opacity": 0}, {"opacity": 0.75, "duration": 0.08}, T[21] + 0.04); to("#wred", {"opacity": 0.32, "duration": 0.5}, T[21] + 0.2)
pop("#hcon", T[24] - 0.03, -15)
punch("#m1", T[24] - 0.03, 1.08)
# ieșirea: peretele se stinge pe „Dar”, tu revii în cadru
to("#wall", {"opacity": 0, "duration": 0.26}, HOOK_END - 0.2)
J_(f'tl.set("#wall",{{display:"none"}},{HOOK_END + 0.2:.3f});tl.set("#vwP",{{display:"none"}},{HOOK_END + 0.25:.3f});')
to("#vwP", {"opacity": 0, "duration": 0.15}, HOOK_END - 0.05)

# ================================================================== SUBTITRĂRILE tapos
def blocks_html(over=False):
    out = []
    for k, (lines, col) in enumerate(B):
        sp = modes[k] == "split"
        g = (GR_SP if sp else GR)[col]
        ls = []
        for li, (role, toks) in enumerate(lines):
            spans = "".join(f'<span class="tk t{k}_{li}_{j}{" hl" if o else ""}">{esc(t)}</span>' for j, (t, _, o) in enumerate(toks))
            ls.append(f'<div class="ln {role}">{spans}</div>')
        el = f'<div class="blk b{k}{" sp" if sp else ""}{" hk" if starts[k] < HOOK_END else ""}" style="--gr:{g};--g:{GLOW[col]}">{"".join(ls)}</div>'
        if over:
            if sp: continue
            out.append(el if k in FRONT else f'<div class="gw">{el}</div>')
        else:
            out.append(el)
    return "".join(out)

for k, (lines, col) in enumerate(B):
    t0 = max(0.0, starts[k] - 0.04)
    t1 = ends[k]
    J_(f'tl.set(".b{k}",{{display:"flex",opacity:1}},{t0:.3f});')
    for li, (role, toks) in enumerate(lines):
        for j, (t, ix, o) in enumerate(toks):
            tt = max(0.02, T[ix])
            sel = f".t{k}_{li}_{j}"
            if role == "mare":
                J_(f'tl.fromTo("{sel}",{{opacity:0,scale:1.14,y:10,filter:"blur(22px) brightness(.6)"}},'
                   f'{{opacity:1,scale:1,y:0,filter:"blur(0px) brightness(1)",duration:.38,ease:"power3.out"}},{tt - 0.03:.3f});')
            else:
                J_(f'tl.fromTo("{sel}",{{opacity:0,y:8,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.2,ease:"power2.out"}},{max(0.0, tt - 0.02):.3f});')
    if k + 1 < len(B):
        J_(f'tl.to(".b{k}",{{opacity:0,filter:"blur(8px)",duration:.08,ease:"power1.in"}},{t1 - 0.05:.3f});')
        J_(f'tl.set(".b{k}",{{filter:"blur(0px)",display:"none"}},{t1 + 0.04:.3f});')

CSS = """
@font-face{font-family:"Inter";src:url("assets/fonts/Inter.ttf") format("truetype");font-weight:100 900}
@font-face{font-family:"Montserrat";src:url("assets/fonts/Montserrat-VariableFont_wght.ttf") format("truetype");font-weight:100 900}
@font-face{font-family:"MontI";src:url("assets/fonts/Montserrat-Italic-VariableFont_wght.ttf") format("truetype");font-weight:100 900;font-style:italic}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;font-family:"SF Pro Display",-apple-system,"Helvetica Neue",sans-serif;color:#0B0F17}
#root{position:relative;width:1080px;height:1920px;overflow:hidden}
#bgz{position:absolute;inset:0;z-index:0}
.beat{position:absolute;inset:0;transform-origin:50% 25%;z-index:2}
.abs{position:absolute}
.lg{width:1em;height:1em;vertical-align:-0.14em;flex:none}
.vw{position:absolute;inset:0;overflow:hidden}
#vwA{z-index:3}#vwP{z-index:5}#vwB{z-index:10}
.cam{position:absolute;left:0;top:0;width:1080px;height:1920px}
#seam{position:absolute;left:0;right:0;top:958px;height:3px;background:#cdd3e0;opacity:0;z-index:6}
#fred{position:absolute;inset:0;z-index:6;opacity:0;background:radial-gradient(ellipse 80% 70% at 50% 42%,transparent 50%,rgba(255,40,70,.55) 100%)}
#under{position:absolute;inset:0;z-index:7}#over{position:absolute;inset:0;z-index:15}
.gw{position:absolute;inset:0;opacity:.7}
#over .blk:before{display:none}
/* --- blocurile tapos (ca la SEO) --- */
.blk{position:absolute;left:50px;right:50px;top:1196px;display:none;flex-direction:column;align-items:center;opacity:0;text-align:center;
  isolation:isolate;font-family:"Inter",sans-serif}
.blk:before{content:"";position:absolute;left:-40px;right:-40px;top:-50px;bottom:-60px;z-index:-1;
  background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,.42) 0%,rgba(0,0,0,.22) 45%,rgba(0,0,0,0) 72%)}
.ln{display:flex;flex-wrap:nowrap;justify-content:center;align-items:baseline;white-space:nowrap}
.mic{font-size:58px;font-weight:700;color:#fff;letter-spacing:-1.4px;line-height:1.05;gap:0 14px;
  text-shadow:0 0 2px rgba(0,0,0,.6),0 2px 14px rgba(0,0,0,.6)}
.mare{font-size:118px;font-weight:900;letter-spacing:-5px;line-height:.96;margin-top:-4px;gap:0 24px}
.mare .tk,.hl{background:var(--gr);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 0 1.5px rgba(0,0,0,.55)) drop-shadow(0 4px 12px rgba(0,0,0,.45)) drop-shadow(0 0 26px rgba(var(--g),.5));padding:0 4px}
.mic .hl{font-weight:900;text-shadow:none;padding:0 2px}
.tk{display:inline-block;opacity:0}
.blk.hk{top:1290px}
.blk.sp{top:790px}
.blk.sp:before{display:none}
.blk.sp .mic{color:#0B0F17;text-shadow:0 0 1px rgba(255,255,255,.9)}
.blk.sp .mare .tk,.blk.sp .hl{filter:drop-shadow(0 6px 14px rgba(var(--g),.28))}
.blk.sp .mare{font-size:106px}
/* --- hook pe perete: căutarea Google --- */
#wall{position:absolute;inset:0;z-index:4}
.wbg{position:absolute;inset:0;background:radial-gradient(560px 420px at 10% 6%,rgba(25,228,248,.22),transparent 70%),
  radial-gradient(620px 500px at 94% 32%,rgba(136,40,222,.24),transparent 70%),
  linear-gradient(180deg,#0B0F17 0%,#0B0F17 9%,rgba(11,15,23,.93) 12%,rgba(11,15,23,.9) 35%,rgba(11,15,23,.74) 60%,rgba(11,15,23,.5) 85%,rgba(11,15,23,.4) 100%)}
.wred{position:absolute;inset:0;background:radial-gradient(ellipse 75% 65% at 50% 40%,transparent 45%,rgba(255,40,70,.6) 100%);opacity:0}
#wtx{position:absolute;inset:0}
#gsw{position:absolute;left:96px;right:96px;top:156px;border-radius:30px;background:#fff;padding:20px 24px 18px;opacity:0;
  box-shadow:0 30px 80px rgba(0,0,0,.5),0 0 0 1px rgba(255,255,255,.4)}
.gbar{display:flex;align-items:center;gap:16px;border:2px solid #dfe2ea;border-radius:40px;padding:0 24px;height:74px;font-size:34px;font-weight:500}
.gbar .lg{font-size:40px}
.gbar .cur{display:inline-block;width:3px;height:38px;background:#3C6CF0;margin-left:-10px}
.hres{margin-top:12px;display:flex;flex-direction:column;gap:10px}
.hr{border-radius:18px;padding:12px 18px;border:1px solid #eef0f4;opacity:0;position:relative}
.hr .sp1{font-size:21px;font-weight:800;color:#0B0F17}
.hr .dm{display:inline-block;width:230px;height:16px;border-radius:8px;background:#d5d9e2;margin-left:14px;vertical-align:-1px}
.hr .tt{display:block;font-size:31px;color:#1a0dab;font-weight:650;margin-top:6px}
.hr .ds{display:block;font-size:21px;color:#5f6368;margin-top:4px}
.hr.skl i{display:block;height:16px;border-radius:8px;background:#e6e9f2;margin:6px 0}
.hr.skl i:nth-child(1){width:38%}.hr.skl i:nth-child(2){width:82%;height:22px;background:#d9def0}.hr.skl i:nth-child(3){width:64%}
.hcon{position:absolute;right:16px;top:12px;font-style:normal;font-size:22px;font-weight:900;color:#fff;background:#ff3b55;border-radius:14px;padding:5px 14px;opacity:0}
#gsw .demo{bottom:auto;top:30px;right:30px}
.m1{position:absolute;right:66px;top:446px;font-family:"MontI";font-style:italic;font-weight:900;font-size:124px;letter-spacing:-5px;line-height:1;
  color:#ff3b55;opacity:0;text-shadow:0 0 40px rgba(255,59,85,.8),0 6px 0 rgba(11,15,23,.6);white-space:nowrap}
.cursor{left:0;top:0;width:54px;height:70px;opacity:0;z-index:5;filter:drop-shadow(0 6px 10px rgba(0,0,0,.4))}
.cursor-svg{width:54px;height:70px}
/* --- carduri --- */
.demo{position:absolute;right:24px;bottom:18px;font-style:normal;font-size:18px;font-weight:800;letter-spacing:2px;color:#6b7385;border:2px solid #c9ceda;border-radius:10px;padding:2px 8px}
.pn{left:90px;width:900px;top:168px;height:590px;border-radius:32px;background:#fff;box-shadow:0 28px 64px rgba(11,15,23,0.13);overflow:hidden}
.pnh{display:flex;align-items:center;gap:14px;padding:22px 30px;font-size:38px;border-bottom:1px solid #eef0f4}.pnh b{font-weight:800}
.stepc{left:90px;top:168px;width:76px;height:76px;border-radius:50%;display:flex;align-items:center;justify-content:center;z-index:3;
  font-family:"Inter";font-size:42px;font-weight:900;color:#fff;background:linear-gradient(135deg,#19E4F8,#3C6CF0 52%,#8828DE);box-shadow:0 10px 26px rgba(60,108,240,.35)}
/* telefonul */
.phone{width:330px;height:600px;border-radius:50px;background:#0B0F17;padding:9px;box-shadow:0 30px 70px rgba(11,15,23,0.28)}
.scr{position:relative;width:312px;height:582px;border-radius:42px;overflow:hidden;background:#0d1b3d}
.scr img{position:absolute;left:0;top:0;width:312px}
#ph1{left:200px;top:160px}
.waring{position:absolute;left:22px;top:434px;width:272px;height:46px;border-radius:24px;opacity:0;
  box-shadow:0 0 0 5px #C6FF3A,0 0 34px rgba(198,255,58,.9)}
.fchip{left:600px;display:flex;align-items:center;gap:12px;font-size:34px;font-weight:800;background:#fff;border-radius:24px;padding:16px 24px;
  box-shadow:0 16px 40px rgba(11,15,23,0.12);opacity:0;white-space:nowrap}
.fchip .lg{font-size:38px}
#fc0{top:220px}#fc1{top:330px}
.vis{left:600px;top:470px;font-size:40px;font-weight:900;opacity:0;z-index:4;transform-origin:30% 50%}
.vg{display:inline-flex;align-items:center;gap:10px;background:#eef0f5;color:#6b7385;border-radius:30px;padding:14px 26px;box-shadow:0 12px 30px rgba(11,15,23,.14)}
.vc{display:none;align-items:center;gap:12px;color:#fff;border-radius:30px;padding:14px 28px;background:linear-gradient(110deg,#12C8E0,#3C6CF0 50%,#8828DE);
  box-shadow:0 14px 36px rgba(60,108,240,.45)}
.vc .lg{font-size:44px}
/* 2 */
#k2 .stepc{left:60px}
#pg{left:150px;width:840px;transform-origin:30% 40%}
.sb{margin:20px 28px 6px;border:2px solid #dfe2ea;border-radius:40px;padding:12px 26px;font-size:34px;min-height:70px;display:flex;align-items:center}
.sb .q{border-radius:10px;padding:0 4px}
.cur{display:inline-block;width:3px;height:36px;background:#3C6CF0;margin-left:4px}
.res{padding:8px 28px}
.adr{border-radius:20px;padding:14px 20px;margin-top:6px;opacity:0;border:1px solid #eef0f4}
.adt b{font-size:22px;font-weight:800}
.adu{display:flex;align-items:center;gap:10px;margin-top:6px;font-size:24px;color:#202124}
.adu img{width:34px;height:34px;border-radius:50%;background:#0d1b3d;padding:5px}
.adh{font-size:36px;color:#1a0dab;font-weight:650;margin-top:6px}
.add{font-size:25px;color:#4d5156;margin-top:4px}
.sk{margin-top:16px;padding:0 20px;opacity:0}.sk i{display:block;height:18px;border-radius:9px;background:#e6e9f2;margin:10px 0}.sk i:first-child{width:46%}.sk i:last-child{width:80%;height:24px}
#ph2{left:620px;top:160px;opacity:0}
.mark{position:absolute;left:16px;top:106px;width:164px;height:40px;border-radius:8px;background:rgba(198,255,58,.42);
  box-shadow:0 0 0 3px #C6FF3A;transform-origin:0 50%;opacity:0}
.arr{left:440px;top:330px;width:240px;height:160px;z-index:3}
/* 3 */
.ctop{display:flex;align-items:center;justify-content:space-between;padding:18px 36px 6px}
.ctop span{font-size:36px;font-weight:800}
.ctot{font-family:"Inter";font-size:100px;font-weight:900;letter-spacing:-4px;line-height:1;min-width:120px;text-align:right}
.crows{padding:4px 30px;display:flex;flex-direction:column;gap:12px}
.rq{position:relative;display:flex;align-items:center;gap:22px;border-radius:24px;padding:10px 24px;background:#F6F7FA}
.ci{display:flex;width:58px;height:58px;border-radius:18px;align-items:center;justify-content:center;background:#fff;font-size:44px;box-shadow:0 6px 16px rgba(11,15,23,.08)}
.ico{width:40px;height:40px}
.rq b{font-size:40px;font-weight:800}
.rqn{margin-left:auto;font-style:normal;font-family:"Inter";font-size:54px;font-weight:900;letter-spacing:-1px}
.plus{position:absolute;right:110px;top:10px;font-style:normal;font-family:"Inter";font-size:40px;font-weight:900;color:#22B35E;opacity:0}
.lei{position:absolute;left:0;right:0;bottom:24px;margin:0 auto;width:fit-content;display:flex;align-items:center;gap:18px;border-radius:26px;
  padding:10px 26px;background:#fff;border:1px solid #e3e6ee;opacity:0;font-size:34px;font-weight:800}
.coin{display:inline-flex;width:64px;height:64px;border-radius:50%;align-items:center;justify-content:center;font-size:24px;font-weight:900;color:#7a5200;
  background:radial-gradient(circle at 35% 30%,#FFE58A,#F2B634 70%);box-shadow:inset 0 -3px 0 rgba(0,0,0,.12)}
.la{display:block;width:70px;height:6px;border-radius:3px;background:linear-gradient(90deg,#12C8E0,#3C6CF0,#8828DE);position:relative}
.la:after{content:"";position:absolute;right:-4px;top:-8px;border-left:16px solid #8828DE;border-top:11px solid transparent;border-bottom:11px solid transparent}
.lc{font-size:38px;font-weight:900;background:linear-gradient(110deg,#12C8E0,#3C6CF0 50%,#8828DE);-webkit-background-clip:text;background-clip:text;color:transparent}
/* 4 */
.x10{position:absolute;left:40px;top:40px;font-family:"Inter";font-size:230px;font-weight:900;letter-spacing:-10px;line-height:1;opacity:0}
.bars{position:absolute;right:70px;bottom:44px;display:flex;align-items:flex-end;gap:46px}
.bcol{display:flex;flex-direction:column;align-items:center;gap:12px}
.bcol span{font-size:30px;font-weight:800;color:#6b7385}
#lsc{color:#0B0F17}
.bar{width:130px;height:0;border-radius:20px 20px 8px 8px;transform-origin:50% 100%}
.bar.inv{background:#9aa3b8}
.bar.sc{background:linear-gradient(180deg,#19E4F8,#3C6CF0 52%,#8828DE);box-shadow:0 18px 40px rgba(60,108,240,0.3)}
.cl1{left:44px;top:330px;display:flex;align-items:center;gap:14px;font-size:32px;font-weight:800;opacity:0}
.cl1 img{width:56px;height:56px;border-radius:14px;box-shadow:0 8px 20px rgba(60,108,240,.25)}
.luna{left:44px;top:420px;font-size:40px;font-weight:900;border-radius:22px;padding:12px 24px;background:rgba(60,108,240,0.08);opacity:0}
/* 5 */
.dmn{left:110px;right:110px;top:168px;display:flex;gap:18px;align-items:center;background:#fff;border-radius:26px;padding:18px 24px;opacity:0;
  box-shadow:0 20px 50px rgba(11,15,23,0.14);border:1px solid #eef0f4;z-index:2}
.fsl{width:70px;height:70px;border-radius:50%;object-fit:contain;background:#fff;border:1px solid #eee;flex:none}.dmn b{font-size:24px}.dmn p{font-size:30px;line-height:1.25}
.igs{left:110px;right:110px;top:180px;height:410px;border-radius:34px;background:#fff;padding:18px 32px;overflow:hidden;box-shadow:0 30px 70px rgba(11,15,23,0.16);opacity:0}
.igt{text-align:center;font-size:30px;font-weight:800;padding-bottom:14px;border-bottom:1px solid #eee;margin-bottom:18px}
.igc{display:flex;align-items:center;gap:16px;height:96px;opacity:0}.igc b{font-size:24px}
.igc p{font-family:"Inter";font-size:46px;font-weight:900;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);-webkit-background-clip:text;background-clip:text;color:transparent}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:56px;height:56px;font-size:22px;flex:none;background:linear-gradient(135deg,#3C6CF0,#8828DE)}
.igin{position:absolute;left:22px;right:22px;bottom:24px;display:flex;align-items:center;gap:14px}
.igf{flex:1;border:2px solid #dfe2ea;border-radius:36px;padding:14px 22px;font-size:29px}.igf .ph{color:#8e8e8e}.igf .on{font-weight:900}
.postb{font-size:28px;color:#0095f6;opacity:0.4}
"""

HRES = ('<div class="hr" id="hr0"><span class="sp1">Sponsorizat</span><span class="dm"></span>'
        '<span class="tt">Service auto în Piatra Neamț · programare azi</span>'
        '<span class="ds">Diagnoză, revizie, ITP. Sună acum.</span><i class="hcon" id="hcon">concurentul</i></div>'
        '<div class="hr skl" id="hr1"><i></i><i></i><i></i></div>'
        '<div class="hr skl" id="hr2"><i></i><i></i></div>')
WALL = ('<div id="wall"><div class="wbg"></div><div class="wred" id="wred"></div><div id="wtx">'
        f'<div id="gsw"><div class="gbar" id="gbar">{GOO}<span id="hq"></span><i class="cur"></i></div>'
        f'<div class="hres">{HRES}</div>{DEMO}</div>'
        '<div class="m1" id="m1">−1 client</div>'
        f'<div class="cursor abs" id="hcur">{CURSOR}</div></div></div>')
body = [f'<div id="bgz" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0"></div>', *clips,
        f'<div class="vw" id="vwA"><video id="bg" class="cam" src="assets/cut.mp4" muted playsinline data-start="0" data-media-start="0" '
        f'data-duration="{DUR}" data-track-index="1"></video></div>',
        WALL,
        f'<div class="vw" id="vwP"><video id="person" class="cam" src="assets/person.webm" muted playsinline data-start="0" data-media-start="0" '
        f'data-duration="{HOOK_END + 0.5:.3f}" data-track-index="4"></video></div>',
        '<div id="seam"></div><div id="fred"></div>',
        f'<div id="under">{blocks_html()}</div>',
        f'<div class="vw" id="vwB"><video id="hands" class="cam" src="assets/hands.webm" muted playsinline data-start="0" data-media-start="0" '
        f'data-duration="{DUR}" data-track-index="2"></video></div>',
        f'<div id="over">{blocks_html(True)}</div>']
HTML = f"""<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<style>{CSS}
{FS_CSS}
</style></head><body>{SVG_DEFS}
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="30" data-width="1080" data-height="1920">
{chr(10).join(body)}
</div>
<script src="vendor/gsap.min.js"></script>
<script>
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>"""
(C / "index.html").write_text(HTML)
ids = re.findall(r'id="([^"]+)"', HTML)
dup = sorted({i for i in ids if ids.count(i) > 1})
assert not dup, f"id-uri duble: {dup}"
theme = set(re.findall(r'\.([a-zA-Z][\w-]*)', FS_CSS))
mine = {c for cl in re.findall(r'class="([^"]+)"', HTML) for c in cl.split()}
clash = sorted((theme & mine) - {"fsedge", "fsg", "clip"})
print("clase comune cu tema:", clash)
(P / "edit/sfx_cues.json").write_text(json.dumps([{"sfx": a, "t": t, "db": d} for a, t, d in sorted(sfx, key=lambda x: x[1])], indent=0))
short = [(k, round(ends[k] - starts[k], 2)) for k in range(len(B)) if ends[k] - starts[k] < 0.35]
print("durata", DUR, "blocuri", len(B), "carduri", len(clips), "sfx", len(sfx))
print("moduri", MODES)
print("blocuri scurte (<0,35 s):", short)
