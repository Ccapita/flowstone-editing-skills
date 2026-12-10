"""DRAFT 1 · ERP-ul pe care îl întrebi ca pe un om (mie 2 dec), tapos + white, pornit din
content/2026-11-25-seo-aeo-geo/comp2/gen.py (copia: gen_seo_base.py); hook-ul pe perete și CTA-ul ca la GOOGLE (26 nov).
- Față: hook-ul cu bara de chat a ERP-ului pe perete (întrebarea se tastează, DEMO), „Dar stai puțin…”, „Dar care este faza?”, întrebarea.
- Split: placa albă cu carduri sus (y 150–770), tu sub cusătura de la y 960, blocurile navy deasupra cusăturii.
  chatul cu 3 clienți neplătiți · 1 sursele SmartBill / e-mail / SPV legate de răspuns, tabelul tăiat · 2 WhatsApp scris de AI
  + „Trimite” · 3 rezumatul de dimineață pe telefon · comentariul ERP → mesajul în privat. Toate ecranele: DEMO, date inventate.
Intrări: ../edit/cut.json, ../edit/edl.json, assets/{cut.mp4,person.webm,hands.webm,logos/}. Ieșiri: index.html,
../edit/sfx_cues.json.   Rulare: python3 comp/gen.py"""
import json, re, html, sys
from pathlib import Path

sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-glass/scripts")
sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-white/scripts")
from fs_theme_white import FS_CSS, SVG_DEFS

C = Path(__file__).resolve().parent
P = C.parent
CUT = json.loads((P / "edit/cut.json").read_text())
W_ = CUT["words"]
DUR = CUT["duration"]
T = [w["start"] for w in W_]
TE = [w["end"] for w in W_]
EXPECT = {0: "Cine", 6: "facturile?", 7: "Asta", 10: "ERP-ului,", 11: "ca", 16: "chiar", 18: "răspunde.", 19: "Dar", 20: "stai",
          28: "Unu.", 31: "din", 37: "facturi", 39: "SmartBill,", 41: "e-mail", 46: "SPV,", 47: "fără", 52: "tabele.", 53: "Doi.",
          56: "întârzie", 57: "îi", 62: "WhatsApp", 63: "politicos.", 64: "Tu", 66: "apeși,", 67: "trimite.", 68: "Dar", 71: "faza?",
          72: "Trei,", 76: "în", 78: "dimineață", 79: "îți", 86: "Ce", 88: "intrat,", 91: "ieșit", 95: "stoc", 96: "se", 99: "Cât",
          101: "pierzi", 108: "Scrie", 109: "ERP", 110: "și-ți", 111: "trimit", 112: "gratis", 114: "lista", 119: "la", 120: "firma"}
for i, t in EXPECT.items():
    assert W_[i]["word"] == t, f"ancora {i}: aștept {t!r}, am {W_[i]['word']!r}"

# ---------------------------------------------------------------- moduri (față / split), pe începutul blocurilor
def m0(i): return round(T[i] - 0.04, 3)
MODES = [("face", 0.0, m0(7)), ("split", m0(7), m0(19)), ("face", m0(19), m0(28)), ("split", m0(28), m0(68)),
         ("face", m0(68), m0(72)), ("split", m0(72), m0(99)), ("face", m0(99), m0(108)), ("split", m0(108), DUR)]
def mode_at(t):
    for m, a, b in MODES:
        if a <= t < b: return m
    return MODES[-1][0]
# tăieturile, pe timeline-ul tăiat (măsurate pe voice.wav: concat-ul adaugă până la 0,07 s de umplutură)
JUMPS = [2.700, 9.240, 10.780, 16.213, 19.948, 21.389, 22.689, 23.990, 27.264, 30.826]
SEAM = 960
HOOK_END = MODES[0][2]
HOOK_Y = 160                           # în hook cobori 160 px: deasupra capului rămâne perete pentru bara de chat
SPLIT_Y = 640                          # ochii (y ≈ 680 în cut.mp4) ajung la y ≈ 1320, capul sub cusătură

# ---------------------------------------------------------------- culori (ca la SEO / GOOGLE) + verdele WhatsApp
GR = {
    "rosu": "linear-gradient(100deg,#FF2D3A 0%,#FF6A1F 55%,#FFB020 100%)",
    "lime": "linear-gradient(100deg,#F4FF4A 0%,#C6FF3A 50%,#7CF04A 100%)",
    "fs": "linear-gradient(110deg,#19E4F8 0%,#3C6CF0 52%,#B04BFF 100%)",
    "wa": "linear-gradient(100deg,#7CF5A6 0%,#25D366 50%,#1DAA61 100%)",
}
GR_SP = {**GR,
         "lime": "linear-gradient(100deg,#5CCB1E 0%,#22B35E 60%,#139A5A 100%)",
         "fs": "linear-gradient(110deg,#12C8E0 0%,#3C6CF0 50%,#8828DE 100%)",
         "wa": "linear-gradient(100deg,#25D366 0%,#1DAA61 55%,#128C7E 100%)"}
GLOW = {"rosu": "255,90,40", "lime": "200,255,60", "fs": "70,140,255", "wa": "37,211,102"}

# ---------------------------------------------------------------- blocurile: 2–3 cuvinte (max 4)
def tx(i):
    w = W_[i]["word"]
    return w.rstrip(".,:") if not w.endswith("?") else w
def mic(*ix, hl=()): return ("mic", [(tx(i), i, "hl" if i in hl else "") for i in ix])
def mare(*ix, txt=None): return ("mare", [((txt or {}).get(i, tx(i)), i, "") for i in ix])
B = [
    ([mic(0, 1, 2, 3, hl=(3,))], "rosu"),            # Cine nu mi-a plătit
    ([mic(4, 5), mare(6)], "rosu"),                   # luna asta / facturile?
    ([mic(7, 8, 9), mare(10)], "fs"),                 # Asta îi scriu / ERP-ului
    ([mic(11, 12, 13, hl=(13,))], "lime"),            # ca unui om
    ([mic(14, 15)], "lime"),                          # și, sincer
    ([mic(16, 17), mare(18)], "lime"),                # chiar îmi / răspunde
    ([mic(19, 20, 21)], "lime"),
    ([mic(22, 23, hl=(23,))], "lime"),
    ([mic(24, 25, 26, 27)], "lime"),
    ([mic(28), mare(29, 30)], "fs"),                  # Unu / Îți răspunde
    ([mic(31, 32)], "lime"),
    ([mic(33, 34, 35, 36)], "lime"),
    ([mic(37, 38), mare(39)], "fs"),                  # facturi din / SmartBill
    ([mic(40, 41, hl=(41,))], "fs"),
    ([mic(42, 43, 44)], "lime"),
    ([mic(45), mare(46)], "fs"),                      # în / SPV
    ([mic(47, 48, 49)], "rosu"),
    ([mic(50, 51, 52, hl=(52,))], "rosu"),            # tu prin tabele
    ([mic(53, 54, 55)], "rosu"),                      # Doi. Clientul care
    ([mare(56)], "rosu"),                             # întârzie
    ([mic(57, 58, 59, 60)], "wa"),
    ([mic(61), mare(62)], "wa"),                      # pe / WhatsApp
    ([mare(63)], "lime"),                             # politicos
    ([mic(64, 65, 66)], "wa"),
    ([mare(67)], "wa"),                               # trimite
    ([mic(68, 69, 70), mare(71)], "lime"),            # Dar care este / faza?
    ([mic(72, 73, 74), mare(75)], "fs"),              # Trei, cea mai / importantă
    ([mic(76, 77), mare(78)], "fs"),                  # în fiecare / dimineață
    ([mic(79, 80, 81, 82)], "fs"),
    ([mic(83, 84, 85, hl=(85,))], "fs"),              # ziua de ieri
    ([mic(86, 87, 88, hl=(88,))], "lime"),            # Ce a intrat
    ([mic(89, 90, 91, hl=(91,))], "rosu"),            # ce a ieșit
    ([mic(92, 93, 94), mare(95)], "fs"),              # și cu ce / stoc
    ([mic(96, 97, 98)], "fs"),
    ([mic(99, 100, 101, hl=(101,))], "rosu"),         # Cât timp pierzi
    ([mic(102), mare(103)], "rosu"),                  # pe / săptămână
    ([mic(104, 105, 106), mare(107)], "rosu"),        # căutând o simplă / factură?
    ([mic(108), mare(109)], "fs"),                    # Scrie / ERP
    ([mic(110, 111), mare(112)], "lime"),             # și-ți trimit / gratis
    ([mic(113, 114, 115, 116)], "lime"),              # cu lista cu ce
    ([mic(117, 118, hl=(118,))], "lime"),             # putem lega
    ([mic(119), mare(120, 121)], "fs"),               # la / firma ta
]
for lines, _ in B:
    assert sum(len(toks) for _, toks in lines) <= 4, f"bloc prea lung: {lines}"
FRONT = {0, 1, 25, 34, 35, 36}         # hook-ul, „faza?” și întrebarea: complet în față, fără mâini peste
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
def light(sel, t):
    to(sel, {"opacity": 1, "scale": 1, "filter": "blur(0px)", "duration": 0.2, "ease": "back.out(2)"}, t)
def typewrite(sel, text, t, dur, db=-22, step=0.09):
    js.append(f"(function(){{const o={{n:0}};const el=document.querySelector({J(sel)});const s={J(text)};"
              f"tl.to(o,{{n:s.length,duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{t:.3f});}})();")
    k = 0
    while k * step < dur - 0.03:
        sf("tick", t + k * step, db); k += 1
def esc(s): return html.escape(s)
FSM = '<img class="fsm" src="assets/logos/flowstone.png"/>'
WAI = '<img class="lg" src="assets/logos/whatsapp.svg"/>'
DEMO = '<i class="demo">DEMO</i>'
CURSOR = ('<svg viewBox="0 0 28 36" class="cursor-svg"><path d="M2 2 L2 28 L9 21.5 L13.6 33 L18.4 31 L13.8 19.8 L23 19.8 Z" '
          'fill="#fff" stroke="#0B0F17" stroke-width="2.4" stroke-linejoin="round"/></svg>')
SEND = '<svg viewBox="0 0 24 24"><path d="M3.4 20.4 21 12 3.4 3.6 3.4 10.2 15 12 3.4 13.8Z" fill="#fff"/></svg>'
MAIL = ('<svg viewBox="0 0 48 48" class="mi"><rect x="5" y="10" width="38" height="28" rx="6" fill="none" stroke="#3C6CF0" stroke-width="3.6"/>'
        '<path d="M7.5 13.5 24 26 40.5 13.5" fill="none" stroke="#3C6CF0" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"/></svg>')
CLIENTS = [("Alfa SRL", "4.850 lei", "23 de zile"), ("Beta SRL", "2.310 lei", "12 zile"), ("Gama SRL", "1.180 lei", "6 zile")]

# ================================================================== CARDURILE (doar în split, pe placa albă, y 150–770)
SPL = [(a, b) for m, a, b in MODES if m == "split"]
c0, c1 = SPL[0]
c2, c3, c4 = SPL[1][0], round(T[53] - 0.1, 3), SPL[1][1]
c5, c6 = SPL[2]
c7, c8 = SPL[3]

# 0. chatul cu ERP-ul: întrebarea → „scrie…” → 3 clienți neplătiți (DEMO)
rows = "".join(f'<div class="ar" id="ar{k}"><span class="an">{n}</span><span class="am">{a}</span><span class="ad d{k}">{d}</span></div>'
               for k, (n, a, d) in enumerate(CLIENTS))
clip("k1", c0, c1,
     f'<div class="pn fsedge abs" id="pc1"><div class="pnh">{FSM}<b>ERP-ul tău</b></div>'
     '<div class="ub" id="ub1">Cine nu mi-a plătit luna asta facturile?</div>'
     '<div class="dots" id="dots"><i id="dt0"></i><i id="dt1"></i><i id="dt2"></i></div>'
     f'<div class="ans" id="ans"><p class="at">3 clienți nu au plătit în noiembrie:</p>{rows}'
     '<div class="tot" id="tot">Total neîncasat <b>8.340 lei</b></div></div>' + DEMO + '</div>')
enter("#pc1", c0 + 0.02)
ft("#ub1", {"opacity": 0, "y": -50, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.34, "ease": "back.out(1.6)"}, c0 + 0.08)
ft("#dots", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.2}, T[11] - 0.04); sf("pop", T[11] - 0.04, -20)
for k in range(3):
    ft(f"#dt{k}", {"y": 0}, {"y": -12, "duration": 0.2, "yoyo": True, "repeat": 9, "ease": "sine.inOut", "immediateRender": False}, T[11] + k * 0.1)
A0 = T[16] - 0.06                       # răspunsul aterizează pe „chiar îmi răspunde”, nu pe ultimul cuvânt
to("#dots", {"opacity": 0, "duration": 0.1}, A0 - 0.08)
ft("#ans", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "expo.out"}, A0)
for k in range(3):
    ft(f"#ar{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.22, "ease": "power2.out"}, A0 + 0.1 + k * 0.12)
    sf("pop", A0 + 0.1 + k * 0.12, -19)
pop("#tot", T[18] - 0.02, -15)
punch("#ar0", T[18] + 0.25, 1.04)

# 1. sursele: SmartBill · e-mail · SPV se aprind pe cuvântul lor și se leagă de răspuns; tabelul gri primește ✕
TILES = [("sb", '<img class="tlg" src="assets/logos/smartbill.png"/>', "SmartBill", 39, 255),
         ("ml", MAIL, "e-mail", 41, 540),
         ("spv", '<img class="tlg wide" src="assets/logos/anaf.svg"/>', "SPV · ANAF", 46, 825)]
tiles = "".join(f'<div class="tile abs" id="tl_{k}" style="left:{x - 125}px"><div class="tli">{ic}</div><b>{lab}</b></div>'
                for k, ic, lab, _, x in TILES)
ENDX = {255: 440, 540: 540, 825: 640}
paths = ('<defs><linearGradient id="lng" gradientUnits="userSpaceOnUse" x1="200" y1="0" x2="880" y2="0">'
         '<stop offset="0" stop-color="#19E4F8"/><stop offset=".5" stop-color="#3C6CF0"/><stop offset="1" stop-color="#8828DE"/></linearGradient></defs>'
         + "".join(f'<path id="ln_{n}" d="M{x} 352 C{x} 410, {ENDX[x]} 400, {ENDX[x]} 478" pathLength="1" fill="none" stroke="url(#lng)" '
                   f'stroke-width="7" stroke-linecap="round" stroke-dasharray="1 1" stroke-dashoffset="1"/>'
                   f'<path id="pk_{n}" d="M{x} 352 C{x} 410, {ENDX[x]} 400, {ENDX[x]} 478" pathLength="1" fill="none" stroke="#3C6CF0" '
                   f'stroke-width="14" stroke-linecap="round" stroke-dasharray="0.001 0.2" stroke-dashoffset="0" opacity="0"/>'
                   for n, (k, _, _, _, x) in enumerate(TILES)))
CHIP = {0: "SmartBill", 1: "e-mail", 2: "SPV"}
mrows = "".join(f'<div class="mr"><span class="an">{n}</span><span class="am">{a}</span><span class="ad d{k}">{d}</span>'
                f'<i class="sch" id="sch{k}">{CHIP[k]}</i></div>' for k, (n, a, d) in enumerate(CLIENTS))
grid = "".join('<i></i>' for _ in range(5))
clip("k2", c2, c3,
     '<div class="stepc abs" id="sc1">1</div>' + tiles +
     f'<svg class="links abs" viewBox="0 0 1080 640">{paths}</svg>'
     f'<div class="mini fsedge abs" id="mini"><div class="mh">{FSM}<b>3 clienți nu au plătit</b></div>{mrows}{DEMO}</div>'
     f'<div class="xls abs" id="xls"><div class="xh">facturi_noiembrie_final (3).xlsx</div><div class="xg">{grid}</div>'
     '<b class="xx" id="xx">✕</b></div>')
enter("#mini", c2 + 0.02)
pop("#sc1", c2 + 0.1, None)
for k, _, _, i, _ in TILES:
    ft(f"#tl_{k}", {"opacity": 0, "y": 40}, {"opacity": 0.3, "y": 0, "scale": 0.92, "filter": "blur(2px)", "duration": 0.35, "ease": "expo.out"},
       c2 + 0.12 + 0.06 * ["sb", "ml", "spv"].index(k))
for n, (k, _, _, i, _) in enumerate(TILES):
    t = T[i] - 0.03
    light(f"#tl_{k}", t); punch(f"#tl_{k}", t + 0.05, 1.08); sf("pop", t, -15)
    ft(f"#ln_{n}", {"attr": {"stroke-dashoffset": 1}}, {"attr": {"stroke-dashoffset": 0}, "duration": 0.32, "ease": "power2.out"}, t + 0.05)
    ft(f"#pk_{n}", {"attr": {"opacity": 0, "stroke-dashoffset": 0}}, {"attr": {"opacity": 1, "stroke-dashoffset": -3}, "duration": c3 - t - 0.3, "ease": "none"}, t + 0.3)
    pop(f"#sch{n}", t + 0.36, -19)
    sf("tick", t + 0.36, -18)
# „fără să cauți tu prin tabele”: tabelul gri intră, primește ✕ și cade
XA = T[47] - 0.05
ft("#xls", {"opacity": 0, "x": 700, "rotation": 4}, {"opacity": 1, "x": 0, "rotation": -3, "duration": 0.34, "ease": "power3.out"}, XA)
to(",".join([f"#tl_{k}" for k, *_ in TILES] + ["#mini", ".links"]), {"opacity": 0.3, "duration": 0.2}, XA)
sf("whoosh", XA, -15)
ft("#xx", {"opacity": 0, "scale": 2.4, "rotation": -8}, {"opacity": 1, "scale": 1, "rotation": -8, "duration": 0.2, "ease": "expo.out"}, T[52] - 0.04)
sf("stamp", T[52] - 0.06, -12); sf("boom", T[52] - 0.04, -20)
ft("#k2", {"y": 0}, {"y": 12, "duration": 0.05, "yoyo": True, "repeat": 3, "immediateRender": False}, T[52] + 0.02)
to("#xls", {"y": 520, "rotation": 14, "opacity": 0, "duration": 0.3, "ease": "power2.in"}, T[52] + 0.2)

# 2. WhatsApp: mesajul scris de AI pentru Alfa SRL, apoi „Trimite” (DEMO)
MSG1 = "Bună ziua! Vă reamintim de factura nr. 1042, de 4.850 lei, scadentă de 23 de zile. "
MSG2 = "Mulțumim frumos!"
clip("k3", c3, c4,
     '<div class="stepc abs" id="sc2">2</div>'
     '<div class="wa abs" id="wa"><div class="wah"><span class="wav">A</span><div class="wan"><b>Alfa SRL</b><small>cont de firmă</small></div>'
     '<span class="aich" id="aich">✦ scris de AI</span></div>'
     '<div class="wab"><span class="wdate">AZI</span>'
     f'<div class="wout" id="wout">{esc(MSG1)}<span class="pol2">{esc(MSG2)}</span><em>09:14 <b class="wtk" id="wtk">✓✓</b></em></div></div>'
     '<div class="wac" id="wac"><div class="waf"><span id="wt1"></span><span id="wt2" class="pol"></span><i class="wcur"></i></div></div>'
     f'<div class="wsend" id="wsend">Trimite {SEND}</div><i class="demo dk">DEMO</i></div>'
     f'<div class="walg abs" id="walg">{WAI}</div>'
     f'<div class="cursor abs" id="hand">{CURSOR}</div>')
whip_in("#k3", c3); sf("whoosh", c3 - 0.05, -11)
pop("#sc2", c3 + 0.1, None)
st("#wsend", {"opacity": 0.35}, c3)
pop("#aich", T[57] - 0.08, -18)
typewrite("#wt1", MSG1, T[57], T[63] - 0.04 - T[57], -25)
typewrite("#wt2", MSG2, T[63] - 0.02, 0.32, -25)
ft("#walg", {"opacity": 0, "scale": 0.3, "rotation": -30}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.32, "ease": "back.out(2)"}, T[62] - 0.04)
sf("pop", T[62] - 0.04, -14)
to("#wt2", {"backgroundColor": "rgba(198,255,58,0.28)", "duration": 0.2}, T[63] + 0.3)
punch("#wac", T[63] + 0.3, 1.03)
# „Tu doar apeși «trimite»”: butonul se aprinde, cursorul vine, apasă pe „trimite”
to("#wsend", {"opacity": 1, "duration": 0.2}, T[64] - 0.05); punch("#wsend", T[64], 1.08)
ft("#hand", {"opacity": 0, "x": 1000, "y": 900}, {"opacity": 1, "x": 810, "y": 690, "duration": 0.55, "ease": "power2.out"}, T[65])
PR = T[67] - 0.05
ft("#hand", {"scale": 1}, {"scale": 0.8, "duration": 0.06, "yoyo": True, "repeat": 1, "immediateRender": False}, PR)
ft("#wsend", {"scale": 1}, {"scale": 0.88, "duration": 0.07, "yoyo": True, "repeat": 1, "immediateRender": False}, PR)
sf("tick", PR, -9); sf("whoosh", PR + 0.04, -13)
to("#wac", {"opacity": 0, "y": -30, "duration": 0.14}, PR + 0.05)
ft("#wout", {"opacity": 0, "y": 90, "scale": 0.86}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.5)"}, PR + 0.08)
to("#wtk", {"color": "#53BDEB", "duration": 0.15}, PR + 0.4)
to("#hand", {"opacity": 0, "duration": 0.2}, PR + 0.3)
to("#wsend", {"opacity": 0.35, "duration": 0.2}, PR + 0.3)

# 3. rezumatul de dimineață pe telefon: 07:29 → 07:30, notificarea, apoi 3 rânduri (DEMO)
SUM = [("in", "↓", "12.400 lei", "a intrat · 5 facturi încasate", "A intrat: 12.400 lei", 88),
       ("out", "↑", "3.150 lei", "a ieșit · 2 plăți", "A ieșit: 3.150 lei", 91),
       ("st", "!", "hârtie A4", "stocul ține 3 zile", "Stoc: hârtie A4, 3 zile", 95)]
nrows = "".join(f'<div class="nr" id="nr_{k}"><i class="ni {k}">{ic}</i>{esc(sh)}</div>' for k, ic, _, _, sh, _ in SUM)
sch = "".join(f'<div class="sm abs {k}" id="sm_{k}" style="top:{190 + n * 190}px"><i class="si">{ic}</i><div><b>{esc(v)}</b>'
              f'<span>{esc(lab)}</span></div></div>' for n, (k, ic, v, lab, _, _) in enumerate(SUM))
clip("k4", c5, c6,
     '<div class="stepc abs" id="sc3">3</div>'
     '<div class="phone abs" id="ph"><div class="scr"><i class="dawn" id="dawn"></i>'
     '<div class="pdate">miercuri, 2 decembrie</div><div class="ptime"><span id="tm0">07:29</span><span id="tm1">07:30</span></div>'
     f'<div class="nt" id="nt"><div class="nth">{FSM}<b>ERP</b><span>acum</span></div><p>Ziua de ieri, pe scurt</p>'
     f'<div class="ntx" id="ntx">{nrows}</div></div>{DEMO}</div></div>' + sch)
enter("#ph", c5 + 0.02)
pop("#sc3", c5 + 0.1, None)
st("#tm1", {"opacity": 0}, c5)
TD = T[78] - 0.03
ft("#dawn", {"opacity": 0}, {"opacity": 1, "duration": 0.6, "ease": "power2.out"}, TD)
st("#tm0", {"opacity": 0}, TD + 0.1); st("#tm1", {"opacity": 1}, TD + 0.1)
punch(".ptime", TD + 0.1, 1.08); sf("tick", TD + 0.1, -14)
NT = T[79] - 0.08                       # notificarea cade pe „îți trimite”
ft("#nt", {"opacity": 0, "y": -140, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.38, "ease": "back.out(1.4)"}, NT)
sf("ding", NT, -12)
punch("#nt", T[85] - 0.02, 1.04)
EX = T[86] - 0.12                       # se deschide pe „Ce a intrat”; telefonul se mută în stânga, rândurile mari ies în dreapta
ft("#ntx", {"height": 0}, {"height": 156, "duration": 0.32, "ease": "power3.out"}, EX)
to("#ph", {"x": -230, "duration": 0.42, "ease": "power3.inOut"}, EX)
sf("whoosh", EX, -15)
for k, *_ in SUM:
    st(f"#nr_{k}", {"opacity": 0.25}, c5)
for k, ic, v, lab, sh, i in SUM:
    t = T[i] - 0.04
    to(f"#nr_{k}", {"opacity": 1, "duration": 0.15}, t)
    ft(f"#sm_{k}", {"opacity": 0, "x": -260, "scale": 0.7}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.32, "ease": "back.out(1.6)"}, t)
    sf("pop", t, -14)
to("#sm_st", {"boxShadow": "0 0 0 5px #F2B634, 0 18px 44px rgba(242,182,52,0.4)", "duration": 0.2}, T[96] - 0.03)
punch("#sm_st", T[96] - 0.03, 1.06)

# 4. CTA: comentariul ERP → mesajul în privat, cu rândurile din DM
LIST = ["📄 SmartBill + e-Factura (SPV)", "💬 WhatsApp Business", "📦 Stoc și comenzi", "📧 Mailul firmei"]
lrows = "".join(f'<div class="lr" id="lr{k}">{esc(s)}</div>' for k, s in enumerate(LIST))
clip("k5", c7, c8,
     '<div class="igs abs fsedge" id="igs"><div class="igt">Comentarii</div>'
     '<div class="igc" id="ign"><span class="av">T</span><div><b>tu</b><p>ERP</p></div></div>'
     '<div class="igin"><span class="av">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span><span id="igtx" class="on"></span></div>'
     '<b class="postb" id="postb">Postează</b></div></div>'
     f'<div class="dm abs fsedge" id="dm"><div class="dmh"><img class="fsl" src="assets/logos/flowstone.png"/><div><b>flowstoneagy</b><small>mesaj în privat</small></div></div>'
     '<div class="bin" id="bi0">Uite ce legăm de obicei la un ERP 👇</div>'
     f'<div class="lst">{lrows}</div>'
     '<div class="bin" id="bi1">Spune-mi ce programe folosești și îți zic ce se poate lega la tine.</div></div>')
ft("#igs", {"opacity": 0, "y": 200}, {"opacity": 1, "y": 0, "duration": 0.38, "ease": "expo.out"}, c7 + 0.02)
st("#igph", {"display": "none"}, T[109] - 0.12); typewrite("#igtx", "ERP", T[109] - 0.1, 0.24)
ft("#postb", {"opacity": 0.4}, {"opacity": 1, "duration": 0.1}, T[109] + 0.2)
ft("#ign", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.26, "ease": "back.out(1.8)"}, T[110] - 0.02)
st("#igtx", {"display": "none"}, T[110] - 0.02); st("#igph", {"display": "inline"}, T[110] - 0.02); sf("pop", T[110] - 0.02, -15)
DMA = T[111] - 0.14                     # „și-ți trimit”: comentariile coboară, vine mesajul în privat
to("#igs", {"y": 300, "opacity": 0, "duration": 0.3, "ease": "power3.in"}, DMA)
ft("#dm", {"opacity": 0, "y": -80}, {"opacity": 1, "y": 0, "duration": 0.36, "ease": "back.out(1.5)"}, DMA + 0.12)
sf("ding", DMA + 0.1, -12)
pop("#bi0", T[111] + 0.05, None)
for k in range(len(LIST)):
    ft(f"#lr{k}", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "back.out(1.7)"}, T[114] - 0.04 + k * 0.2)
    sf("pop", T[114] - 0.04 + k * 0.2, -19)
pop("#bi1", T[119] - 0.05, -16)
punch("#dm", T[120], 1.03)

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
# tăieturile din interiorul unui mod: încadrare alternată, ca să nu se vadă săritura
MCH = [a for _, a, _ in MODES[1:]]
alt = 0
for j in JUMPS:
    if any(-0.15 < j - a < 0.5 for a in MCH): continue
    alt ^= 1
    J_(f'tl.set(".cam",{{scale:{1.06 if alt else 1.0}}},{j:.3f});')
# punch-in-uri pe față: „stai”, „faza?” (schimbarea de ritm), întrebarea
for t, s in ((T[20] - 0.04, 1.07), (T[71] - 0.06, 1.13), (T[99] + 0.12, 1.1)):
    J_(f'tl.to(".cam",{{scale:{s},duration:.24,ease:"power2.out"}},{t:.3f});')
sf("whoosh", T[71] - 0.1, -9)
ft("#fred", {"opacity": 0}, {"opacity": 0.4, "duration": 0.3}, T[101] - 0.05)
to("#fred", {"opacity": 0, "duration": 0.15}, MODES[6][2] - 0.15)

# ================================================================== HOOK pe perete: bara de chat a ERP-ului (DEMO)
def kick(t, k=1.035):
    J_(f'tl.fromTo(".cam",{{scale:1}},{{scale:{k},duration:.07,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},{t:.3f});')
    J_(f'tl.fromTo("#wtx",{{scale:1}},{{scale:{k + 0.02},duration:.07,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},{t:.3f});')
J_('tl.set("#wtx",{transformOrigin:"50% 30%"},0);')
ft("#cmp", {"opacity": 0, "y": -40, "scale": 1.08, "filter": "blur(12px)"}, {"opacity": 1, "y": 0, "scale": 1, "filter": "blur(0px)", "duration": 0.3, "ease": "expo.out"}, 0.02)
Q = "Cine nu mi-a plătit luna asta facturile?"
typewrite("#hq", Q, 0.08, T[6] + 0.24 - 0.08, -24, 0.11)
punch("#cmpt", T[3] - 0.02, 1.03)
SND = T[6] + 0.28                       # trimite după „facturile?”
ft("#sendb", {"scale": 1}, {"scale": 0.82, "duration": 0.07, "yoyo": True, "repeat": 1, "immediateRender": False}, SND)
to("#cmpg", {"opacity": 1, "duration": 0.16}, SND + 0.04)
to("#cmpt", {"color": "#ffffff", "borderColor": "rgba(0,0,0,0)", "y": -8, "duration": 0.16}, SND + 0.04)
st(".hcur", {"display": "none"}, SND + 0.04)
kick(SND + 0.04, 1.03); sf("pop", SND + 0.04, -13)   # fără whoosh: vine imediat cel de la față → split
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
/* --- blocurile tapos (ca la SEO / GOOGLE) --- */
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
/* --- hook pe perete: bara de chat --- */
#wall{position:absolute;inset:0;z-index:4}
.wbg{position:absolute;inset:0;background:radial-gradient(560px 420px at 10% 6%,rgba(25,228,248,.22),transparent 70%),
  radial-gradient(620px 500px at 94% 32%,rgba(136,40,222,.24),transparent 70%),
  linear-gradient(180deg,#0B0F17 0%,#0B0F17 9%,rgba(11,15,23,.93) 12%,rgba(11,15,23,.9) 35%,rgba(11,15,23,.74) 60%,rgba(11,15,23,.5) 85%,rgba(11,15,23,.4) 100%)}
#wtx{position:absolute;inset:0}
#cmp{position:absolute;left:70px;right:70px;top:162px;border-radius:34px;background:#fff;padding:20px 24px 24px;opacity:0;
  box-shadow:0 30px 80px rgba(0,0,0,.5),0 0 0 1px rgba(255,255,255,.4)}
.cmph{display:flex;align-items:center;gap:14px;font-size:32px;font-weight:800;margin-bottom:16px}
.cmph .fsm{width:50px;height:50px}
.cmpf{display:flex;align-items:flex-end;gap:18px}
#cmpt{flex:1;min-height:162px;border:2px solid #dfe2ea;border-radius:30px;padding:18px 26px;font-family:"Inter";font-size:54px;font-weight:800;
  letter-spacing:-1.6px;line-height:1.14;color:#0B0F17;transform-origin:100% 100%;position:relative;isolation:isolate}
.cmpg{position:absolute;inset:-2px;border-radius:30px;z-index:-1;opacity:0;background:linear-gradient(110deg,#12C8E0,#3C6CF0 52%,#8828DE)}
.hcur{display:inline-block;width:4px;height:54px;background:#3C6CF0;margin-left:4px;vertical-align:-8px}
#sendb{flex:none;width:100px;height:100px;border-radius:50%;background:linear-gradient(135deg,#19E4F8,#3C6CF0 52%,#8828DE);display:flex;
  align-items:center;justify-content:center;box-shadow:0 12px 30px rgba(60,108,240,.45)}
#sendb svg{width:48px;height:48px;margin-left:6px}
#cmp .demo{bottom:auto;top:26px;right:28px}
.fsm{width:44px;height:44px;border-radius:12px;box-shadow:0 6px 16px rgba(60,108,240,.25);flex:none}
.cursor{left:0;top:0;width:54px;height:70px;opacity:0;z-index:5;filter:drop-shadow(0 6px 10px rgba(0,0,0,.4))}
.cursor-svg{width:54px;height:70px}
/* --- carduri --- */
.demo{position:absolute;right:24px;bottom:18px;font-style:normal;font-size:18px;font-weight:800;letter-spacing:2px;color:#6b7385;border:2px solid #c9ceda;border-radius:10px;padding:2px 8px}
.pn{left:90px;width:900px;top:168px;height:590px;border-radius:32px;background:#fff;box-shadow:0 28px 64px rgba(11,15,23,0.13);overflow:hidden}
.pnh{display:flex;align-items:center;gap:14px;padding:20px 30px;font-size:36px;border-bottom:1px solid #eef0f4}.pnh b{font-weight:800}
.stepc{left:60px;top:162px;width:76px;height:76px;border-radius:50%;display:flex;align-items:center;justify-content:center;z-index:3;
  font-family:"Inter";font-size:42px;font-weight:900;color:#fff;background:linear-gradient(135deg,#19E4F8,#3C6CF0 52%,#8828DE);box-shadow:0 10px 26px rgba(60,108,240,.35)}
/* 0: chatul */
.ub{margin:22px 30px 0 auto;width:fit-content;max-width:760px;border-radius:28px 28px 8px 28px;padding:16px 26px;font-size:31px;font-weight:600;color:#fff;
  background:linear-gradient(110deg,#12C8E0,#3C6CF0 52%,#8828DE)}
.dots{margin:20px 30px 0;width:fit-content;display:flex;gap:10px;background:#F0F2F7;border-radius:24px;padding:18px 22px;opacity:0}
.dots i{display:block;width:14px;height:14px;border-radius:50%;background:#8a93a6}
.ans{position:absolute;left:30px;right:30px;top:196px;background:#F4F6FA;border-radius:8px 28px 28px 28px;padding:18px 22px 16px;opacity:0}
.at{font-size:30px;font-weight:700;margin-bottom:10px}
.ar,.mr{display:flex;align-items:center;gap:18px;border-radius:18px;padding:12px 16px;background:#fff;margin-top:10px;font-size:32px}
.an{font-weight:800;flex:1}.am{font-family:"Inter";font-weight:800;letter-spacing:-.5px}
.ad{font-size:24px;font-weight:800;border-radius:14px;padding:6px 14px;white-space:nowrap}
.ad.d0{background:rgba(255,84,112,.14);color:#e0344f}.ad.d1{background:rgba(255,138,61,.16);color:#d8641b}.ad.d2{background:rgba(242,182,52,.2);color:#a87a06}
.tot{margin-top:14px;text-align:right;font-size:28px;color:#6b7385;opacity:0}.tot b{font-family:"Inter";font-size:34px;color:#0B0F17;margin-left:8px}
/* 1: sursele */
.tile{top:176px;width:250px;height:176px;border-radius:30px;background:#fff;box-shadow:0 20px 50px rgba(11,15,23,0.13);display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:12px;opacity:0;z-index:2}
.tile b{font-size:30px;font-weight:800}
.tli{height:84px;display:flex;align-items:center;justify-content:center}
.tlg{height:84px;width:auto}.tlg.wide{height:60px}
.mi{width:84px;height:84px}
.links{left:0;top:0;width:1080px;height:640px;z-index:1;overflow:visible}
.ln0{fill:none;stroke:url(#fsg);stroke-width:6;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1}
.pk{fill:none;stroke:#3C6CF0;stroke-width:13;stroke-linecap:round;stroke-dasharray:0.001 0.18;opacity:0}
.mini{left:130px;width:820px;top:470px;height:290px;border-radius:30px;background:#fff;box-shadow:0 26px 60px rgba(11,15,23,0.13);padding:16px 22px;z-index:2}
.mh{display:flex;align-items:center;gap:12px;font-size:28px}.mh b{font-weight:800}.mh .fsm{width:38px;height:38px}
.mr{background:#F6F7FA;margin-top:8px;padding:9px 14px;font-size:29px;gap:14px}
.mr .ad{font-size:22px}
.sch{font-style:normal;font-size:20px;font-weight:800;color:#fff;border-radius:12px;padding:5px 12px;opacity:0;
  background:linear-gradient(110deg,#12C8E0,#3C6CF0 52%,#8828DE)}
.mini .demo{bottom:12px}
.xls{left:270px;top:250px;width:540px;height:330px;border-radius:20px;background:#fff;border:2px solid #d5d9e2;opacity:0;z-index:4;
  box-shadow:0 30px 70px rgba(11,15,23,0.22);overflow:hidden}
.xh{height:52px;background:#1D6F42;color:#fff;font-size:22px;font-weight:700;display:flex;align-items:center;padding:0 20px}
.xg{position:absolute;left:0;right:0;top:52px;bottom:0;background-image:linear-gradient(#e3e7ee 2px,transparent 2px),linear-gradient(90deg,#e3e7ee 2px,transparent 2px);
  background-size:135px 46px;background-color:#fbfcfd}
.xg i{display:none}
.xx{position:absolute;left:0;right:0;top:40px;text-align:center;font-size:250px;line-height:1;font-weight:900;color:#ff3b55;opacity:0;
  text-shadow:0 0 40px rgba(255,59,85,.6)}
/* 2: WhatsApp */
.wa{left:150px;width:780px;top:160px;height:600px;border-radius:34px;background:#0B141A;overflow:hidden;box-shadow:0 30px 70px rgba(11,15,23,0.3)}
.wah{height:96px;background:#1F2C34;display:flex;align-items:center;gap:18px;padding:0 26px}
.wav{display:inline-flex;width:58px;height:58px;border-radius:50%;align-items:center;justify-content:center;background:#6B7C85;color:#fff;font-size:28px;font-weight:800}
.wan b{display:block;color:#E9EDEF;font-size:30px;font-weight:700}.wan small{color:#8696A0;font-size:20px}
.aich{margin-left:auto;font-size:22px;font-weight:800;color:#fff;border-radius:16px;padding:8px 16px;opacity:0;
  background:linear-gradient(110deg,#12C8E0,#3C6CF0 52%,#8828DE)}
.wab{position:relative;height:250px;padding:18px 24px;background:#0B141A}
.wdate{display:block;margin:0 auto;width:fit-content;font-size:19px;font-weight:700;color:#8696A0;background:#1F2C34;border-radius:10px;padding:5px 14px}
.wout{position:absolute;right:24px;top:62px;max-width:600px;background:#005C4B;color:#E9EDEF;border-radius:20px 20px 6px 20px;padding:14px 18px 10px;
  font-size:26px;line-height:1.3;opacity:0;transform-origin:100% 100%}
.wout em{display:block;text-align:right;font-style:normal;font-size:18px;color:#8fb5ad;margin-top:4px}
.wtk{color:#8696A0;font-weight:900;margin-left:4px}
.wac{position:absolute;left:22px;right:22px;top:352px}
.waf{min-height:150px;background:#2A3942;border-radius:26px;padding:16px 22px;font-size:28px;line-height:1.32;color:#E9EDEF}
.pol,.pol2{border-radius:8px;padding:0 4px}
.wcur{display:inline-block;width:3px;height:30px;background:#00A884;margin-left:3px;vertical-align:-5px}
.wsend{position:absolute;right:22px;bottom:22px;display:flex;align-items:center;gap:12px;font-size:32px;font-weight:800;color:#fff;background:#00A884;
  border-radius:40px;padding:14px 30px;box-shadow:0 10px 26px rgba(0,168,132,.4)}
.wsend svg{width:32px;height:32px}
.demo.dk{left:24px;right:auto;bottom:30px;color:#8696A0;border-color:#3b4a54}
.walg{left:92px;top:300px;width:118px;height:118px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;
  box-shadow:0 16px 40px rgba(37,211,102,.45);opacity:0;z-index:3;font-size:84px}
/* 3: telefonul */
.phone{left:340px;top:152px;width:400px;height:612px;border-radius:56px;background:#0B0F17;padding:10px;box-shadow:0 30px 70px rgba(11,15,23,0.3)}
.scr{position:relative;width:380px;height:592px;border-radius:46px;overflow:hidden;
  background:radial-gradient(300px 260px at 10% 6%,rgba(25,228,248,.45),transparent 70%),radial-gradient(320px 300px at 96% 78%,rgba(136,40,222,.5),transparent 70%),#0d1530}
.dawn{position:absolute;inset:0;opacity:0;background:linear-gradient(0deg,rgba(255,170,90,.75) 0%,rgba(255,120,120,.35) 40%,rgba(80,140,255,0) 75%)}
.pdate{position:absolute;left:0;right:0;top:62px;text-align:center;color:rgba(255,255,255,.88);font-size:22px;font-weight:600}
.ptime{position:absolute;left:0;right:0;top:88px;height:110px;text-align:center;color:#fff;font-size:104px;font-weight:300;letter-spacing:-3px;line-height:1.05}
.ptime span{position:absolute;left:0;right:0}
.nt{position:absolute;left:14px;right:14px;top:250px;border-radius:26px;background:rgba(255,255,255,.93);padding:16px 18px;opacity:0;
  box-shadow:0 14px 34px rgba(0,0,0,.3)}
.nth{display:flex;align-items:center;gap:10px;font-size:22px}.nth .fsm{width:36px;height:36px;border-radius:9px}.nth span{margin-left:auto;color:#6b7385;font-size:19px}
.nt p{font-size:25px;font-weight:800;margin-top:8px}
.ntx{height:0;overflow:hidden}
.nr{display:flex;align-items:center;gap:10px;font-size:22px;font-weight:700;margin-top:10px}
.ni{display:inline-flex;width:34px;height:34px;border-radius:50%;align-items:center;justify-content:center;font-style:normal;font-weight:900;font-size:20px;color:#fff;flex:none}
.ni.in,.si.in{background:#22B35E}.ni.out,.si.out{background:#ff5470}.ni.st,.si.st{background:#F2B634}
.scr .demo{bottom:16px;right:18px;color:rgba(255,255,255,.6);border-color:rgba(255,255,255,.35)}
.sm{left:560px;width:460px;height:160px;border-radius:30px;background:#fff;box-shadow:0 22px 54px rgba(11,15,23,0.14);display:flex;align-items:center;gap:22px;
  padding:0 26px;opacity:0;z-index:2}
.si{display:inline-flex;width:76px;height:76px;border-radius:50%;align-items:center;justify-content:center;font-style:normal;font-weight:900;font-size:44px;color:#fff;flex:none}
.sm b{display:block;font-family:"Inter";font-size:56px;font-weight:900;letter-spacing:-2px;line-height:1.02}
.sm span{display:block;font-size:25px;font-weight:700;color:#6b7385;margin-top:4px}
.sm.in b{color:#139A5A}.sm.out b{color:#e0344f}.sm.st b{color:#0B0F17}
/* 4: CTA */
.fsl{width:70px;height:70px;border-radius:50%;object-fit:contain;background:#fff;border:1px solid #eee;flex:none}
.igs{left:110px;right:110px;top:190px;height:400px;border-radius:34px;background:#fff;padding:18px 32px;overflow:hidden;box-shadow:0 30px 70px rgba(11,15,23,0.16);opacity:0}
.igt{text-align:center;font-size:30px;font-weight:800;padding-bottom:14px;border-bottom:1px solid #eee;margin-bottom:18px}
.igc{display:flex;align-items:center;gap:16px;height:96px;opacity:0}.igc b{font-size:24px}
.igc p{font-family:"Inter";font-size:46px;font-weight:900;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);-webkit-background-clip:text;background-clip:text;color:transparent}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:56px;height:56px;font-size:22px;flex:none;background:linear-gradient(135deg,#3C6CF0,#8828DE)}
.igin{position:absolute;left:22px;right:22px;bottom:24px;display:flex;align-items:center;gap:14px}
.igf{flex:1;border:2px solid #dfe2ea;border-radius:36px;padding:14px 22px;font-size:29px}.igf .ph{color:#8e8e8e}.igf .on{font-weight:900}
.postb{font-size:28px;color:#0095f6;opacity:0.4}
.dm{left:110px;right:110px;top:160px;height:604px;border-radius:34px;background:#fff;padding:18px 28px;box-shadow:0 30px 70px rgba(11,15,23,0.16);opacity:0}
.dmh{display:flex;align-items:center;gap:16px;padding-bottom:14px;border-bottom:1px solid #eef0f4}
.dmh .fsl{width:62px;height:62px}.dmh b{display:block;font-size:28px}.dmh small{font-size:21px;color:#6b7385}
.bin{margin-top:16px;width:fit-content;max-width:760px;background:#EFF1F5;border-radius:26px 26px 26px 8px;padding:14px 22px;font-size:29px;line-height:1.28;opacity:0}
.lst{margin-top:12px;display:flex;flex-direction:column;gap:10px}
.lr{width:fit-content;font-size:31px;font-weight:700;border-radius:20px;padding:10px 22px;background:rgba(60,108,240,0.08);opacity:0}
"""

WALL = ('<div id="wall"><div class="wbg"></div><div id="wtx">'
        f'<div id="cmp"><div class="cmph">{FSM}<b>ERP-ul tău</b></div>'
        f'<div class="cmpf"><div id="cmpt"><i class="cmpg" id="cmpg"></i><span id="hq"></span><i class="hcur"></i></div><div id="sendb">{SEND}</div></div>{DEMO}</div>'
        '</div></div>')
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
