#!/usr/bin/env python3
"""„5 conectori Claude” (FlowStone, glass, CTA CONECTORI), după @david_knowsai DesH3mKRmC4: split (ecran animat sus,
față jos) pe explicații, față pe „Numărul X”. Cards on the 1080x1920 navy plate, content in y 140-900 (band 0-960).
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json + ../edit/pills.json. Usage: python gen.py ../edit/words.json"""
import json, sys, os, html, subprocess, math
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

WS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))["words"]
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {0: "Folosești", 7: "dar", 9: "5", 10: "conectori", 15: "muncă,", 16: "iar", 18: "5-lea", 22: "contează", 26: "așa",
          34: "Numărul", 37: "Perplexity.", 38: "Îi", 41: "Claude", 44: "bun", 45: "motor", 48: "Îi", 49: "zic", 53: "subiect",
          55: "mi-aduce", 57: "informații", 61: "chiar", 63: "cu", 64: "surse.", 65: "Numărul", 68: "Firecrawl.", 69: "Cu", 72: "vede",
          75: "copiază", 79: "scoate", 80: "culorile", 82: "fonturile", 85: "uită", 87: "concurență", 88: "și", 93: "Numărul",
          96: "PostHog.", 97: "Îl", 101: "detectivul", 103: "Găsește", 104: "erorile", 110: "arată", 114: "pleacă", 116: "Numărul",
          119: "Playwright.", 120: "Îi", 124: "mâini,", 127: "folosește", 129: "completează", 130: "formulare", 132: "testează",
          133: "site-ul", 135: "tine,", 136: "chiar", 145: "Iar", 148: "numărul", 151: "Composio.", 152: "Și", 156: "Practic",
          158: "conectezi", 162: "toate", 163: "aplicațiile", 164: "deodată.", 165: "Nu", 168: "instalezi", 172: "Le", 175: "toate",
          176: "dintr-o", 177: "mișcare.", 178: "Și", 188: "Iar", 195: "scrie", 196: "CONECTORI", 198: "comentarii", 201: "trimit",
          202: "promptul", 208: "5."}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

EDL = json.load(open("../edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def snap(t, tol=0.12):
    j = min(JOINS, key=lambda x: abs(x - t)); return j if abs(j - t) <= tol else t
SW = [(0, "split"), (26, "face"), (38, "split"), (65, "face"), (69, "split"), (88, "face"), (97, "split"), (116, "face"),
      (120, "split"), (136, "face"), (145, "split"), (152, "face"), (156, "split"), (178, "face"), (188, "split")]
_m = [0.0] + [round(min(snap(T(i) - 0.04), T(i) - 0.02), 3) for i, _ in SW[1:]] + [TOTAL]   # never switch after the word starts
MODES = [(m, _m[k], _m[k + 1]) for k, (_, m) in enumerate(SW)]
json.dump(MODES, open("../edit/modes.json", "w"))
SPL = [(a, b) for m, a, b in MODES if m == "split"]          # split windows, in order

# face pills (drawn by compose.py under the caption): number + logo + name, from „Numărul” to the end of that face mode
PILLS = []
for n, (iw, name, lg) in enumerate([(34, "Perplexity", "perplexity-color.svg"), (65, "Firecrawl", "firecrawl-color.svg"),
                                    (93, "PostHog", "posthog_w.svg"), (116, "Playwright", "playwright.svg")]):
    end = next(b for m, a, b in MODES if a <= T(iw) < b)
    PILLS.append({"n": n + 1, "name": name, "logo": lg, "t0": round(T(iw) - 0.02, 3), "t1": end})
json.dump(PILLS, open("../edit/pills.json", "w"), indent=0)

clips, js, cues = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
def clip(cid, s, e, inner, track=2):
    clips.append(f'<div class="beat clip" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">{inner}</div>')
def typewrite(sel, text, t, dur, clicks=True, vol=0.07, n0=0):
    js.append(f"(function(){{const o={{n:{n0}}};const el=document.querySelector({J(sel)});const s={J(text)};"
              f"tl.to(o,{{n:s.length,duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{t:.3f});}})();")
    if clicks:
        k = 0
        while k * 0.1 < dur - 0.04:
            sfx("caption-mouse-down.wav", t + k * 0.1, vol); k += 1
POP_A = {"opacity": 0, "scale": 0.5, "y": 30}
POP_B = {"opacity": 1, "scale": 1, "y": 0, "duration": 0.32, "ease": "back.out(2)"}
def pop(sel, t, s=True, vol=0.22, ir=None):
    ft(sel, POP_A, POP_B, t, ir)
    if s: sfx("pop.mp3", t, vol)
def enter(sel, t, dy=40, d=0.26, ir=None):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": d, "ease": "power3.out"}, t, ir)
def out(sel, t, d=0.18): to(sel, {"opacity": 0, "scale": 0.96, "duration": d, "ease": "power2.in"}, t)
def tap(sel, t, vol=0.35):
    ft(sel, {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.7, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, vol)
def esc(s): return html.escape(s)
def logo(name, cls="lg"): return f'<img src="assets/logos/{name}" class="{cls}"/>'
DOTS = '<i></i><i></i><i></i>'
CURSOR = ('<svg class="cursor" viewBox="0 0 24 24"><path d="M4 2l15 10-6.5 1.4 3.6 7.2-2.6 1.3-3.6-7.2L4 19z" fill="#fff" '
          'stroke="#0B0F17" stroke-width="1.4" stroke-linejoin="round"/></svg>')
for m, a, b in MODES[1:]:
    sfx("whoosh-snap.mp3", a, 0.15)

# ================================================================== hub: Claude + 5 slots (hook and Composio unlock)
CX, CY, R = 540, 520, 300
SLOTS = [(round(CX + R * math.cos(math.radians(-90 + 72 * k))), round(CY + R * math.sin(math.radians(-90 + 72 * k)))) for k in range(5)]
HUB_LOGOS = ["perplexity-color.svg", "firecrawl-color.svg", "posthog_w.svg", "playwright.svg", "composio_w.svg"]
def hub(p, unlocked=False):
    lines = "".join(f'<path id="{p}ln{k}" class="hln" pathLength="1" d="M{CX},{CY} L{x},{y}"/>' for k, (x, y) in enumerate(SLOTS))
    slots = []
    for k, (x, y) in enumerate(SLOTS):
        inner = logo(HUB_LOGOS[k], "slg") if k < 4 else (f'<b class="q" id="{p}q">?</b><span class="lk" id="{p}lk">🔒</span>'
                                                         f'<img src="assets/logos/composio_w.svg" class="slg" id="{p}cmp" style="opacity:0"/>')
        slots.append(f'<div class="slot" id="{p}s{k}" style="left:{x - 70}px;top:{y - 70}px">'
                     f'<div class="sdash"></div><div class="sin" id="{p}i{k}">{inner}</div>'
                     f'<em class="snum">{k + 1}</em></div>')
    return (f'<svg class="hsvg" viewBox="0 0 1080 960">{lines}</svg>'
            f'<div class="ring" id="{p}rg" style="left:{SLOTS[4][0] - 95}px;top:{SLOTS[4][1] - 95}px"></div>'
            f'<div class="htile fstile" id="{p}c" style="left:{CX - 95}px;top:{CY - 95}px">{logo("claude-color.svg", "hcl")}</div>'
            + "".join(slots))

# ================================================================== 1. hook: plain chat -> 5 slots (split)
s, e = SPL[0]
clip("hook", s, e,
     '<div class="win fsedge abs" id="h1w"><div class="wbar">' + DOTS + '<span>Claude</span></div>'
     '<div class="chat"><div class="ub"><span id="h1t">Scrie-mi</span><span class="cur">▍</span></div>'
     '<div class="skl" id="h1sk"><i style="width:88%"></i><i style="width:72%"></i><i style="width:80%"></i></div></div></div>'
     + hub("h"))
ft("#h1w", {"scale": 0.94, "opacity": 0.6}, {"scale": 1, "opacity": 1, "duration": 0.4, "ease": "power2.out"}, 0.0, ir=False)
typewrite("#h1t", "Scrie-mi un email de mulțumire", 0.0, 1.0, n0=8)
enter("#h1sk", 1.32, 16, 0.2)
out("#h1w", T(7) - 0.12, 0.16)
for k in range(5):
    pop(f"#hs{k}", T(9) - 0.04 + k * 0.05, s=(k == 0), vol=0.2)
pop("#hc", T(7), vol=0.25)
tk = [T(10) + k * (T(15) - T(10)) / 4 for k in range(4)]
for k in range(4):
    pop(f"#hi{k}", tk[k], vol=0.24)
    ft(f"#hln{k}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.25, "ease": "power2.out"}, tk[k] - 0.1)
pop("#hi4", T(15), vol=0.24)
ft("#hln4", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.25, "ease": "power2.out"}, T(15) - 0.1)
for k in range(4):
    to(f"#hs{k}", {"opacity": 0.32, "duration": 0.3}, T(16))
    to(f"#hln{k}", {"opacity": 0.25, "duration": 0.3}, T(16))
to("#hc", {"opacity": 0.5, "duration": 0.3}, T(16))
ft("#hs4", {"scale": 1}, {"scale": 1.28, "duration": 0.35, "ease": "back.out(2)"}, T(18) - 0.05, ir=False)
ft("#hrg", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1.28, "duration": 0.35, "ease": "back.out(2)"}, T(18) - 0.05)
ft("#hrg", {"rotation": 0}, {"rotation": 360, "duration": 3.2, "ease": "none", "repeat": 1}, T(18) - 0.05, ir=False)
sfx("thud.wav", T(18) - 0.05, 0.25)
ft("#hs4", {"scale": 1.28}, {"scale": 1.42, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(22), ir=False)
sfx("pop.mp3", T(22), 0.2)

# ================================================================== 2. Perplexity (split)
s, e = SPL[1]
clip("ppx", s, e,
     '<div class="win fsedge abs" id="p1w"><div class="wbar">' + DOTS + '<span>Claude · Settings › Connectors</span></div>'
     '<div class="rows">'
     '<div class="crow hi" id="p1r">' + logo("perplexity-color.svg", "rlg") + '<div class="rn"><b>Perplexity</b><small>Web search</small></div>'
     '<div class="tg" id="p1tg"><i id="p1kn"></i></div></div>'
     '<div class="crow dim"><div class="rph"></div><div class="rn"><i class="sk" style="width:220px"></i><i class="sk" style="width:140px"></i></div><div class="tg"><i></i></div></div>'
     '<div class="crow dim"><div class="rph"></div><div class="rn"><i class="sk" style="width:180px"></i><i class="sk" style="width:120px"></i></div><div class="tg"><i></i></div></div>'
     '</div><div class="cur2" id="p1cu">' + CURSOR + '</div><div class="rip" id="p1rp" style="left:830px;top:205px"></div></div>'
     '<div class="srch fsedge abs" id="p2w">' + logo("perplexity-color.svg", "slg2") +
     '<div class="sbar"><svg class="mag" viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/></svg><i class="sk" style="width:340px;height:22px"></i></div>'
     '<div class="pulse" id="p2pl"></div><div class="pulse" id="p2pl2"></div></div>'
     '<div class="win fsedge abs" id="p3w"><div class="wbar">' + DOTS + '<span>Claude</span></div>'
     '<div class="chat"><div class="ub"><span id="p3t"></span><span class="cur">▍</span></div>'
     '<div class="tool" id="p3tool">' + logo("perplexity-color.svg", "tlg") + '<span>Perplexity · caută pe web</span><i class="spin"></i></div>'
     '<div class="skl" id="p3sk"><i id="p3a" style="width:92%"></i><i id="p3b" style="width:78%"></i><i id="p3c" style="width:86%"></i><i id="p3d" style="width:60%"></i></div>'
     '<div class="srcs"><span class="src" id="p3s0">anaf.ro</span><span class="src" id="p3s1">mfinante.gov.ro</span><span class="src" id="p3s2">monitoruloficial.ro</span></div>'
     '</div></div>')
enter("#p1w", s, 30, 0.24)
ft("#p1cu", {"x": 300, "y": 360, "opacity": 0}, {"x": 790, "y": 190, "opacity": 1, "duration": 0.55, "ease": "power2.inOut"}, s + 0.1)
tap("#p1rp", T(41) - 0.05)
st("#p1tg", {"background": GRAD}, T(41) - 0.03)
ft("#p1kn", {"x": 0}, {"x": 44, "duration": 0.18, "ease": "power2.out"}, T(41) - 0.03)
ft("#p1r", {"boxShadow": "0 0 0 0 rgba(94,211,230,0)"}, {"boxShadow": "0 0 0 3px rgba(94,211,230,0.7)", "duration": 0.2}, T(41))
out("#p1w", T(44) - 0.1, 0.14)
pop("#p2w", T(44), vol=0.24)
for k, sel in enumerate(["#p2pl", "#p2pl2"]):
    ft(sel, {"opacity": 0.8, "scale": 0.6}, {"opacity": 0, "scale": 1.6, "duration": 1.1, "ease": "power2.out", "repeat": 1}, T(45) + k * 0.5)
out("#p2w", T(48) - 0.1, 0.14)
enter("#p3w", T(48), 30, 0.22)
typewrite("#p3t", "Ce s-a schimbat azi la e-Factura?", T(49), E(53) - T(49) + 0.1)
enter("#p3tool", T(55) - 0.05, 16, 0.2)
for k, sel in enumerate(["#p3a", "#p3b", "#p3c", "#p3d"]):
    ft(sel, {"width": "0%"}, {"width": ["92%", "78%", "86%", "60%"][k], "duration": 0.3, "ease": "power2.out"}, T(57) + k * 0.22)
st("#p3sk", {"opacity": 1}, T(57) - 0.01)
for k in range(3):
    pop(f"#p3s{k}", T(63) + k * 0.14, vol=0.2)

# ================================================================== 3. Firecrawl (split)
s, e = SPL[2]
MD = [("h", "# Agenție web în Piatra Neamț"), ("t", "site-uri, magazine online și"), ("t", "automatizări AI pentru afaceri"),
      ("h2", "## Servicii Construite să Reziste"), ("li", "### Dezvoltare Web"), ("li", "### Automatizări + Agenți AI")]
SW_ = [("#0B0F17", "0B0F17"), ("#0A1120", "0A1120"), ("#5ED3E6", "5ED3E6"), ("#63F7FF", "63F7FF"), ("#8B4DFF", "8B4DFF")]
FONTS = [("Bricolage Grotesque", 800), ("Plus Jakarta Sans", 600), ("JetBrains Mono", 500)]
clip("fc", s, e,
     '<div class="bwin fsedge abs" id="f1w"><div class="wbar">' + DOTS + '<span class="url">stoneflow.ro</span></div>'
     '<div class="shot"><img src="assets/img/stoneflow_hero.jpg"/><div class="scanl" id="f1sc"></div></div></div>'
     '<div class="fchip" id="f1ch">' + logo("firecrawl-color.svg", "fcl") + '<b>Firecrawl</b><em>SCRAPE</em></div>'
     '<div class="mdp fsedge abs" id="f2w"><div class="wbar">' + DOTS + '<span>stoneflow.md</span></div><div class="mdb">'
     + "".join(f'<div class="ml {c}" id="f2l{k}">{esc(t)}</div>' for k, (c, t) in enumerate(MD)) + '</div></div>'
     '<div class="kit fsedge abs" id="f3w"><div class="sws">'
     + "".join(f'<div class="sw" id="f3s{k}"><i style="background:{c}"></i><small>{h}</small></div>' for k, (c, h) in enumerate(SW_)) +
     '</div><div class="fnts">' + "".join(f'<div class="fn" id="f3f{k}"><b style="font-weight:{w}">Aa</b><span>{n}</span></div>' for k, (n, w) in enumerate(FONTS)) +
     '</div></div>'
     '<div class="cmp" id="f4w">' + "".join(
         f'<div class="cc" id="f4c{k}"><div class="ccb"><i></i><i></i><i></i></div><div class="ccv"><i class="sk" style="width:80%"></i>'
         f'<i class="sk" style="width:60%"></i><i class="sk" style="width:70%"></i></div><span>{d}</span><b class="ok" id="f4k{k}">✓</b></div>'
         for k, d in enumerate(["stoneflow.ro", "concurent-1.ro", "concurent-2.ro"])) + '</div>')
enter("#f1w", s, 30, 0.24)
pop("#f1ch", s + 0.15, vol=0.24)
ft("#f1sc", {"y": -120, "opacity": 1}, {"y": 520, "opacity": 1, "duration": 0.95, "ease": "power1.inOut"}, T(72) - 0.05)
sfx("whoosh-snap.mp3", T(72) - 0.05, 0.12)
to("#f1w", {"x": -250, "scale": 0.52, "y": -40, "duration": 0.32, "ease": "power3.inOut"}, T(75) - 0.08)
to("#f1ch", {"x": -460, "duration": 0.32, "ease": "power3.inOut"}, T(75) - 0.08)
enter("#f2w", T(75) + 0.05, 30, 0.24)
for k in range(len(MD)):
    enter(f"#f2l{k}", T(75) + 0.2 + k * (T(79) - T(75) - 0.35) / len(MD), 10, 0.16)
    sfx("caption-mouse-down.wav", T(75) + 0.2 + k * (T(79) - T(75) - 0.35) / len(MD), 0.06)
out("#f2w", T(79) - 0.12, 0.12)
enter("#f3w", T(79) - 0.02, 24, 0.2)
for k in range(5):
    pop(f"#f3s{k}", T(80) + k * 0.1, s=(k % 2 == 0), vol=0.18)
for k in range(3):
    enter(f"#f3f{k}", T(82) + k * 0.14, 16, 0.18)
out("#f3w", T(85) - 0.1, 0.12); out("#f1w", T(85) - 0.1, 0.12); out("#f1ch", T(85) - 0.1, 0.12)
for k in range(3):
    pop(f"#f4c{k}", T(85) + k * 0.1, s=(k == 0), vol=0.2)
    pop(f"#f4k{k}", T(87) + 0.1 + k * 0.18, vol=0.16)

# ================================================================== 4. PostHog (split)
s, e = SPL[3]
FUN = [("Vizită", 100), ("Produs", 72), ("Coș", 48), ("Plată", 18)]
clip("ph", s, e,
     '<div class="win fsedge abs" id="g1w"><div class="wbar">' + DOTS + '<span>PostHog · Session replay</span><em class="rec">● REC</em></div>'
     '<div class="shop"><div class="pimg"></div><div class="pinf"><i class="sk" style="width:300px;height:28px"></i>'
     '<i class="sk" style="width:180px"></i><div class="btn2" id="g1b1">Adaugă în coș</div><div class="btn2 pay" id="g1b2">Plată</div></div></div>'
     '<div class="cur2" id="g1cu">' + CURSOR + '</div><div class="rip red" id="g1r0"></div><div class="rip red" id="g1r1"></div><div class="rip red" id="g1r2"></div>'
     '<div class="err" id="g1er"><b>✕</b><span>Eroare JS · butonul <u>Plată</u> nu răspunde</span></div>'
     '<div class="glass" id="g1gl"></div></div>'
     '<div class="win fsedge abs" id="g2w"><div class="wbar">' + DOTS + '<span>PostHog · Funnel</span></div><div class="fun">'
     + "".join(f'<div class="fr"><span>{n}</span><div class="ftrk"><i id="g2b{k}" class="fb"></i></div></div>' for k, (n, w) in enumerate(FUN)) +
     '</div><div class="leak" id="g2lk">↘</div></div>')
enter("#g1w", s, 30, 0.24)
ft("#g1cu", {"x": 120, "y": 520, "opacity": 1}, {"x": 520, "y": 330, "duration": 1.1, "ease": "power1.inOut"}, s + 0.05)
ft("#g1gl", {"x": 60, "y": 420, "opacity": 0}, {"x": 460, "y": 230, "opacity": 1, "duration": 1.1, "ease": "power1.inOut"}, s + 0.05)
ft("#g1gl", {"scale": 1}, {"scale": 1.25, "duration": 0.25, "yoyo": True, "repeat": 1}, T(101), ir=False)
sfx("pop.mp3", T(101), 0.16)
to("#g1cu", {"x": 640, "y": 470, "duration": 0.35, "ease": "power2.inOut"}, T(103) - 0.35)
to("#g1gl", {"x": 580, "y": 370, "duration": 0.35, "ease": "power2.inOut"}, T(103) - 0.35)
for k in range(3):
    tap(f"#g1r{k}", T(103) + k * 0.16, 0.3)
ft("#g1b2", {"x": 0}, {"x": 8, "duration": 0.05, "yoyo": True, "repeat": 5, "ease": "none"}, T(103), ir=False)
enter("#g1er", T(104), 20, 0.2)
sfx("thud.wav", T(104), 0.22)
out("#g1w", T(110) - 0.1, 0.14)
enter("#g2w", T(110), 30, 0.22)
for k, (n, w) in enumerate(FUN):
    ft(f"#g2b{k}", {"width": "0%"}, {"width": f"{w}%", "duration": 0.35, "ease": "power2.out"}, T(110) + 0.1 + k * 0.18)
st("#g2b3", {"background": RED}, T(114) - 0.02)
ft("#g2b3", {"x": 0}, {"x": 8, "duration": 0.05, "yoyo": True, "repeat": 3, "ease": "none"}, T(114), ir=False)
pop("#g2lk", T(114), vol=0.22)

# ================================================================== 5. Playwright (split)
s, e = SPL[4]
FORM = [("Nume", "Ion Popescu"), ("Email", "ion@companie.ro"), ("Telefon", "+40 7XX XXX XXX"), ("Mesaj", "Vreau o ofertă pentru un site.")]
STEPS = ["browser_navigate", "browser_type", "browser_click · Trimite"]
clip("pw", s, e,
     '<div class="win fsedge abs" id="w1w"><div class="wbar">' + DOTS + '<span>Claude</span></div>'
     '<div class="perm"><div class="phd">' + logo("playwright.svg", "tlg2") + '<span>Claude wants to use <b>browser_navigate</b> from <b>Playwright</b></span></div>'
     '<div class="pcode mono">{ "url": "https://stoneflow.ro" }</div>'
     '<div class="pbt"><span>Deny</span><span>Always allow</span><span class="on" id="w1ok">Allow once</span></div></div>'
     '<div class="cur2" id="w1cu">' + CURSOR + '</div><div class="rip" id="w1rp" style="left:800px;top:520px"></div></div>'
     '<div class="bwin2 fsedge abs" id="w2w"><div class="wbar">' + DOTS + '<span class="url">stoneflow.ro/#contact</span></div><div class="form">'
     + "".join(f'<div class="fld"><small>{l}</small><div class="inp"><span id="w2v{k}"></span></div></div>' for k, (l, v) in enumerate(FORM)) +
     '<div class="sbtn" id="w2sb">Trimite</div></div><div class="cur2" id="w2cu">' + CURSOR + '</div><div class="rip" id="w2rp"></div></div>'
     '<div class="steps fsedge abs" id="w3w">' + logo("playwright.svg", "tlg2") + "".join(
         f'<div class="stp" id="w3s{k}"><b class="ok">✓</b><span class="mono">{n}</span></div>' for k, n in enumerate(STEPS)) + '</div>')
enter("#w1w", s, 30, 0.24)
ft("#w1cu", {"x": 200, "y": 560, "opacity": 0}, {"x": 790, "y": 505, "opacity": 1, "duration": 0.45, "ease": "power2.inOut"}, s + 0.08)
tap("#w1rp", T(124) - 0.08)
ft("#w1ok", {"scale": 1}, {"scale": 0.92, "duration": 0.08, "yoyo": True, "repeat": 1}, T(124) - 0.08, ir=False)
out("#w1w", T(127) - 0.12, 0.14)
enter("#w2w", T(127) - 0.02, 30, 0.22)
ft_t = [T(129), T(130), T(130) + 0.45, T(131) + 0.05]
fy = [222, 342, 462, 582]
for k, (l, v) in enumerate(FORM):
    to("#w2cu", {"x": 640, "y": fy[k], "duration": 0.16, "ease": "power2.out"}, ft_t[k] - 0.18)
    typewrite(f"#w2v{k}", v, ft_t[k], min(0.42, 0.04 * len(v)), vol=0.05)
st("#w2cu", {"opacity": 1}, T(127) + 0.1)
enter("#w3w", T(132) - 0.06, 24, 0.2)
for k in range(3):
    pop(f"#w3s{k}", T(132) + k * (T(135) - T(132)) / 3, vol=0.2)
to("#w2cu", {"x": 260, "y": 690, "duration": 0.2, "ease": "power2.out"}, T(134) - 0.25)
tap("#w2rp", T(134) - 0.05)
st("#w2rp", {"left": 210, "top": 650}, s)
ft("#w2sb", {"scale": 1}, {"scale": 0.93, "duration": 0.08, "yoyo": True, "repeat": 1}, T(134) - 0.05, ir=False)
st("#w2sb", {"background": GRAD}, T(134))

# ================================================================== 6. Composio unlocks the 5th slot (split)
s, e = SPL[5]
clip("unl", s, e, hub("u"))
for k in range(5):
    st(f"#us{k}", {"opacity": 1}, s); st(f"#ui{k}", {"opacity": 1}, s)
for k in range(4):
    st(f"#uln{k}", {"strokeDashoffset": 0, "opacity": 0.35}, s); st(f"#us{k}", {"opacity": 0.4}, s)
ft("#us4", {"scale": 1}, {"scale": 1.3, "duration": 0.3, "ease": "back.out(2)"}, s, ir=False)
ft("#uc", {"scale": 0.9, "opacity": 0.6}, {"scale": 1, "opacity": 1, "duration": 0.3}, s)
ft("#ulk", {"rotation": 0}, {"rotation": 12, "duration": 0.06, "yoyo": True, "repeat": 5, "ease": "none"}, T(148), ir=False)
sfx("caption-mouse-down.wav", T(148), 0.2)
st("#uq", {"display": "none"}, T(151) - 0.02); st("#ulk", {"display": "none"}, T(151) - 0.02)
pop("#ucmp", T(151) - 0.02, vol=0.3)
ft("#urg", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1.3, "duration": 0.4, "ease": "back.out(2)"}, T(151) - 0.02)
ft("#urg", {"rotation": 0}, {"rotation": 360, "duration": 3, "ease": "none"}, T(151) - 0.02, ir=False)
ft("#uln4", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.3}, T(151))
sfx("thud.wav", T(151) - 0.02, 0.28)

# ================================================================== 7. Composio: every app at once, then one by one vs one switch (split)
s, e = SPL[6]
APPS = ["gmail.svg", "gdrive.svg", "gcal.svg", "notion_w.svg", "slack.svg", "whatsapp.svg", "github_w.svg", "canva.svg"]
AX = [100 + k * 126 for k in range(8)]
LIST6 = APPS[:6]
clip("cmp", s, e,
     f'<svg class="hsvg" viewBox="0 0 1080 960"><path id="kl0" class="hln" pathLength="1" d="M540,250 L540,400"/>'
     + "".join(f'<path id="kla{k}" class="hln" pathLength="1" d="M540,520 C540,640 {x},620 {x},720"/>' for k, x in enumerate(AX)) + '</svg>'
     f'<div class="htile sm fstile" id="kcl" style="left:470px;top:160px">{logo("claude-color.svg", "hcl")}</div>'
     f'<div class="htile cm" id="kcm" style="left:440px;top:390px">{logo("composio_w.svg", "hcl")}</div>'
     + "".join(f'<div class="app" id="ka{k}" style="left:{x - 50}px;top:720px">{logo(a, "alg")}</div>' for k, (x, a) in enumerate(zip(AX, APPS)))
     + '<div class="col fsedge abs" id="kL"><div class="wbar">' + DOTS + '<span>Una câte una</span></div>'
     + "".join(f'<div class="lr">{logo(a, "llg")}<div class="ltrk"><i id="kLb{k}"></i></div></div>' for k, a in enumerate(LIST6)) + '</div>'
     + '<div class="col fsedge abs" id="kR"><div class="wbar">' + DOTS + '<span>Composio</span></div>'
     + '<div class="bigtg" id="kRtg"><i id="kRkn"></i></div>'
     + "".join(f'<div class="lr">{logo(a, "llg")}<b class="ok" id="kRk{k}">✓</b></div>' for k, a in enumerate(LIST6)) + '</div>')
pop("#kcm", s, vol=0.26)
pop("#kcl", T(158) - 0.1, vol=0.22)
ft("#kl0", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.3}, T(158))
for k in range(8):
    ft(f"#ka{k}", POP_A, {**POP_B, "duration": 0.36}, T(162), None)
    ft(f"#kla{k}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.35, "ease": "power2.out"}, T(162) - 0.05)
sfx("pop.mp3", T(162), 0.3); sfx("thud.wav", T(162), 0.16)
ft("#kcm", {"scale": 1}, {"scale": 1.12, "duration": 0.12, "yoyo": True, "repeat": 1}, T(164), ir=False)
for sel in ["#kcl", "#kcm", "#kl0"] + [f"#ka{k}" for k in range(8)] + [f"#kla{k}" for k in range(8)]:
    to(sel, {"opacity": 0, "duration": 0.14}, T(165) - 0.12)
enter("#kL", T(165) - 0.02, 30, 0.22)
enter("#kR", T(165) + 0.08, 30, 0.22)
for k in range(6):
    t0 = T(165) + 0.3 + k * 0.9
    ft(f"#kLb{k}", {"width": "0%"}, {"width": "100%", "duration": 0.9, "ease": "none"}, t0)
tap_t = T(175) - 0.1
ft("#kRkn", {"x": 0}, {"x": 64, "duration": 0.18, "ease": "power2.out"}, tap_t)
st("#kRtg", {"background": GRAD}, tap_t)
sfx("caption-mouse-down.wav", tap_t, 0.35)
for k in range(6):
    pop(f"#kRk{k}", T(176), s=(k == 0), vol=0.3)
to("#kL", {"opacity": 0.35, "duration": 0.25}, T(176))

# ================================================================== 8. CTA: IG comments CONECTORI -> DM (split)
s, e = SPL[7]
clip("cta", s, e,
     '<div class="sheet fsedge abs" id="c1w"><div class="shd2">Comentarii</div>'
     '<div class="cmt"><i class="av"></i><div><i class="sk" style="width:260px"></i><i class="sk" style="width:180px"></i></div></div>'
     '<div class="cmt"><i class="av"></i><div><i class="sk" style="width:300px"></i><i class="sk" style="width:120px"></i></div></div>'
     '<div class="cmt mine" id="c1me"><i class="av g"></i><div><small>tu</small><b class="kw">CONECTORI</b></div></div>'
     '<div class="cin"><span id="c1t"></span><span class="cur" id="c1cur">▍</span><em id="c1ph">Adaugă un comentariu…</em><b class="post" id="c1p">Postează</b></div></div>'
     '<div class="dm fsedge abs" id="c2w">' + logo("instagram.svg", "dml") +
     '<div><b>flowstoneagy</b><span>Uite promptul care îți instalează toți cei 5 conectori 👇</span></div></div>')
enter("#c1w", s, 30, 0.24)
st("#c1ph", {"display": "none"}, T(196) - 0.3)
typewrite("#c1t", "CONECTORI", T(196) - 0.3, 0.45)
tap_t = T(198)
ft("#c1p", {"scale": 1}, {"scale": 0.9, "duration": 0.08, "yoyo": True, "repeat": 1}, tap_t, ir=False)
sfx("caption-mouse-down.wav", tap_t, 0.35)
st("#c1t", {"display": "none"}, tap_t + 0.12)
st("#c1cur", {"display": "none"}, tap_t + 0.12)
enter("#c1me", tap_t + 0.12, 20, 0.22)
sfx("pop.mp3", tap_t + 0.12, 0.25)
ft("#c2w", {"y": -260, "opacity": 0}, {"y": 0, "opacity": 1, "duration": 0.4, "ease": "back.out(1.6)"}, T(201) - 0.05)
sfx("pop.mp3", T(201) - 0.05, 0.3)

# ================================================================== background: drifting soft lights
BLOBS = [("b0", 80, 120, 760, "rgba(25,228,248,0.26)"), ("b1", 520, 420, 820, "rgba(136,40,222,0.26)"),
         ("b2", -120, 900, 760, "rgba(60,108,240,0.24)"), ("b3", 560, 1360, 700, "rgba(25,228,248,0.18)")]
blobs = "".join(f'<i class="blob" id="{n}" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;background:radial-gradient(circle,{c},transparent 66%)"></i>'
                for n, x, y, d, c in BLOBS)
bg = [f'tl.to("#{n}",{{x:{[140, -160, 180, -120][k]},y:{[90, 120, -110, -90][k]},scale:{[1.15, 0.9, 1.12, 1.1][k]},'
      f'duration:{6 + k},yoyo:true,repeat:8,ease:"sine.inOut"}},0);' for k, (n, *_r) in enumerate(BLOBS)]

CSS = """
@font-face{font-family:"Montserrat";src:url("assets/fonts/Montserrat-VariableFont_wght.ttf") format("truetype");font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0B0F17;font-family:"Montserrat",sans-serif;color:#fff}
#root{position:relative;width:1080px;height:1920px}
#bgz{position:absolute;inset:0;overflow:hidden}
.blob{position:absolute;border-radius:50%;filter:blur(30px)}
.beat{position:absolute;inset:0}
.mono,.mono *{font-family:"SF Mono",Menlo,Monaco,monospace}
.cur{color:#5ED3E6;animation:blink 1s steps(1) infinite;font-weight:300}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;margin:-60px 0 0 -60px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.rip.red{background:rgba(255,84,112,0.65);left:640px;top:520px}
.sk{display:block;height:18px;border-radius:9px;background:#1f2738;margin:8px 0}
.wbar{height:58px;display:flex;align-items:center;gap:12px;padding:0 24px;flex:none;background:#151b2a;border-radius:inherit;border-bottom-left-radius:0;border-bottom-right-radius:0}
.wbar i{width:16px;height:16px;border-radius:50%;background:#ff5f57;flex:none}
.wbar i:nth-child(2){background:#febc2e}.wbar i:nth-child(3){background:#28c840}
.wbar span{margin-left:14px;font-size:24px;color:#9aa6bd;font-weight:600}
.wbar .url{flex:1;background:#0e1320;border-radius:12px;padding:8px 18px;font-size:23px;color:#aeb8cc}
.rec{margin-left:auto;font-style:normal;color:#ff5470;font-weight:800;font-size:22px}
.win{left:60px;right:60px;top:170px;height:720px;border-radius:28px;background:#0d111c;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
.chat{padding:40px 40px;display:flex;flex-direction:column;gap:30px}
.ub{align-self:flex-end;max-width:82%;background:#1d2536;border-radius:22px 22px 6px 22px;padding:24px 28px;font-size:36px;font-weight:600;min-height:92px}
.skl{display:flex;flex-direction:column;gap:6px;opacity:0}.skl i{display:block;height:22px;border-radius:11px;background:#222b3d;margin:6px 0}
.tool{display:flex;align-items:center;gap:16px;font-size:28px;color:#aeb8cc;font-weight:600;opacity:0}
.tlg{width:44px;height:44px}.tlg2{width:52px;height:52px}
.spin{width:28px;height:28px;border-radius:50%;border:4px solid #263049;border-top-color:#5ED3E6;animation:sp .8s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}
.srcs{display:flex;gap:14px;flex-wrap:wrap}
.src{font-size:24px;font-weight:700;background:#141b2b;border:2px solid rgba(94,211,230,0.45);color:#cfe9f0;border-radius:30px;padding:10px 20px;opacity:0}
/* hub */
.hsvg{position:absolute;left:0;top:0;width:1080px;height:960px;pointer-events:none}
.hln{fill:none;stroke:url(#fsg2);stroke-width:6;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1}
.htile{position:absolute;width:190px;height:190px;border-radius:44px;background:#111827;display:flex;align-items:center;justify-content:center;opacity:0}
.htile.sm{width:140px;height:140px;border-radius:34px}.htile.cm{width:200px;height:200px;border-radius:46px;background:#141414;
  box-shadow:0 0 0 3px rgba(94,211,230,0.5),0 0 70px rgba(60,108,240,0.45)}
.hcl{width:58%;height:58%;object-fit:contain}
.slot{position:absolute;width:140px;height:140px;opacity:0}
.sdash{position:absolute;inset:0;border-radius:34px;border:4px dashed rgba(94,211,230,0.45)}
.sin{position:absolute;inset:0;border-radius:34px;background:#111827;display:flex;align-items:center;justify-content:center;opacity:0;
  box-shadow:0 14px 40px rgba(0,0,0,0.5),0 0 0 2px rgba(255,255,255,0.08)}
.slg{width:62%;height:62%;object-fit:contain;position:absolute}
.q{font-size:84px;font-weight:900;background:linear-gradient(120deg,#19E4F8,#3C6CF0 52%,#8828DE);-webkit-background-clip:text;color:transparent}
.lk{position:absolute;right:-14px;bottom:-14px;font-size:44px}
.snum{position:absolute;left:-14px;top:-14px;width:46px;height:46px;border-radius:50%;background:#0B0F17;border:3px solid #5ED3E6;
  font-style:normal;font-size:24px;font-weight:900;display:flex;align-items:center;justify-content:center}
.ring{position:absolute;width:190px;height:190px;border-radius:50%;border:6px solid transparent;opacity:0;
  background:linear-gradient(#0B0F17,#0B0F17) padding-box,conic-gradient(#19E4F8,#3C6CF0,#8828DE,#19E4F8) border-box;
  box-shadow:0 0 50px rgba(60,108,240,0.6);z-index:0}
/* perplexity */
.rows{padding:30px 30px;display:flex;flex-direction:column;gap:18px}
.crow{height:130px;border-radius:20px;background:#141b2b;display:flex;align-items:center;gap:26px;padding:0 28px}
.crow.dim{opacity:0.45}.rlg{width:76px;height:76px}.rph{width:76px;height:76px;border-radius:18px;background:#1f2738}
.rn{flex:1}.rn b{display:block;font-size:38px;font-weight:800}.rn small{font-size:25px;color:#8b93a3;font-weight:600}
.tg{width:104px;height:58px;border-radius:29px;background:#2a3245;position:relative}
.tg i{position:absolute;left:6px;top:6px;width:46px;height:46px;border-radius:50%;background:#fff}
.cur2{position:absolute;left:0;top:0;width:70px;height:70px;z-index:6;opacity:0}.cursor{width:100%;height:100%;filter:drop-shadow(0 6px 10px rgba(0,0,0,0.6))}
.srch{left:90px;right:90px;top:300px;height:360px;border-radius:36px;background:#0d111c;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;
  box-shadow:0 30px 90px rgba(0,0,0,0.55);opacity:0}
.slg2{width:130px;height:130px}
.sbar{display:flex;align-items:center;gap:20px;background:#151c2c;border-radius:40px;padding:22px 34px}
.mag{width:40px;height:40px;fill:none;stroke:#5ED3E6;stroke-width:2.6;stroke-linecap:round}
.pulse{position:absolute;left:50%;top:50%;width:420px;height:420px;margin:-210px 0 0 -210px;border-radius:50%;border:4px solid #22B8CD;opacity:0}
/* firecrawl */
.bwin{left:60px;right:60px;top:200px;border-radius:24px;background:#0d111c;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55);transform-origin:50% 0}
.shot{position:relative;overflow:hidden}.shot img{display:block;width:960px}
.scanl{position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,transparent,rgba(255,77,0,0.55),transparent);mix-blend-mode:screen;opacity:0}
.fchip{position:absolute;left:650px;top:150px;display:flex;align-items:center;gap:14px;background:#fff;color:#111;border-radius:22px;padding:14px 22px;
  box-shadow:0 18px 50px rgba(0,0,0,0.5);opacity:0}
.fcl{width:44px;height:44px}.fchip b{font-size:30px;font-weight:800}.fchip em{font-style:normal;font-size:20px;font-weight:800;color:#ff4d00;background:#fff1ea;border-radius:8px;padding:4px 10px}
.mdp{left:470px;right:50px;top:200px;height:620px;border-radius:24px;background:#0d111c;overflow:hidden;opacity:0}
.mdb{padding:24px 26px;display:flex;flex-direction:column;gap:14px}
.ml{font-family:"SF Mono",Menlo,monospace;font-size:24px;color:#cfd6e3;opacity:0;line-height:1.3}
.ml.h{color:#5ED3E6;font-weight:800;font-size:27px}.ml.h2{color:#a78bfa;font-weight:700;margin-top:10px}.ml.li{color:#e8edf7}
.kit{left:470px;right:50px;top:200px;height:620px;border-radius:24px;background:#0d111c;padding:30px 26px;opacity:0}
.sws{display:flex;gap:12px}.sw{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;opacity:0}
.sw i{width:100%;height:120px;border-radius:16px;box-shadow:0 0 0 2px rgba(255,255,255,0.12)}.sw small{font-size:17px;font-weight:700;color:#aeb8cc}
.fnts{margin-top:34px;display:flex;flex-direction:column;gap:20px}
.fn{display:flex;align-items:center;gap:22px;background:#141b2b;border-radius:16px;padding:16px 20px;opacity:0}
.fn b{font-size:52px;width:90px}.fn span{font-size:26px;font-weight:700;color:#e8edf7}
.cmp{position:absolute;left:60px;right:60px;top:260px;display:flex;gap:24px}
.cc{position:relative;flex:1;height:440px;border-radius:24px;background:#0d111c;overflow:hidden;opacity:0;box-shadow:0 20px 60px rgba(0,0,0,0.5),0 0 0 2px rgba(255,255,255,0.08)}
.ccb{height:44px;background:#151b2a;display:flex;gap:8px;align-items:center;padding:0 16px}.ccb i{width:12px;height:12px;border-radius:50%;background:#2a3245}
.ccv{padding:24px 20px}.cc span{position:absolute;left:20px;bottom:26px;font-size:24px;font-weight:700;color:#cfd6e3}
.ok{display:inline-flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;background:linear-gradient(135deg,#19E4F8,#8828DE);
  font-size:30px;font-weight:900;color:#fff;opacity:0}
.cc .ok{position:absolute;right:18px;bottom:16px}
/* posthog */
.shop{display:flex;gap:30px;padding:40px 36px}.pimg{width:380px;height:380px;border-radius:22px;background:linear-gradient(135deg,#1f2738,#2a3550)}
.pinf{flex:1;display:flex;flex-direction:column;gap:14px;padding-top:10px}
.btn2{margin-top:18px;height:84px;border-radius:18px;background:#1f2738;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800}
.btn2.pay{background:#2a3550}
.err{position:absolute;left:36px;right:36px;bottom:36px;display:flex;align-items:center;gap:18px;background:rgba(255,84,112,0.12);border:3px solid #ff5470;
  border-radius:18px;padding:20px 24px;font-size:28px;color:#ffb3c0;font-weight:600;opacity:0}
.err b{width:46px;height:46px;border-radius:50%;background:#ff5470;color:#fff;display:flex;align-items:center;justify-content:center;font-size:26px}
.err u{text-decoration:none;color:#fff;font-weight:800}
.glass{position:absolute;left:0;top:0;width:200px;height:200px;border-radius:50%;border:8px solid #F9BD2B;box-shadow:0 0 0 4px rgba(0,0,0,0.4),0 0 40px rgba(249,189,43,0.4);
  background:rgba(255,255,255,0.05);z-index:5}
.glass::after{content:"";position:absolute;right:-56px;bottom:-40px;width:80px;height:22px;border-radius:11px;background:#F9BD2B;transform:rotate(42deg)}
.fun{padding:50px 46px;display:flex;flex-direction:column;gap:34px}
.fr{display:flex;align-items:center;gap:26px}.fr span{width:170px;font-size:32px;font-weight:700;color:#cfd6e3}
.ftrk{flex:1;height:70px;border-radius:16px;background:#151c2c;overflow:hidden}
.fb{display:block;height:100%;width:0;border-radius:16px;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}
.leak{position:absolute;right:70px;bottom:120px;font-size:120px;font-weight:900;color:#ff5470;text-shadow:0 0 40px rgba(255,84,112,0.6);opacity:0}
/* playwright */
.perm{margin:40px 36px;background:#141b2b;border-radius:22px;padding:30px 30px;display:flex;flex-direction:column;gap:26px}
.phd{display:flex;align-items:center;gap:18px;font-size:30px;color:#cfd6e3}.phd b{color:#fff}
.pcode{background:#0b0f17;border-radius:14px;padding:22px 24px;font-size:26px;color:#5ED3E6}
.pbt{display:flex;justify-content:flex-end;gap:16px}.pbt span{font-size:26px;font-weight:700;padding:16px 22px;border-radius:14px;background:#1f2738;color:#cfd6e3}
.pbt .on{background:#fff;color:#0B0F17}
.bwin2{left:60px;right:60px;top:170px;height:700px;border-radius:24px;background:#0f1622;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55);opacity:0}
.form{padding:28px 40px;display:flex;flex-direction:column;gap:16px}
.fld small{display:block;font-size:22px;font-weight:700;color:#8b93a3;margin-bottom:8px}
.inp{height:74px;border-radius:14px;background:#0a1120;box-shadow:inset 0 0 0 2px rgba(94,211,230,0.25);display:flex;align-items:center;padding:0 22px;font-size:30px;font-weight:600}
.sbtn{margin-top:8px;width:260px;height:76px;border-radius:16px;background:#1f2738;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800}
.steps{left:400px;right:60px;top:700px;border-radius:22px;background:#111827;padding:20px 24px;display:flex;flex-direction:column;gap:12px;opacity:0;
  box-shadow:0 24px 60px rgba(0,0,0,0.6)}
.stp{display:flex;align-items:center;gap:14px;font-size:22px;color:#cfd6e3;opacity:0}.stp .ok{width:40px;height:40px;font-size:22px;opacity:1}
.steps .tlg2{position:absolute;right:20px;top:-26px}
/* composio */
.app{position:absolute;width:100px;height:100px;border-radius:26px;background:#111827;display:flex;align-items:center;justify-content:center;opacity:0;
  box-shadow:0 12px 30px rgba(0,0,0,0.5),0 0 0 2px rgba(255,255,255,0.08)}
.alg{width:60%;height:60%;object-fit:contain}
.col{top:170px;width:460px;height:720px;border-radius:26px;background:#0d111c;overflow:hidden;opacity:0;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
#kL{left:60px}#kR{left:560px}
.lr{display:flex;align-items:center;gap:20px;height:88px;padding:0 26px}.llg{width:54px;height:54px;object-fit:contain}
.ltrk{flex:1;height:16px;border-radius:8px;background:#1f2738;overflow:hidden}.ltrk i{display:block;height:100%;width:0;background:#8b93a3}
.lr .ok{margin-left:auto}
.bigtg{margin:20px auto 16px;width:150px;height:82px;border-radius:41px;background:#2a3245;position:relative}
.bigtg i{position:absolute;left:8px;top:8px;width:66px;height:66px;border-radius:50%;background:#fff}
#kL .wbar span,#kR .wbar span{font-size:26px;color:#fff;font-weight:800}
/* cta */
.sheet{left:60px;right:60px;top:200px;height:680px;border-radius:30px;background:#121212;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55);padding-bottom:20px}
.shd2{text-align:center;font-size:30px;font-weight:800;padding:26px 0;border-bottom:2px solid #222}
.cmt{display:flex;gap:20px;padding:22px 30px}.cmt .av{width:66px;height:66px;border-radius:50%;background:#2a2a2a;flex:none}
.cmt .av.g{background:linear-gradient(135deg,#19E4F8,#8828DE)}.cmt.mine{opacity:0}.cmt small{display:block;font-size:22px;color:#9a9a9a;font-weight:700}
.cmt b.kw{font-size:40px;font-weight:900}
.cin{position:absolute;left:24px;right:24px;bottom:26px;height:92px;border-radius:46px;background:#222;display:flex;align-items:center;padding:0 30px;font-size:34px;font-weight:800}
.cin em{font-style:normal;color:#8a8a8a;font-weight:600}.post{margin-left:auto;color:#4a9df8;font-size:28px}
.dm{left:80px;right:80px;top:150px;border-radius:30px;background:rgba(30,34,46,0.96);display:flex;align-items:center;gap:22px;padding:24px 28px;opacity:0;
  box-shadow:0 30px 80px rgba(0,0,0,0.6)}
.dml{width:84px;height:84px;flex:none}.dm b{display:block;font-size:28px;font-weight:800}.dm span{font-size:27px;color:#d7deeb;font-weight:600}
"""
DEFS2 = (f'<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="fsg2" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1040" y2="0">'
         f'<stop offset="0" stop-color="{CYAN}"/><stop offset=".52" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs></svg>')
HTML = f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
{FS_CSS}
html,body{{background:#0B0F17 !important}}
#bgz{{background:#0B0F17 !important}}
</style></head><body>{SVG_DEFS}{DEFS2}
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bgz" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="0">{blobs}</div>
  {"".join(clips)}
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(bg)}
{chr(10).join(js)}
window.__timelines["main"]=tl;</script></body></html>'''
open("index.html", "w").write(HTML)
import re as _re
ids = _re.findall(r'id="([^"]+)"', HTML)
dup = sorted({i for i in ids if ids.count(i) > 1})
assert not dup, f"duplicate ids: {dup}"
json.dump(sorted(cues, key=lambda c: c["t"]), open("../edit/sfx_cues.json", "w"), indent=0)
print(f"{len(clips)} clips, {len(cues)} sfx cues, total {TOTAL}")
print("modes", [(m, a, b) for m, a, b in MODES])
