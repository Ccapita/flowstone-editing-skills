#!/usr/bin/env python3
"""„Claude refuză REA” (FlowStone, glass, CTA REA), după reelul @jackroberts___ (DffCRViIf_V): același ritm și aceleași
trei moduri. HyperFrames cards on the full 1080x1920 navy plate; compose.py puts the video on top.
Face = video full screen · Split = cards in y 130-900, video below the hard seam y 960 · Full = cards in y 200-1170.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html, subprocess, random
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

WS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))["words"]
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {0: "Claude", 4: "refuze", 5: "REA,", 6: "unealta", 7: "virală", 9: "îți", 13: "făcută", 15: "aplicație,", 16: "dar",
          19: "folosi", 21: "continuare", 22: "și", 23: "uite", 24: "cum.", 25: "Instalezi", 26: "OpenCode,", 27: "un", 29: "open",
          31: "care", 34: "orice", 36: "Îi", 37: "adaugi", 38: "REA", 39: "ca", 42: "desface", 43: "aplicațiile.", 44: "Alegi",
          45: "DeepSeek", 50: "foarte", 51: "ieftin,", 52: "iar", 57: "aplicație", 61: "voie", 64: "analizezi.", 65: "Și", 66: "îți",
          67: "arată", 68: "exact", 70: "funcționează.", 71: "Iar", 75: "construiești", 76: "de", 78: "zero", 80: "aplicația",
          82: "Atenție,", 83: "ce", 86: "ajunge", 88: "DeepSeek,", 89: "deci", 90: "fără", 91: "date", 93: "clienți.", 94: "Vrei",
          97: "REA"}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

EDL = json.load(open("../edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def snap(t, tol=0.1):
    j = min(JOINS, key=lambda x: abs(x - t)); return j if abs(j - t) <= tol else t
_m = [0.0, T(6) - 0.04, T(9) - 0.04, T(16) - 0.04, snap(T(25) - 0.04), T(31) - 0.04, T(36) - 0.04, T(39) - 0.04,
      snap(T(44) - 0.04), T(52) - 0.04, T(68) - 0.04, snap(T(71) - 0.04), T(76) - 0.04, snap(T(82) - 0.04), snap(T(83) - 0.04),
      snap(T(94) - 0.04), TOTAL]
MODES = [(k, round(x, 3), round(y, 3)) for k, x, y in
         zip(["split", "full", "split", "full", "split", "full", "split", "full", "split", "full", "split", "full", "split",
              "face", "split", "face"], _m, _m[1:])]
json.dump(MODES, open("../edit/modes.json", "w"))
M = {k: (a, b) for k, (_, a, b) in enumerate(MODES)}

clips, js, cues = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
def clip(cid, s, e, inner, track=2, cls=""):
    clips.append(f'<div class="beat clip {cls}" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">{inner}</div>')
def typewrite(sel, text, t, dur, clicks=True, vol=0.08):
    js.append(f"(function(){{const o={{n:0}};const el=document.querySelector({J(sel)});const s={J(text)};"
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
def enter(sel, t, dy=40, d=0.26):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": d, "ease": "power3.out"}, t)
def tap(sel, t, vol=0.4):
    ft(sel, {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.7, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, vol)
def esc(s): return html.escape(s)
def logo(name, cls="lg"): return f'<img src="assets/logos/{name}" class="{cls}"/>'
DOTS = '<i></i><i></i><i></i>'
for k, m, a, b in [(k, *x) for k, x in enumerate(MODES)][1:]:
    sfx("whoosh-snap.mp3", a, 0.16)

# ---- gradient colour along x (for pixel letters)
STOPS = [(0.0, (25, 228, 248)), (0.52, (60, 108, 240)), (1.0, (136, 40, 222))]
def gc(u):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a); return "#%02x%02x%02x" % tuple(round(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return "#8828de"
BITS = {"R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"]}
def pixel_word(pid, P, gap, x0, y0, word="REA", shadow=True):
    """Absolutely positioned pixel letters; returns (html, list of per-letter class names)."""
    out, W = [], len(word) * 5 * P + (len(word) - 1) * gap
    for li, ch in enumerate(word):
        for r, row in enumerate(BITS[ch]):
            for c, b in enumerate(row):
                if b != "1": continue
                x = li * (5 * P + gap) + c * P
                out.append(f'<i class="px {pid}L{li}" style="left:{x0 + x}px;top:{y0 + r * P}px;width:{P}px;height:{P}px;'
                           f'background:{gc(x / W)};{"box-shadow:" + str(max(3, P // 7)) + "px " + str(max(3, P // 7)) + "px 0 #050812" if shadow else ""}"></i>')
    return "".join(out), [f".{pid}L{li}" for li in range(len(word))]

# ================================================================== 1. hook: Claude Code refuses REA (split)
s, e = M[0]
clip("hook", s, e,
     '<div class="cwin fsedge abs mono" id="cw"><div class="cbar">' + DOTS + '<span>Claude Code</span></div>'
     '<div class="chd">' + logo("claude-color.svg", "clogo") + '<div><b>Claude Code</b><small>Opus 5.5</small></div></div>'
     '<div class="cprompt"><span class="xt">&gt;</span> folosește <span class="xt">REA</span> pe aplicația mea</div>'
     '<div class="cstat"><span id="cst1">⠋ Analizez…</span><span id="cst2" class="red">✕ Oprit</span></div>'
     '<div class="ctrack"><div class="cfill" id="cfill"></div><div class="cknob" id="cknob"></div></div>'
     '<div class="cerr" id="cerr"><span id="cerrt"></span><span class="cur">▍</span></div></div>')
ft("#cw", {"scale": 0.97}, {"scale": 1, "duration": 0.45, "ease": "power2.out"}, 0.0, ir=False)
ft("#cfill", {"width": "6%"}, {"width": "58%", "duration": T(4) - 0.05, "ease": "power1.out"}, 0.0)
ft("#cknob", {"left": "6%"}, {"left": "58%", "duration": T(4) - 0.05, "ease": "power1.out"}, 0.0)
st("#cst1", {"display": "none"}, T(4)); st("#cst2", {"display": "inline"}, T(4))
st("#cfill", {"background": RED}, T(4)); st("#cknob", {"background": RED}, T(4))
ft("#cw", {"x": 0}, {"x": 10, "duration": 0.05, "yoyo": True, "repeat": 3, "ease": "none"}, T(4), ir=False)
sfx("thud.wav", T(4), 0.32)
enter("#cerr", T(4) + 0.06, 20, 0.18)
typewrite("#cerrt", "Nu te pot ajuta cu asta.", T(4) + 0.12, min(0.5, M[0][1] - T(4) - 0.2))

# ================================================================== 2. REA pixel logo + GitHub stars (full)
s, e = M[1]
P, GAP = 38, 44
pw, letters = pixel_word("rl", P, GAP, (1080 - (15 * P + 2 * GAP)) // 2, 790)
NPT = 14
random.seed(7)
sparks = "".join(f'<i class="spk" id="spk{k}" style="left:{300 + random.randint(0, 480)}px;top:{820 + random.randint(0, 240)}px;'
                 f'background:{gc(random.random())}"></i>' for k in range(NPT))
clip("rea", s, e,
     f'{pw}{sparks}<div class="ghs fsedge abs" id="ghs">{logo("github_w.svg", "ghl")}<div><small>GitHub ★</small>'
     f'<b id="ghn">440.000</b></div></div>')
for li, sel in enumerate(letters):
    t0 = s + 0.02 + li * 0.13
    js.append(f'tl.fromTo("{sel}",{{opacity:0,y:-70}},{{opacity:1,y:0,duration:0.22,ease:"back.out(2.2)",stagger:{{each:0.006,from:"random"}}}},{t0:.3f});')
    sfx("pop.mp3", t0 + 0.1, 0.18)
for k in range(NPT):
    t0 = s + 0.12 + (k % 3) * 0.13
    ft(f"#spk{k}", {"opacity": 1, "x": 0, "y": 0}, {"opacity": 0, "x": random.randint(-160, 160), "y": random.randint(-140, 120),
                                                    "duration": 0.6, "ease": "power2.out"}, t0)
pop("#ghs", T(7) - 0.06)
js.append(f"(function(){{const o={{v:440000}};const el=document.querySelector('#ghn');tl.to(o,{{v:448372,duration:0.5,ease:'power2.out',"
          f"immediateRender:false,onUpdate:()=>{{el.textContent=Math.round(o.v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,'.');}}}},{T(7):.3f});}})();")
for k in range(5): sfx("caption-mouse-down.wav", T(7) + k * 0.09, 0.07)

# ================================================================== 3. app tiles + scan (split)
s, e = M[2]
ICONS = {
    "cal": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "chat": '<path d="M4 5h16v11H10l-6 4z"/>',
    "cart": '<path d="M3 4h2l2.4 11h10.2l2-8H6.3"/><circle cx="9.5" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>',
    "music": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "cam": '<rect x="3" y="7" width="18" height="13" rx="3"/><path d="M8.5 7l1.8-3h3.4l1.8 3"/><circle cx="12" cy="13.5" r="3.4"/>',
    "wallet": '<rect x="3" y="6" width="18" height="14" rx="3"/><path d="M3 10.5h18M16 15h2"/>',
    "chart": '<path d="M5 20V11M11 20V5M17 20v-7M3 20h18"/>',
}
BGS = ["linear-gradient(135deg,#19E4F8,#3C6CF0)", "#25D366", "linear-gradient(135deg,#ff9f43,#ff6b3d)", "linear-gradient(135deg,#14d3b4,#0f9f8c)",
       "linear-gradient(135deg,#ff5fa2,#e0367d)", "linear-gradient(135deg,#3C6CF0,#8828DE)", "linear-gradient(135deg,#4f7cff,#2a4fd6)",
       "linear-gradient(135deg,#f6c445,#f08a24)"]
def svgi(k, cls="ico"): return f'<svg class="{cls}" viewBox="0 0 24 24">{ICONS[k]}</svg>'
tiles = "".join(f'<div class="tile" id="tl{k}" style="left:{91 + (k % 4) * 236}px;top:{300 + (k // 4) * 236}px;background:{BGS[k]}">{svgi(n)}</div>'
                for k, n in enumerate(ICONS))
clip("apps", s, e, tiles + '<div class="scan" id="scan"></div>')
for k in range(8):
    pop(f"#tl{k}", s + 0.02 + k * 0.08, s=(k % 2 == 0), vol=0.16)
ft("#scan", {"x": -200, "opacity": 0}, {"x": 1120, "opacity": 1, "duration": 0.95, "ease": "power1.inOut"}, T(13) - 0.1)
for k in range(8):
    ft(f"#tl{k}", {"filter": "brightness(1)"}, {"filter": "brightness(1.45)", "duration": 0.12, "yoyo": True, "repeat": 1},
       T(13) - 0.1 + 0.95 * ((91 + (k % 4) * 236 + 95 + 200) / 1320), ir=False)
sfx("whoosh-snap.mp3", T(13) - 0.08, 0.12)

# ================================================================== 4. barrier + gradient wire (full)
s, e = M[3]
mini, mletters = pixel_word("mr", 13, 14, 540 - (15 * 13 + 28) // 2, 322, shadow=False)
clip("wire", s, e,
     f'<div class="pole" id="pole"></div>{mini}'
     '<svg class="wsvg" viewBox="0 0 1080 1920"><path id="wpath" d="M60 900 H400 V290 H680 V900 H1020" pathLength="1"/></svg>'
     '<i class="wcap" id="wc0" style="left:44px;top:884px"></i><i class="wcap end" id="wc1" style="left:1004px;top:884px"></i>'
     '<i class="wring" id="wring" style="left:952px;top:832px"></i>')
pop("#pole", s + 0.02, vol=0.14)
for sel in mletters: ft(sel, {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0, "duration": 0.2, "ease": "back.out(2)"}, s + 0.1)
pop("#wc0", T(16), vol=0.14)
FR = [(T(16) + 0.02, 0.3, 0.156), (T(18), 0.75, 0.564), (T(21) + 0.3, 0.28, 0.844), (T(23), 0.28, 1.0)]
prev = 1.0
for t0, d, f in FR:
    ft("#wpath", {"strokeDashoffset": prev}, {"strokeDashoffset": 1 - f, "duration": d, "ease": "power1.inOut"}, t0, ir=(prev == 1.0))
    sfx("whoosh-snap.mp3", t0, 0.08); prev = 1 - f
pop("#wc1", T(23) + 0.26, vol=0.22)
ft("#wring", {"opacity": 0.9, "scale": 0.3}, {"opacity": 0, "scale": 1.8, "duration": 0.6, "ease": "power2.out"}, T(24), ir=False)

# ================================================================== 5. OpenCode: wordmark + terminal + price/code rows (split)
s, e = M[4]
TL = ["Caut butonul de programare în cod.", "• Grep  \"programare|booking\"   12 rezultate", "• Read  src/Header.jsx",
      "L-am găsit în Header.jsx. Îl fac albastru."]
clip("oc", s, e,
     f'{logo("opencode_word.svg", "ocw")}'
     '<div class="ocw2 mono" id="ocwin"><div class="ocu">găsește butonul de programare și fă-l albastru</div>'
     + "".join(f'<div class="ocl {"dim" if k in (1, 2) else ""}" id="ocl{k}">{esc(x)}</div>' for k, x in enumerate(TL)) +
     '<div class="ocrows"><div class="ocr" id="ocr0"><span class="k">Preț</span><span id="ocv0"></span></div>'
     '<div class="ocr" id="ocr1"><span class="k">Cod</span><span id="ocv1"></span></div></div></div>')
ft(".ocw", {"opacity": 0, "y": -24}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s + 0.02)
enter("#ocwin", s + 0.04, 40, 0.3)
for k in range(4): ft(f"#ocl{k}", {"opacity": 0, "x": -12}, {"opacity": 1, "x": 0, "duration": 0.16}, s + 0.3 + k * 0.22)
st("#ocr0", {"opacity": 1}, T(27)); typewrite("#ocv0", "0 $", T(27), 0.2)
st("#ocr1", {"opacity": 1}, T(29) - 0.05); typewrite("#ocv1", "open source · MIT", T(29) - 0.05, 0.45)

# ================================================================== 6. any model: scrolling list (full)
s, e = M[5]
MODELS = [("Claude", "claude-color.svg"), ("GPT", "openai_w.svg"), ("Gemini", "gemini-color.svg"), ("DeepSeek", "deepseek-color.svg"),
          ("GLM", "zhipu-color.svg"), ("Kimi", "kimi_w.svg"), ("Qwen", "qwen-color.svg"), ("Llama", "meta-color.svg"),
          ("Mistral", "mistral-color.svg"), ("Grok", "grok_w.svg"), ("MiniMax", "minimax-color.svg"), ("Claude", "claude-color.svg"),
          ("GPT", "openai_w.svg"), ("Gemini", "gemini-color.svg"), ("DeepSeek", "deepseek-color.svg"), ("GLM", "zhipu-color.svg")]
rows = "".join(f'<div class="mrow">{logo(f, "mlg")}<b>{n}</b></div>' for n, f in MODELS)
clip("models", s, e, f'<div class="mcard fsedge abs" id="mcard"><div class="mlist" id="mlist">{rows}</div></div><div class="mframe" id="mframe"></div>')
enter("#mcard", s + 0.02, 40, 0.24)
pop("#mframe", s + 0.1, vol=0.14)
ft("#mlist", {"y": -2 * 120}, {"y": -10 * 120, "duration": e - s - 0.2, "ease": "power2.inOut"}, s + 0.06)
for k in range(8): sfx("caption-mouse-down.wav", s + 0.25 + k * 0.17, 0.06)

# ================================================================== 7. REA cartridge into OpenCode (split)
s, e = M[6]
cart, cl = pixel_word("ct", 15, 16, 81, 70, shadow=False)
clip("cartr", s, e,
     f'<div class="cart" id="cart">{cart}<div class="clines"><i></i><i></i><i></i><i></i></div></div>'
     f'<div class="dev" id="dev"><div class="devslot"></div><div class="devtile">{logo("opencode_mark.svg", "ocm")}</div>'
     '<div class="devr"><b>OpenCode</b><div class="dtrack"><div class="dfill" id="dfill"></div></div>'
     '<div class="dsq"><i id="dq0"></i><i id="dq1"></i><i id="dq2"></i><i id="dq3"></i></div></div></div>')
enter("#dev", s + 0.02, 40, 0.24)
ft("#cart", {"opacity": 0, "y": -60}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, s + 0.04)
to("#cart", {"y": 250, "duration": 0.32, "ease": "power3.in"}, T(38) - 0.2)
ft("#dev", {"y": 0}, {"y": 10, "duration": 0.07, "yoyo": True, "repeat": 1}, T(38) + 0.12, ir=False)
sfx("thud.wav", T(38) + 0.12, 0.22)
ft("#dfill", {"width": "0%"}, {"width": "100%", "duration": e - T(38) - 0.25, "ease": "power1.inOut"}, T(38) + 0.14)
for k in range(4):
    ft(f"#dq{k}", {"background": "#2a2f3a"}, {"background": [CYAN, BLUE, "#6a4fe8", VIOLET][k], "duration": 0.06}, T(38) + 0.2 + k * 0.1)
    sfx("caption-mouse-down.wav", T(38) + 0.2 + k * 0.1, 0.08)

# ================================================================== app builder (cards 8, 10)
DAYS = [("L", 9), ("M", 10), ("M", 11), ("J", 12), ("V", 13), ("S", 14), ("D", 15)]
SLOTS = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"]
BELL = '<svg class="bell" viewBox="0 0 24 24"><path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg>'
def app(p, left, top, scale=1.0):
    days = "".join(f'<div class="day {"on" if n == 12 else ""}" id="{p}d{n}"><small>{d}</small><b>{n}</b></div>' for d, n in DAYS)
    slots = "".join(f'<div class="slot {"on" if t == "09:30" else ""} {"busy" if t == "10:00" else ""}" id="{p}s{k}">{t}</div>'
                    for k, t in enumerate(SLOTS))
    return (f'<div class="aw" id="{p}w" style="left:{left}px;top:{top}px;transform:scale({scale});transform-origin:50% 0">'
            f'<div class="awbg" id="{p}bg"><div class="wbar">{DOTS}<span class="url">programari.app</span></div></div>'
            f'<div class="pc phead" id="{p}h"><div class="atile">{svgi("cal", "aic")}</div><b>Programări</b><span id="{p}bell">{BELL}</span></div>'
            f'<div class="pc pdays" id="{p}days">{days}</div>'
            f'<div class="pc pslots" id="{p}slots">{slots}</div>'
            f'<div class="pc pform" id="{p}form"><div class="fld"><small>Nume</small><i></i></div><div class="fld"><small>Telefon</small><i></i></div></div>'
            f'<div class="pc pbtn" id="{p}btn">Rezervă</div></div>')
CORNERS = '<i class="cn tl"></i><i class="cn tr"></i><i class="cn bl"></i><i class="cn br"></i>'

# ================================================================== 8. deconstruct the app (full)
s, e = M[7]
clip("dec", s, e, app("a", 160, 250)
     + f'<div class="brk" id="brk8" style="left:130px;top:220px;width:820px;height:880px">{CORNERS}</div>'
     '<div class="pc pdb" id="adb"><svg viewBox="0 0 24 24" class="dbi"><ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/>'
     '<path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/></svg></div>'
     '<div class="pc prule mono" id="arule"><span class="k">SLOT</span> 30 min<br><span class="k">ORE</span> 9–18</div>')
enter("#aw", s + 0.02, 30, 0.24)
ft("#brk8", {"opacity": 0, "scale": 1.12}, {"opacity": 1, "scale": 1, "duration": 0.24, "ease": "power3.out"}, T(39) + 0.02)
sfx("pop.mp3", T(39) + 0.02, 0.16)
D = T(42) - 0.02
to("#brk8", {"opacity": 0, "scale": 1.08, "duration": 0.18}, D)
to("#abg", {"opacity": 0.1, "duration": 0.25}, D)
PIECES = [("#ah", -70, -60, -4), ("#adays", 60, -15, 3), ("#aslots", -60, 25, -2.5), ("#aform", 70, 55, 3), ("#abtn", -40, 85, -5)]
for k, (sel, dx, dy, r) in enumerate(PIECES):
    ft(sel, {"x": 0, "y": 0, "rotation": 0, "backgroundColor": "rgba(23,30,46,0)", "boxShadow": "0 0 0 0 rgba(0,0,0,0)"},
       {"x": dx, "y": dy, "rotation": r, "backgroundColor": "rgba(23,30,46,0.97)", "boxShadow": "0 18px 50px rgba(0,0,0,0.55), 0 0 0 2px rgba(94,211,230,0.35)",
        "duration": 0.42, "ease": "back.out(1.6)"}, D + k * 0.04)
sfx("whoosh-snap.mp3", D, 0.22); sfx("pop.mp3", D + 0.1, 0.16)
pop("#adb", T(43) - 0.02, vol=0.18); pop("#arule", T(43) + 0.14, vol=0.18)

# ================================================================== 9. /models: pick DeepSeek V4.1 Flash (split)
s, e = M[8]
ML = [("Claude Opus 5.5", "claude-color.svg"), ("GPT 6 Luna", "openai_w.svg"), ("GLM 5.3 Flash", "zhipu-color.svg"),
      ("DeepSeek V4.1 Flash", "deepseek-color.svg"), ("Muse Spark 1.3", "meta-color.svg")]
mrows = "".join(f'<div class="srow2" id="sr{k}">{logo(f, "slg")}<span>{n}</span>{"<em id=price>0,17 $ / 1M tokeni</em>" if k == 3 else ""}</div>'
                for k, (n, f) in enumerate(ML))
clip("pick", s, e, f'<div class="mwin fsedge abs mono" id="mwin"><div class="cbar">{DOTS}<span>OpenCode /models</span></div>'
     f'<div class="mhd">Alege modelul</div><div class="mrows"><div class="hl" id="hl"></div>{mrows}</div></div>')
enter("#mwin", s + 0.02, 40, 0.26)
to("#hl", {"y": 3 * 104, "duration": 0.34, "ease": "power3.inOut"}, T(45) - 0.06)
sfx("caption-mouse-down.wav", T(45) - 0.06, 0.18); sfx("caption-mouse-down.wav", T(45) + 0.06, 0.14); sfx("caption-mouse-down.wav", T(45) + 0.16, 0.14)
ft("#price", {"opacity": 0, "scale": 0.6, "x": 30}, {"opacity": 1, "scale": 1, "x": 0, "duration": 0.3, "ease": "back.out(2)"}, T(50))
sfx("pop.mp3", T(50), 0.24)
ft("#price", {"boxShadow": "0 0 0 0 rgba(25,228,248,0)"}, {"boxShadow": "0 0 34px 6px rgba(60,108,240,0.7)", "duration": 0.25, "yoyo": True, "repeat": 1},
   T(51), ir=False)

# ================================================================== 10. give it an app you may analyse + it shows you (full)
s, e = M[9]
CURSOR = ('<svg class="cursor" id="cur10" viewBox="0 0 24 24"><path d="M4 2l16 9.5-7 1.6 4.2 7.6-3 1.6-4.2-7.7L4 19.5z" '
          'fill="#fff" stroke="#0B0F17" stroke-width="1.4" stroke-linejoin="round"/></svg>')
SHIELD = ('<svg viewBox="0 0 24 24" class="shd"><path d="M12 2l8 3.2v6.1c0 5-3.4 8.9-8 10.7-4.6-1.8-8-5.7-8-10.7V5.2z" fill="url(#fsg)"/>'
          '<path d="M8 12.3l2.7 2.7L16.4 9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
clip("give", s, e, app("b", 160, 250, 0.86)
     + f'<div class="brk" id="brk10" style="left:150px;top:228px;width:780px;height:752px">{CORNERS}</div>'
     f'<div class="shw" id="shw">{SHIELD}</div>'
     '<div class="hb" id="hb0"></div><div class="hb" id="hb1"></div><div class="hb" id="hb2"></div>'
     '<svg class="arc" viewBox="0 0 1080 1920"><defs><mask id="arcm" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">'
     '<path id="arcmp" d="M 600 612 C 700 640, 700 760, 600 800 C 900 820, 900 520, 806 396" pathLength="1"/></mask></defs>'
     '<path id="arcp" mask="url(#arcm)" d="M 600 612 C 700 640, 700 760, 600 800 C 900 820, 900 520, 806 396"/></svg>'
     '<div class="chips mono"><div class="chp" id="ch0"><i style="background:#19E4F8"></i>SLOT: 30 min</div>'
     '<div class="chp" id="ch1"><i style="background:#3C6CF0"></i>PROGRAM: 9–18</div>'
     '<div class="chp" id="ch2"><i style="background:#8828DE"></i>REMINDER: 24h</div></div>'
     + CURSOR + '<span class="rip" id="rp10"></span>')
ft("#bw", {"opacity": 0, "y": 30, "scale": 0.84}, {"opacity": 1, "y": 0, "scale": 0.86, "duration": 0.24, "ease": "power3.out"}, s + 0.02)
ft("#cur10", {"x": 860, "y": 1180, "opacity": 0}, {"x": 528, "y": 474, "opacity": 1, "duration": T(57) - s - 0.1, "ease": "power2.inOut"}, s + 0.05)
st("#rp10", {"left": 480, "top": 420}, s)
tap("#rp10", T(57))
ft("#cur10", {"scale": 1}, {"scale": 0.86, "duration": 0.07, "yoyo": True, "repeat": 1}, T(57), ir=False)
ft("#brk10", {"opacity": 0, "scale": 1.14}, {"opacity": 1, "scale": 1, "duration": 0.26, "ease": "power3.out"}, T(57) + 0.04)
ft("#shw", {"opacity": 0, "scale": 0.3, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.34, "ease": "back.out(2.2)"}, T(61) - 0.04)
sfx("pop.mp3", T(61) - 0.04, 0.26)
to("#cur10", {"opacity": 0, "duration": 0.2}, T(64))
# „Și îți arată”: hit boxes on day 12 / slot 09:30 / bell, flow arc, rule chips
HB = [("#hb0", 498, 426, 84, 110), ("#hb1", 444, 569, 192, 82), ("#hb2", 772, 330, 64, 62)]
for k, (sel, x, y, w, h) in enumerate(HB):
    st(sel, {"left": x, "top": y, "width": w, "height": h}, s)
    ft(sel, {"opacity": 0, "scale": 1.3}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "power3.out"}, T(65) + k * 0.08)
ft("#arcmp", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 0.5, "ease": "power1.inOut"}, T(65) + 0.05)
sfx("whoosh-snap.mp3", T(65), 0.14)
for k in range(3): pop(f"#ch{k}", T(66) + k * 0.12, vol=0.16)

# ================================================================== 11. booking.js, highlight the reminder rule (split)
s, e = M[10]
CODE = [("const", " CONFIG = {"), ("", "  SLOT_MINUTES: <n>30</n>,"), ("", "  OPEN_HOUR: <n>9</n>,"), ("", "  CLOSE_HOUR: <n>18</n>,"),
        ("", "  BUFFER_MINUTES: <n>10</n>,"), ("", "  MAX_PER_DAY: <n>16</n>,"), ("", "  REMINDER_HOURS: <n>24</n>,"), ("", "};"),
        ("function", " nextFreeSlot(day) {"), ("", "  const busy = day.bookings;"), ("", "  return SLOTS.find(s =&gt; !busy[s]);"), ("", "}")]
code = "".join(f'<div class="cl" id="cl{k}"><u>{k + 1}</u><span><kw>{a}</kw>{b.replace("<n>", "<nb>").replace("</n>", "</nb>")}</span></div>'
               for k, (a, b) in enumerate(CODE))
clip("code", s, e, f'<div class="kwin fsedge abs mono" id="kwin"><div class="cbar">{DOTS}<span>booking.js</span></div>'
     f'<div class="kbody"><div class="kscr" id="kscr">{code}</div></div></div>')
enter("#kwin", s + 0.02, 40, 0.24)
ft("#kscr", {"y": 40}, {"y": -40, "duration": e - s, "ease": "power1.out"}, s)
ft("#cl6", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.32, "ease": "power2.out"}, T(70))
sfx("whoosh-snap.mp3", T(70), 0.12)

# ================================================================== 12. pixel build -> working version (full)
s, e = M[11]
random.seed(3)
CW, CH_, CS = 20, 15, 40
order = sorted(range(CW * CH_), key=lambda k: (k % CW + (CH_ - 1 - k // CW)) + random.random() * 4)
cells = "".join(f'<i class="cell" id="ce{k}" style="left:{(k % CW) * CS}px;top:{(k // CW) * CS}px"></i>' for k in range(CW * CH_))
def widget(p, fancy=False):
    days = "".join(f'<div class="wd {"on" if n == 12 else ""}"><small>{d}</small><b>{n}</b></div>' for d, n in DAYS[:5])
    slots = "".join(f'<div class="ws {"on" if k == 1 else ""}" id="{p}ws{k}">{t}</div>' for k, t in enumerate(SLOTS[:3]))
    head = (f'<div class="whd"><img src="assets/logos/flowstone.png" class="wtile"/><b>Programări</b></div>' if fancy else
            '<div class="whd"><i class="wph"></i><b>Programări</b></div>')
    return (f'<div class="wgt {"fancy" if fancy else "plain"}" id="{p}wgt">{head}<div class="wdays">{days}</div><div class="wslots">{slots}</div>'
            f'<div class="wsl"><small>Durată</small><div class="wtr"><div class="wtf" id="{p}wtf"></div><i class="wkn" id="{p}wkn"></i></div><b><span id="{p}wd0">30 min</span><span id="{p}wd1" style="display:none">45 min</span></b></div>'
            f'<div class="wbtn" id="{p}wbtn">Rezervă</div></div>')
clip("build", s, e, f'<div class="bwin fsedge abs" id="bwin"><div class="wbar">{DOTS}<span class="url">aplicatia-ta.app</span></div>'
     f'<div class="bbody">{widget("p")}<div class="cells" id="cells">{cells}</div></div><span class="rip" id="rp12"></span></div>')
enter("#bwin", s + 0.02, 30, 0.22)
NC = CW * CH_
for r, k in enumerate(order):
    ft(f"#ce{k}", {"opacity": 0}, {"opacity": 1, "duration": 0.04}, s + 0.06 + 0.5 * r / NC)
for k in range(6): sfx("caption-mouse-down.wav", s + 0.08 + k * 0.08, 0.06)
to("#cells", {"opacity": 0, "duration": 0.16}, s + 0.62)
sfx("pop.mp3", s + 0.62, 0.2)
to("#pwkn", {"left": "62%", "duration": 0.3, "ease": "power2.inOut"}, T(75)); to("#pwtf", {"width": "62%", "duration": 0.3, "ease": "power2.inOut"}, T(75))
st("#pwd0", {"display": "none"}, T(75) + 0.18); st("#pwd1", {"display": "inline"}, T(75) + 0.18)
ft("#pwbtn", {"scale": 1}, {"scale": 0.92, "duration": 0.07, "yoyo": True, "repeat": 1}, T(75) + 0.36, ir=False)
st("#rp12", {"left": 340, "top": 480}, s); tap("#rp12", T(75) + 0.36)

# ================================================================== 13. gradient wipe -> your app (split)
s, e = M[12]
clip("wipe", s, e, f'<div class="wpw" id="wpw"><div class="wlay" id="wl0">{widget("q")}</div>'
     f'<div class="wlay" id="wl1">{widget("r", True)}</div><i class="wline" id="wline"></i></div>')
enter("#wpw", s + 0.02, 30, 0.22)
WIPE0, WIPE1 = T(76) + 0.02, T(80) + 0.2
ft("#wl1", {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)", "duration": WIPE1 - WIPE0, "ease": "power1.inOut"}, WIPE0)
ft("#wline", {"left": "0%", "opacity": 1}, {"left": "100%", "duration": WIPE1 - WIPE0, "ease": "power1.inOut"}, WIPE0)
to("#wline", {"opacity": 0, "duration": 0.12}, WIPE1)
sfx("whoosh-snap.mp3", WIPE0, 0.2)
ft("#rwgt", {"boxShadow": "0 0 0 0 rgba(60,108,240,0)"}, {"boxShadow": "0 0 60px 8px rgba(60,108,240,0.55)", "duration": 0.3, "yoyo": True, "repeat": 1},
   T(81), ir=False)
sfx("pop.mp3", T(81), 0.18)

# ================================================================== 15-16. data goes to DeepSeek / no client data (split)
s, e = M[14]
FILE = '<svg viewBox="0 0 24 24" class="fic"><path d="M6 2h8l5 5v15H6z" fill="#1b2336" stroke="#5ED3E6" stroke-width="1.4"/><path d="M14 2v5h5" fill="none" stroke="#5ED3E6" stroke-width="1.4"/><path d="M9 12h7M9 15h7M9 18h4" stroke="#8b93a3" stroke-width="1.4"/></svg>'
SRV = (f'<div class="srv fsedge abs" id="srv">{logo("deepseek-color.svg", "dsl")}'
       '<div class="rack"><i><b id="led0"></b></i><i><b id="led1"></b></i><i><b id="led2"></b></i></div></div>')
d1 = T(89) - 0.04
clip("flow", s, d1,
     f'<div class="mini fsedge abs" id="mini"><div class="wbar">{DOTS}</div><div class="mfiles">{FILE}{FILE}{FILE}</div></div>'
     f'<svg class="dash" viewBox="0 0 1080 1920"><path d="M420 500 H660" id="dsh"/></svg>{SRV}'
     + "".join(f'<div class="fly" id="fly{k}">{FILE}</div>' for k in range(3)))
enter("#mini", s + 0.02, 30, 0.22); enter("#srv", s + 0.08, 30, 0.22)
ft("#dsh", {"strokeDashoffset": 0}, {"strokeDashoffset": -120, "duration": d1 - s, "ease": "none"}, s)
for k in range(3):
    t0 = T(83) + k * 0.3
    ft(f"#fly{k}", {"x": 0, "y": 0, "opacity": 0, "scale": 0.7}, {"x": 330, "y": 0, "opacity": 1, "scale": 1, "duration": 0.42, "ease": "power2.in"}, t0)
    to(f"#fly{k}", {"opacity": 0, "scale": 0.4, "duration": 0.1}, t0 + 0.42)
    ft(f"#led{k}", {"background": "#2a2f3a"}, {"background": "#4ade80", "duration": 0.05}, t0 + 0.44)
    sfx("whoosh-snap.mp3", t0, 0.09); sfx("caption-mouse-down.wav", t0 + 0.44, 0.12)
ft("#srv", {"scale": 1}, {"scale": 1.07, "duration": 0.14, "yoyo": True, "repeat": 1}, T(88), ir=False)
sfx("pop.mp3", T(88), 0.2)

s2, e2 = d1, M[14][1]
NO = ('<svg viewBox="0 0 24 24" class="noi"><circle cx="12" cy="12" r="9.5" fill="none" stroke="#ff5470" stroke-width="2.6"/>'
      '<path d="M5.4 18.6L18.6 5.4" stroke="#ff5470" stroke-width="2.6" stroke-linecap="round"/></svg>')
clip("nodata", s2, e2,
     '<div class="ccard fsedge abs" id="ccard"><div class="cav">MP</div><div class="cfl"><small>Nume</small><b class="blr">Maria Popescu</b></div>'
     '<div class="cfl"><small>Telefon</small><b class="blr">0745 218 903</b></div><div class="cfl"><small>Email</small><b class="blr">maria.p@gmail.com</b></div>'
     '<div class="cx" id="cx">✕</div></div>'
     f'<svg class="dash" viewBox="0 0 1080 1920"><path d="M470 500 H660" id="dsh2"/></svg>{SRV.replace("id=\"srv\"", "id=\"srv2\"").replace("led", "lx")}'
     f'<div class="nob" id="nob">{NO}</div>')
enter("#ccard", s2 + 0.02, 30, 0.22)
ft("#srv2", {"opacity": 1}, {"opacity": 0.45, "duration": 0.2}, s2 + 0.05)
ft("#dsh2", {"strokeDashoffset": 0}, {"strokeDashoffset": -120, "duration": e2 - s2, "ease": "none"}, s2)
to("#ccard", {"x": 40, "duration": 0.2, "ease": "power2.in"}, T(90) - 0.06)
ft("#nob", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.26, "ease": "back.out(2.4)"}, T(90) + 0.14)
sfx("thud.wav", T(90) + 0.14, 0.32)
to("#ccard", {"x": 0, "duration": 0.3, "ease": "back.out(2)"}, T(90) + 0.16)
to("#ccard", {"boxShadow": "0 0 0 3px #ff5470, 0 0 50px rgba(255,84,112,0.45)", "duration": 0.2}, T(90) + 0.16)
ft("#ccard", {"rotation": 0}, {"rotation": 2.5, "duration": 0.05, "yoyo": True, "repeat": 3, "ease": "none"}, T(91), ir=False)
pop("#cx", T(93) - 0.02, vol=0.2)

# ================================================================== background layer: drifting soft lights (like the pastel blobs)
BLOBS = [("b0", 80, 120, 760, "rgba(25,228,248,0.30)"), ("b1", 520, 520, 820, "rgba(136,40,222,0.30)"),
         ("b2", -120, 1000, 760, "rgba(60,108,240,0.28)"), ("b3", 560, 1360, 700, "rgba(25,228,248,0.20)")]
blobs = "".join(f'<i class="blob" id="{n}" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;background:radial-gradient(circle,{c},transparent 66%)"></i>'
                for n, x, y, d, c in BLOBS)
bg = []
for k, (n, *_r) in enumerate(BLOBS):
    bg.append(f'tl.to("#{n}",{{x:{[140, -160, 180, -120][k]},y:{[90, 120, -110, -90][k]},scale:{[1.15, 0.9, 1.12, 1.1][k]},'
              f'duration:{6 + k},yoyo:true,repeat:6,ease:"sine.inOut"}},0);')

CSS = """
@font-face{font-family:"Montserrat";src:url("assets/fonts/Montserrat-VariableFont_wght.ttf") format("truetype");font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0B0F17;font-family:"Montserrat",sans-serif;color:#fff}
#root{position:relative;width:1080px;height:1920px}
#bgz{position:absolute;inset:0;overflow:hidden}
.blob{position:absolute;border-radius:50%;filter:blur(30px)}
.beat{position:absolute;inset:0}
.mono,.mono *{font-family:"SF Mono",Menlo,Monaco,monospace}
.xt{color:#5ED3E6}.red{color:#ff5470}.k{color:#5ED3E6}
.cur{color:#ff5470;animation:blink 1s steps(1) infinite;font-weight:300}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.cbar,.wbar{height:58px;display:flex;align-items:center;gap:12px;padding:0 24px;flex:none;background:#151b2a;border-radius:inherit;border-bottom-left-radius:0;border-bottom-right-radius:0}
.cbar i,.wbar i{width:16px;height:16px;border-radius:50%;background:#ff5f57;flex:none}
.cbar i:nth-child(2),.wbar i:nth-child(2){background:#febc2e}.cbar i:nth-child(3),.wbar i:nth-child(3){background:#28c840}
.cbar span{margin-left:14px;font-size:24px;color:#9aa6bd;font-weight:600}
.url{margin-left:16px;flex:1;background:#0e1320;border-radius:12px;padding:8px 18px;font-size:23px;color:#aeb8cc;font-weight:600}
/* 1 */
.cwin{left:60px;right:60px;top:250px;padding-bottom:40px;border-radius:28px;background:#0d111c;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
.chd{display:flex;align-items:center;gap:22px;padding:30px 36px 10px}.clogo{width:78px;height:78px}
.chd b{display:block;font-size:40px;font-weight:700}.chd small{font-size:24px;color:#7d889e}
.cprompt{margin:22px 36px 0;background:#161d2c;border-radius:14px;padding:22px 26px;font-size:34px;color:#e8edf7}
.cstat{margin:30px 36px 0;font-size:27px;color:#9aa6bd}#cst2{display:none}
.ctrack{position:relative;margin:16px 36px 0;height:10px;border-radius:5px;background:#252c3c}
.cfill{position:absolute;left:0;top:0;bottom:0;border-radius:5px;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}
.cknob{position:absolute;top:-17px;width:8px;height:44px;margin-left:-4px;border-radius:4px;background:#3C6CF0}
.cerr{margin:36px 36px 0;border:3px solid #ff5470;background:rgba(255,84,112,0.10);border-radius:14px;padding:20px 24px;font-size:32px;color:#ff8da0;min-height:84px;opacity:0}
/* 2 */
.px{position:absolute;border-radius:3px}
.spk{position:absolute;width:16px;height:16px;border-radius:2px;opacity:0}
.ghs{left:290px;top:470px;width:500px;height:170px;border-radius:30px;background:#111827;display:flex;align-items:center;gap:26px;padding:0 36px;box-shadow:0 24px 70px rgba(0,0,0,0.5),0 0 60px rgba(60,108,240,0.25)}
.ghl{width:80px;height:80px}.ghs small{display:block;font-size:28px;color:#9aa6bd;font-weight:700}.ghs b{font-size:76px;font-weight:900;letter-spacing:-1px}
/* 3 */
.tile{position:absolute;width:190px;height:190px;border-radius:44px;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 40px rgba(0,0,0,0.45),inset 0 2px 0 rgba(255,255,255,0.25)}
.ico{width:104px;height:104px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.scan{position:absolute;left:0;top:250px;width:150px;height:560px;border-radius:30px;background:linear-gradient(90deg,transparent,rgba(25,228,248,0.55),rgba(136,40,222,0.55),transparent);mix-blend-mode:screen;filter:blur(4px);opacity:0}
/* 4 */
.pole{position:absolute;left:495px;top:430px;width:90px;height:640px;border-radius:20px;background:repeating-linear-gradient(-45deg,#ff5470 0 34px,#f4f6fb 34px 68px);box-shadow:0 20px 60px rgba(0,0,0,0.5),0 0 50px rgba(255,84,112,0.25)}
.wsvg,.arc,.dash{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}
#wpath{fill:none;stroke:url(#fsg2);stroke-width:14;stroke-linecap:square;stroke-linejoin:miter;stroke-dasharray:1;stroke-dashoffset:1;filter:drop-shadow(0 0 14px rgba(60,108,240,0.6))}
.wcap{position:absolute;width:32px;height:32px;border-radius:5px;background:#19E4F8;opacity:0}.wcap.end{background:#8828DE}
.wring{position:absolute;width:136px;height:136px;border-radius:50%;border:5px solid #8828DE;opacity:0}
/* 5 */
.ocw{position:absolute;left:190px;top:150px;width:700px;opacity:0}
.ocw2{position:absolute;left:60px;right:60px;top:320px;height:570px;border-radius:26px;background:#0a0a0a;padding:28px 32px;box-shadow:0 30px 80px rgba(0,0,0,0.55),0 0 0 2px rgba(255,255,255,0.08)}
.ocu{border-left:6px solid #5ED3E6;background:#161616;padding:14px 18px;font-size:27px;color:#eee;border-radius:0 10px 10px 0}
.ocl{margin-top:16px;font-size:25px;color:#d6d6d6;opacity:0}.ocl.dim{color:#7a7a7a;padding-left:18px}
.ocrows{position:absolute;left:32px;right:32px;bottom:26px;display:flex;flex-direction:column;gap:12px}
.ocr{display:flex;gap:30px;font-size:34px;background:#141414;border-radius:12px;padding:12px 20px;opacity:0}.ocr .k{width:110px}
/* 6 */
.mcard{left:150px;top:300px;width:780px;height:820px;border-radius:40px;background:rgba(17,23,36,0.92);overflow:hidden;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%,#000 78%,transparent 100%)}
.mlist{position:absolute;left:0;right:0;top:350px}
.mrow{height:120px;display:flex;align-items:center;gap:34px;padding-left:120px}.mrow b{font-size:58px;font-weight:800}
.mlg{width:70px;height:70px;object-fit:contain}
.mframe{position:absolute;left:130px;top:640px;width:820px;height:140px;border-radius:30px;border:6px solid #3C6CF0;
  box-shadow:0 0 0 2px rgba(25,228,248,0.5),0 0 40px rgba(60,108,240,0.55);opacity:0}
/* 7 */
.cart{position:absolute;left:330px;top:150px;width:420px;height:400px;border-radius:26px;background:#eef3ff;box-shadow:0 20px 60px rgba(0,0,0,0.5);opacity:0}
.cart .px{border-radius:2px}
.clines{position:absolute;left:60px;right:60px;top:300px;display:flex;gap:16px}.clines i{flex:1;height:14px;border-radius:7px;background:#c9d3ea}
.dev{position:absolute;left:130px;top:520px;width:820px;height:330px;border-radius:44px;background:#14171e;display:flex;align-items:center;gap:40px;padding:0 54px;
  box-shadow:0 30px 80px rgba(0,0,0,0.6),0 0 0 2px rgba(255,255,255,0.08);z-index:2}
.devslot{position:absolute;left:190px;right:190px;top:-10px;height:22px;border-radius:11px;background:#05070b}
.devtile{width:150px;height:150px;border-radius:30px;background:#f1ecec;display:flex;align-items:center;justify-content:center;flex:none}
.ocm{width:74px;height:92px;filter:invert(1)}
.devr{flex:1}.devr b{font-size:56px;font-weight:800}
.dtrack{margin-top:20px;height:16px;border-radius:8px;background:#2a2f3a;overflow:hidden}.dfill{height:100%;width:0;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}
.dsq{display:flex;gap:16px;margin-top:22px}.dsq i{width:34px;height:34px;border-radius:6px;background:#2a2f3a}
/* app */
.aw{position:absolute;width:760px;height:830px}
.awbg{position:absolute;inset:0;border-radius:30px;background:#111827;box-shadow:0 30px 90px rgba(0,0,0,0.55),0 0 0 2px rgba(94,211,230,0.25)}
.pc{position:absolute;border-radius:22px}
.phead{left:30px;right:30px;top:78px;height:100px;display:flex;align-items:center;gap:22px;padding:0 18px}
.phead b{font-size:42px;font-weight:800;flex:1}.atile{width:70px;height:70px;border-radius:18px;background:linear-gradient(135deg,#19E4F8,#3C6CF0);display:flex;align-items:center;justify-content:center}
.aic{width:42px;height:42px;fill:none;stroke:#fff;stroke-width:2.2;stroke-linecap:round}
.bell{width:52px;height:52px;fill:none;stroke:#cfd8ea;stroke-width:2;stroke-linejoin:round}
.pdays{left:30px;right:30px;top:198px;height:140px;display:flex;gap:12px;padding:12px 14px}
.day{flex:1;border-radius:18px;background:#1b2336;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
.day small{font-size:22px;color:#8b93a3;font-weight:700}.day b{font-size:38px;font-weight:800}
.day.on{background:linear-gradient(160deg,#19E4F8,#3C6CF0 55%,#8828DE)}.day.on small{color:#fff}
.pslots{left:30px;right:30px;top:360px;height:220px;display:grid;grid-template-columns:repeat(3,1fr);gap:16px;padding:16px 14px}
.slot{border-radius:16px;background:#1b2336;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:700}
.slot.on{background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}.slot.busy{color:#4d566a;text-decoration:line-through}
.pform{left:30px;right:30px;top:600px;height:120px;display:flex;gap:18px;padding:14px}
.fld{flex:1;border-radius:16px;background:#0d1220;border:2px solid #263049;padding:12px 18px}.fld small{font-size:22px;color:#8b93a3;font-weight:700}
.fld i{display:block;height:16px;width:70%;margin-top:12px;border-radius:8px;background:#263049}
.pbtn{left:200px;right:200px;top:740px;height:70px;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:800}
.pdb{left:830px;top:240px;width:170px;height:170px;display:flex;align-items:center;justify-content:center;background:rgba(23,30,46,0.97);box-shadow:0 18px 50px rgba(0,0,0,0.55),0 0 0 2px rgba(136,40,222,0.5);opacity:0}
.dbi{width:100px;height:100px;fill:none;stroke:#8828DE;stroke-width:1.8}
.prule{left:760px;top:1040px;width:280px;padding:18px 22px;font-size:28px;line-height:44px;background:rgba(23,30,46,0.97);box-shadow:0 18px 50px rgba(0,0,0,0.55),0 0 0 2px rgba(60,108,240,0.5);opacity:0}
.brk{position:absolute;opacity:0}
.cn{position:absolute;width:70px;height:70px;border-color:#19E4F8;border-style:solid;border-width:0}
.cn.tl{left:0;top:0;border-top-width:9px;border-left-width:9px;border-color:#19E4F8}
.cn.tr{right:0;top:0;border-top-width:9px;border-right-width:9px;border-color:#3C6CF0}
.cn.bl{left:0;bottom:0;border-bottom-width:9px;border-left-width:9px;border-color:#3C6CF0}
.cn.br{right:0;bottom:0;border-bottom-width:9px;border-right-width:9px;border-color:#8828DE}
/* 9 */
.mwin{left:60px;right:60px;top:170px;height:720px;border-radius:28px;background:#0d111c;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
.mhd{padding:26px 36px 8px;font-size:32px;font-weight:700;color:#e8edf7}
.mrows{position:relative;margin:10px 24px 0}
.hl{position:absolute;left:0;right:0;top:0;height:96px;border-radius:16px;background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);box-shadow:0 0 40px rgba(60,108,240,0.45)}
.srow2{position:relative;height:96px;margin-bottom:8px;display:flex;align-items:center;gap:24px;padding:0 22px;font-size:33px;color:#e8edf7}
.slg{width:54px;height:54px;object-fit:contain}
#price{margin-left:auto;font-style:normal;font-weight:800;font-size:28px;background:#0B0F17;color:#5ED3E6;border-radius:12px;padding:8px 16px;opacity:0}
/* 10 */
.shw{position:absolute;left:850px;top:180px;width:130px;height:130px;opacity:0;filter:drop-shadow(0 10px 30px rgba(60,108,240,0.6))}.shd{width:100%;height:100%}
.hb{position:absolute;border:4px dashed #5ED3E6;border-radius:18px;opacity:0;box-shadow:0 0 20px rgba(25,228,248,0.4)}
#arcp{fill:none;stroke:url(#fsg2);stroke-width:6;stroke-dasharray:18 12;stroke-linecap:round}#arcmp{fill:none;stroke:#fff;stroke-width:20;stroke-dasharray:1;stroke-dashoffset:1}
.chips{position:absolute;left:60px;right:60px;top:1020px;display:flex;gap:16px;justify-content:center}
.chp{display:flex;align-items:center;gap:12px;background:#0d111c;border-radius:12px;padding:16px 18px;font-size:26px;font-weight:700;box-shadow:0 0 0 2px rgba(255,255,255,0.08);opacity:0}
.chp i{width:20px;height:20px;border-radius:4px}
.cursor{position:absolute;left:0;top:0;width:76px;height:76px;filter:drop-shadow(0 6px 10px rgba(0,0,0,0.6));z-index:5}
/* 11 */
.kwin{left:60px;right:60px;top:170px;height:720px;border-radius:28px;background:#0d111c;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
.kbody{position:relative;height:662px;overflow:hidden;padding:22px 0}
.cl{display:flex;gap:26px;height:56px;align-items:center;font-size:32px;color:#d7deeb;padding:0 26px;white-space:pre;
  background:linear-gradient(90deg,rgba(25,228,248,0.38),rgba(136,40,222,0.38)) no-repeat;background-size:0% 100%}
.cl u{text-decoration:none;color:#4d566a;width:40px;text-align:right}kw{color:#c792ea}nb{color:#5ED3E6;font-weight:800}
/* 12-13 */
.bwin{left:140px;top:320px;width:800px;height:760px;border-radius:30px;background:#111827;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,0.55)}
.bbody{position:relative;width:800px;height:702px}
.cells{position:absolute;left:0;top:51px;width:800px;height:600px}
.cell{position:absolute;width:40px;height:40px;background:#e9edf6;box-shadow:inset 0 0 0 1px #c7cfdf;opacity:0}
.wgt{position:absolute;left:40px;top:40px;width:720px;height:620px;border-radius:26px;padding:30px 34px;display:flex;flex-direction:column;gap:24px}
.wgt.plain{background:#e9edf3;color:#1d2330}.wgt.fancy{background:#0f1524;color:#fff;box-shadow:0 0 0 2px rgba(94,211,230,0.35)}
.whd{display:flex;align-items:center;gap:20px}.whd b{font-size:40px;font-weight:800}
.wph{width:60px;height:60px;border-radius:14px;background:#b7c0d1}.wtile{width:60px;height:60px;border-radius:14px}
.wdays{display:flex;gap:12px}.wd{flex:1;height:100px;border-radius:16px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}
.plain .wd{background:#d6dce7}.fancy .wd{background:#1b2336}.wd small{font-size:20px;font-weight:700;opacity:0.7}.wd b{font-size:34px;font-weight:800}
.plain .wd.on{background:#9aa5b8;color:#fff}.fancy .wd.on{background:linear-gradient(160deg,#19E4F8,#3C6CF0 55%,#8828DE)}
.wslots{display:flex;gap:14px}.ws{flex:1;height:70px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:700}
.plain .ws{background:#d6dce7}.fancy .ws{background:#1b2336}.plain .ws.on{background:#9aa5b8;color:#fff}.fancy .ws.on{background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}
.wsl{display:flex;align-items:center;gap:20px}.wsl small{font-size:24px;font-weight:700;opacity:0.75;width:110px}.wsl b{font-size:28px;width:110px;text-align:right}
.wtr{position:relative;flex:1;height:12px;border-radius:6px}.plain .wtr{background:#c3cad8}.fancy .wtr{background:#263049}
.wtf{position:absolute;left:0;top:0;bottom:0;width:35%;border-radius:6px}.plain .wtf{background:#8792a8}.fancy .wtf{background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE)}
.wkn{position:absolute;left:35%;top:-12px;width:36px;height:36px;margin-left:-18px;border-radius:50%;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,0.35)}
.wbtn{margin:6px auto 0;width:330px;height:84px;border-radius:20px;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:800}
.plain .wbtn{background:#1d2330;color:#fff}.fancy .wbtn{background:linear-gradient(90deg,#19E4F8,#3C6CF0,#8828DE);box-shadow:0 0 40px rgba(60,108,240,0.5)}
.wpw{position:absolute;left:180px;top:160px;width:720px;height:700px}
.wlay{position:absolute;inset:0}.wlay .wgt{left:0;top:40px}
.wline{position:absolute;top:0;width:10px;height:700px;margin-left:-5px;border-radius:5px;background:linear-gradient(180deg,#19E4F8,#3C6CF0,#8828DE);
  box-shadow:0 0 30px 6px rgba(60,108,240,0.7);opacity:0}
/* 15-16 */
.mini{left:70px;top:320px;width:350px;height:360px;border-radius:26px;background:#111827;overflow:hidden;box-shadow:0 24px 70px rgba(0,0,0,0.5)}
.mfiles{display:flex;justify-content:center;gap:12px;padding:70px 20px}.mfiles .fic{width:86px;height:86px}
.fic{width:80px;height:80px}
.fly{position:absolute;left:340px;top:450px;width:96px;height:96px;opacity:0}.fly .fic{width:96px;height:96px;filter:drop-shadow(0 0 16px rgba(25,228,248,0.6))}
#dsh,#dsh2{fill:none;stroke:url(#fsg2);stroke-width:8;stroke-dasharray:22 18;stroke-linecap:round}
.srv{left:660px;top:280px;width:350px;height:420px;border-radius:30px;background:#111827;display:flex;flex-direction:column;align-items:center;padding-top:44px;gap:30px;
  box-shadow:0 24px 70px rgba(0,0,0,0.5),0 0 60px rgba(60,108,240,0.2)}
.dsl{width:150px;height:150px}
.rack{width:250px;display:flex;flex-direction:column;gap:14px}.rack i{height:40px;border-radius:10px;background:#1b2336;display:flex;align-items:center;padding:0 16px}
.rack b{width:16px;height:16px;border-radius:50%;background:#2a2f3a}
.ccard{left:60px;top:250px;width:420px;height:500px;border-radius:30px;background:#111827;padding:34px 34px;display:flex;flex-direction:column;gap:22px;box-shadow:0 24px 70px rgba(0,0,0,0.5)}
.cav{width:96px;height:96px;border-radius:50%;background:linear-gradient(135deg,#19E4F8,#8828DE);display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:800}
.cfl small{display:block;font-size:22px;color:#8b93a3;font-weight:700}.cfl b{font-size:31px;font-weight:700}.blr{filter:blur(9px)}
.cx{position:absolute;right:-26px;top:-26px;width:88px;height:88px;border-radius:50%;background:#ff5470;display:flex;align-items:center;justify-content:center;font-size:50px;font-weight:900;
  box-shadow:0 0 40px rgba(255,84,112,0.6);opacity:0}
.nob{position:absolute;left:500px;top:430px;width:140px;height:140px;opacity:0;filter:drop-shadow(0 0 24px rgba(255,84,112,0.6))}.noi{width:100%;height:100%;background:#0B0F17;border-radius:50%}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD, "%CARD%": CARD}.items():
    CSS = CSS.replace(k, v)
DEFS2 = (f'<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="fsg2" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1040" y2="0">'
         f'<stop offset="0" stop-color="{CYAN}"/><stop offset=".52" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs></svg>')
body = "".join(clips)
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
  {body}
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
print("modes", MODES)
