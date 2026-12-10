#!/usr/bin/env python3
"""„Te recomandă ChatGPT?” (FlowStone, glass, CTA CHATGPT). HyperFrames cards on the full 1080x1920 navy plate.

Modes (compose.py puts the video and the real ChatGPT recording on top): Face = video full screen · Split = cards in
y 280-800, video below the seam (y 910) · Full = cards in y 280-1170, caption lane y ~1250 stays clear.
Beat 2 draws only the browser chrome of the real recording; compose.py paints the recording into REC_RECT.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html, subprocess
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

WS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))["words"]
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {2: "ChatGPT", 9: "Neamț,", 10: "iar", 11: "prima", 16: "agenția", 17: "mea.", 18: "Clienții", 25: "Google,", 26: "unii",
          28: "întreabă", 31: "ChatGPT.", 32: "Vrei", 41: "trei", 51: "Primul,", 57: "servicii", 62: "oraș", 64: "Al", 67: "proiecte",
          70: "recenzii", 75: "concret", 81: "Iar", 83: "treilea,", 84: "verifici", 87: "sitemap", 88: "actualizat,", 89: "pagini",
          93: "indexate", 94: "și", 96: "permis", 98: "robotul", 103: "ChatGPT", 105: "alte", 107: "Asta", 125: "Acum",
          129: "deschizi", 134: "incognito,", 136: "căutarea", 139: "întrebi", 144: "Ce", 147: "curățenie", 148: "îmi",
          151: "Iași,", 153: "exemplu?", 154: "Apare", 155: "firma", 159: "ce", 162: "ea?", 163: "Scrie", 164: "ChatGPT",
          166: "comentarii", 175: "primul", 177: "lista"}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

EDL = json.load(open("../edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def snap(t, tol=0.1):                 # put a mode switch on a jump cut when one is close (hides the cut)
    j = min(JOINS, key=lambda x: abs(x - t)); return j if abs(j - t) <= tol else t
_m = [0.0, snap(T(10) - 0.04), snap(T(32) - 0.06), snap(T(51) - 0.06), T(89) - 0.06, T(107) - 0.06, snap(T(125) - 0.06),
      snap(T(144) - 0.04), T(154) - 0.06, snap(T(163) - 0.06, 0.16), TOTAL]
MODES = [(k, round(x, 3), round(y, 3)) for k, x, y in
         zip(["full", "split", "face", "split", "full", "face", "split", "full", "split", "full"], _m, _m[1:])]
json.dump(MODES, open("../edit/modes.json", "w"))
REC_RECT = (110, 352, 860, 438)       # content box of the beat-2 browser window (compose paints the recording here)
json.dump({"rect": REC_RECT, "start": MODES[1][1], "end": T(18) - 0.06}, open("../edit/rec_layer.json", "w"))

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
def pop(sel, t, s=True, vol=0.26):
    ft(sel, POP_A, POP_B, t)
    if s: sfx("pop.mp3", t, vol)
def enter(sel, t, dy=40):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "power3.out"}, t)
def leave(cid, t):
    to(f"#{cid}", {"opacity": 0, "duration": 0.14, "ease": "power2.in"}, t - 0.14)
def tap(sel, t, vol=0.45):
    ft(sel, {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.6, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, vol)
def mark(sel, t, dur=0.35):
    ft(sel, {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": dur, "ease": "power2.out"}, t)
    sfx("whoosh-snap.mp3", t, 0.12)
def esc(s): return html.escape(s)
OAI = '<img src="assets/logos/openai_w.svg" class="oaim"/>'
TILE = '<img src="assets/logos/flowstone.png" class="fstile"/>'
DOTS = '<i></i><i></i><i></i>'
STAR = '<svg class="st on" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>'
INCOG = ('<svg viewBox="0 0 48 48" class="incsvg"><path d="M9 21h30l-3.5-11.5c-.4-1.2-1.7-1.9-2.9-1.5L24 10.5l-8.6-2.5c-1.2-.4-2.5.3-2.9 1.5z" fill="#fff"/>'
         '<rect x="5" y="21" width="38" height="3.2" rx="1.6" fill="#fff"/><circle cx="15.5" cy="33" r="5.6" fill="none" stroke="#fff" stroke-width="3"/>'
         '<circle cx="32.5" cy="33" r="5.6" fill="none" stroke="#fff" stroke-width="3"/><path d="M21 32.5c2-1.6 4-1.6 6 0" fill="none" stroke="#fff" stroke-width="3"/></svg>')
QUESTION = "ce firma care se ocupa cu website uri din piatra neamt imi recomanzi?"   # typed exactly as in the recording

# ------------------------------------------------------------------ 1. hook: ChatGPT window typing the real question (full)
s, e = 0.0, MODES[0][2]
skel = "".join(f'<div class="srow"><b></b><span><i style="width:{w1}%"></i><i style="width:{w2}%"></i></span></div>'
               for w1, w2 in ((62, 88), (48, 80), (55, 70)))
clip("hook", s, e,
     f'<div class="gwin fsedge abs" id="gw"><div class="gbar">{DOTS}<span class="gurl">chatgpt.com</span></div>'
     f'<div class="gbody"><div class="ghead" id="ghead">Where should we begin?</div>'
     f'<div class="gub" id="gub">{esc(QUESTION)}</div>'
     f'<div class="gsr" id="gsr"><span class="globe">🌐</span><span class="shim">Searching the web</span></div>'
     f'<div class="gans" id="gans"><i style="width:94%"></i><i style="width:86%"></i><i style="width:60%"></i>{skel}</div>'
     f'<div class="gcomp" id="gcomp"><span class="gplus">+</span><span class="gtx"><span id="gtx"></span><span class="cur" id="gcur">▍</span></span>'
     f'<span class="gsend" id="gsend">↑</span><span class="rip" id="rp1"></span></div></div></div>', 2)
ft("#gw", {"scale": 0.96}, {"scale": 1, "duration": 0.5, "ease": "power2.out"}, 0.0, ir=False)
typewrite("#gtx", QUESTION, 0.08, T(9) - 0.25)
ft("#gsend", {"scale": 1}, {"scale": 0.85, "duration": 0.07, "yoyo": True, "repeat": 1}, T(9))
tap("#rp1", T(9))
to("#ghead", {"opacity": 0, "y": -20, "duration": 0.06}, T(9))
st("#gtx", {"display": "none"}, T(9) + 0.06); st("#gcur", {"display": "none"}, T(9) + 0.06)
to("#gcomp", {"y": 300, "duration": 0.3, "ease": "power3.inOut"}, T(9) + 0.02)
ft("#gub", {"opacity": 0, "y": 280, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, T(9) + 0.04)
sfx("whoosh-snap.mp3", T(9) + 0.04, 0.2)
ft("#gsr", {"opacity": 0}, {"opacity": 1, "duration": 0.12}, T(9) + 0.14)
ft(".shim", {"backgroundPosition": "200% 0"}, {"backgroundPosition": "-100% 0", "duration": 0.8, "ease": "none", "repeat": 2}, T(9) + 0.14, ir=False)
ft("#gans", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.2, "ease": "power2.out"}, T(9) + 0.26)

# ------------------------------------------------------------------ 2. real recording: browser chrome only (split)
s, e = MODES[1][1], T(18) - 0.06
x, y, w, h = REC_RECT
clip("realwin", s, e, f'<div class="rwin" id="rw" style="left:{x}px;top:{y - 52}px;width:{w}px;height:{h + 52}px">'
                      f'<div class="rbar">{DOTS}<span class="rurl">chatgpt.com</span></div></div>', 3)
sfx("whoosh-snap.mp3", s, 0.18)
sfx("thud.wav", T(16), 0.35); sfx("ding.wav", T(17) + 0.05, 0.3)
leave("realwin", e)

# ------------------------------------------------------------------ 3. Google bar -> ChatGPT (split)
s, e = T(18) - 0.06, MODES[1][2]
clip("g2c", s, e,
     f'<div class="gsb fsedge abs" id="gsb"><span class="gg"><img src="assets/logos/google.svg"/></span><span class="gsq" id="gsq"></span>'
     f'<svg class="mag" viewBox="0 0 24 24"><circle cx="10" cy="10" r="6.5" fill="none" stroke="#9aa0a6" stroke-width="2.4"/><path d="M15 15l5 5" stroke="#9aa0a6" stroke-width="2.4" stroke-linecap="round"/></svg></div>'
     f'<div class="cgw fsedge abs" id="cgw"><div class="cgh"><span class="oai" id="oai">{OAI}</span><b>ChatGPT</b></div>'
     f'<div class="cgb"><span id="cgq"></span><span class="cur">▍</span></div></div>', 4)
ft("#gsb", {"opacity": 0, "y": 210, "scale": 0.97}, {"opacity": 1, "y": 170, "scale": 1, "duration": 0.24, "ease": "power3.out"}, s)
typewrite("#gsq", "agenție web Piatra Neamț", s + 0.1, 0.7)
ft(".gg", {"scale": 1}, {"scale": 1.25, "duration": 0.14, "yoyo": True, "repeat": 1}, T(25))
sfx("pop.mp3", T(25), 0.2)
to("#gsb", {"opacity": 0.35, "scale": 0.92, "y": -14, "duration": 0.32, "ease": "power3.inOut"}, T(26))
ft("#cgw", {"opacity": 0, "y": 70}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, T(26) + 0.05)
sfx("whoosh-snap.mp3", T(26) + 0.05, 0.2)
typewrite("#cgq", "Ce agenție web îmi recomanzi în Piatra Neamț?", T(28), T(31) - T(28) - 0.1)
ft("#oai", {"scale": 1, "boxShadow": "0 0 0 0 rgba(60,108,240,0)"},
   {"scale": 1.3, "boxShadow": "0 0 0 6px rgba(60,108,240,0.55)", "duration": 0.18, "yoyo": True, "repeat": 1}, T(31))
sfx("pop.mp3", T(31), 0.28)

# ------------------------------------------------------------------ 5. step 1: say clearly what you do and where (split)
s, e = MODES[3][1], T(64) - 0.06
clip("st1", s, e,
     f'<div class="num" id="n1"><span>1</span></div>'
     f'<div class="swin fsedge abs" id="sw1"><div class="wbar">{DOTS}<span class="url">stoneflow.ro</span></div>'
     f'<div class="shero"><div class="snav">{TILE}<b>FlowStone</b><span class="scta">Audit gratuit</span></div>'
     f'<div class="sh1">Creștere Solidă.<br/>Inovație Fluidă.</div>'
     f'<div class="sp">Agenție web cu sediul în <mark id="mk2">Piatra Neamț</mark>: <mark id="mk1">site&#8209;uri, automatizări AI</mark> și digital growth.</div>'
     f'</div></div>', 5)
pop("#n1", T(51), vol=0.3)
enter("#sw1", T(51) + 0.1)
ft(".sp", {"opacity": 0.4}, {"opacity": 1, "duration": 0.2}, T(53))
mark("#mk1", T(57)); mark("#mk2", T(62))
leave("st1", e)

# ------------------------------------------------------------------ 6. step 2: real projects + real review (split)
s, e = T(64) - 0.06, T(81) - 0.06
projs = [("singullum", "Singullum"), ("alviogarage", "Alvio Garage"), ("siteIM", "IacobMob")]
pcs = "".join(f'<div class="pc" id="pc{k}"><div class="pim"><img src="assets/img/{f}.webp"/></div><b>{n}</b></div>' for k, (f, n) in enumerate(projs))
clip("st2", s, e,
     f'<div class="num" id="n2"><span>2</span></div><div class="pgrid">{pcs}</div>'
     f'<div class="rv fsedge abs" id="rv"><div class="rvh"><span class="av g1 sm">DB</span><div class="rvm"><b>Daniel Belcescu</b>'
     f'<div class="rst">{"".join(f"<span id=s{k}>{STAR}</span>" for k in range(5))}</div></div>'
     f'<span class="rg"><img src="assets/logos/google.svg"/></span></div>'
     f'<p>„Foarte profesional, înțelegător și amabil. Recomand cu încredere!”</p></div>', 6)
pop("#n2", T(64), vol=0.3)
for k in range(3):
    t = T(67) - 0.08 + k * 0.13
    ft(f"#pc{k}", {"opacity": 0, "y": 60, "rotation": -6 + k * 6, "scale": 0.8},
       {"opacity": 1, "y": 0, "rotation": 0, "scale": 1, "duration": 0.34, "ease": "back.out(1.8)"}, t)
    sfx("pop.mp3", t, 0.22)
ft("#rv", {"opacity": 0, "x": 120}, {"opacity": 1, "x": 0, "duration": 0.3, "ease": "power3.out"}, T(70) - 0.05)
sfx("whoosh-snap.mp3", T(70) - 0.05, 0.18)
for k in range(5):
    ft(f"#s{k}", {"opacity": 0.15, "scale": 0.6}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "back.out(3)"}, T(70) + 0.2 + k * 0.08)
sfx("ding.wav", T(70) + 0.55, 0.22)
for k in range(3):
    ft(f"#pc{k} .pim", {"boxShadow": "0 0 0 0px rgba(60,108,240,0)"},
       {"boxShadow": "0 0 0 4px rgba(94,211,230,0.9),0 0 40px rgba(60,108,240,0.7)", "duration": 0.2, "yoyo": True, "repeat": 1},
       T(75) + k * 0.2)
    ft(f"#pc{k}", {"scale": 1}, {"scale": 1.06, "duration": 0.2, "yoyo": True, "repeat": 1}, T(75) + k * 0.2)
    sfx("pop.mp3", T(75) + k * 0.2, 0.14)
leave("st2", e)

# ------------------------------------------------------------------ 7. step 3: real sitemap.xml (split)
s, e = T(81) - 0.06, MODES[3][2]
SM = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/…">',
      '  <url>', '    <loc>https://stoneflow.ro/</loc>', '    <lastmod>2026-09-27</lastmod>', '  </url>',
      '  <url>', '    <loc>https://stoneflow.ro/portofoliu/</loc>', '    <lastmod>2026-09-27</lastmod>', '  </url>']
def xml_line(l):
    t = esc(l)
    for tag in ("url", "loc", "lastmod", "urlset"):
        t = t.replace(f"&lt;{tag}", f'<span class="xt">&lt;{tag}</span>').replace(f"&lt;/{tag}&gt;", f'<span class="xt">&lt;/{tag}&gt;</span>')
    return t
lines = "".join(f'<div class="ln{" lm" if "lastmod" in l else ""}" id="sl{k}">{xml_line(l)}</div>' for k, l in enumerate(SM))
clip("st3", s, e,
     f'<div class="num" id="n3"><span>3</span></div>'
     f'<div class="code fsedge abs" id="cw1"><div class="cbar">{DOTS}<span>stoneflow.ro/sitemap.xml</span></div><div class="cb">{lines}</div></div>', 7)
pop("#n3", T(83) - 0.08, vol=0.3)
enter("#cw1", T(84) - 0.1)
for k in range(len(SM)):
    ft(f"#sl{k}", {"opacity": 0, "x": -24}, {"opacity": 1, "x": 0, "duration": 0.16, "ease": "power2.out"}, T(84) + 0.05 + k * 0.13)
    if k % 2 == 0: sfx("caption-mouse-down.wav", T(84) + 0.05 + k * 0.13, 0.12)
for k, l in enumerate(SM):
    if "lastmod" in l:
        ft(f"#sl{k}", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.3, "ease": "power2.out"}, T(88))
sfx("ding.wav", T(88) + 0.05, 0.25)

# ------------------------------------------------------------------ 8. indexable pages + real robots.txt (full)
s, e = MODES[4][1], MODES[4][2]
PAGES = ["stoneflow.ro/", "stoneflow.ro/servicii/dezvoltare-web/", "stoneflow.ro/portofoliu/", "stoneflow.ro/contact/"]
prow = "".join(f'<div class="pr" id="pr{k}"><span class="pdoc"></span><span class="pp">{p}</span><span class="pk" id="pk{k}">✓</span></div>'
               for k, p in enumerate(PAGES))
clip("tech", s, e,
     f'<div class="pages fsedge abs" id="pg">{prow}</div>'
     f'<div class="code2 fsedge abs" id="cw2"><div class="cbar">{DOTS}<span>stoneflow.ro/robots.txt</span></div><div class="cb2">'
     f'<div class="rl" id="rl0"><span class="k">User-agent:</span> <span id="rt0"></span><span class="lg" id="lg0">{OAI}</span></div>'
     f'<div class="rl dim" id="rl1"><span class="k">User-agent:</span> ClaudeBot<span class="lg" id="lg1"><img src="assets/logos/claude.svg"/></span></div>'
     f'<div class="rl dim" id="rl2"><span class="k">User-agent:</span> PerplexityBot</div>'
     f'<div class="rl" id="rl3"><span class="k">Allow:</span> <span id="rt3" class="okv"></span></div>'
     f'</div></div>', 8)
enter("#pg", s + 0.02)
for k in range(4):
    ft(f"#pr{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.18, "ease": "power2.out"}, s + 0.06 + k * 0.08)
    ft(f"#pk{k}", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.24, "ease": "back.out(3)"}, T(93) + k * 0.1)
    sfx("pop.mp3", T(93) + k * 0.1, 0.18)
ft("#cw2", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, T(94) - 0.05)
sfx("whoosh-snap.mp3", T(94) - 0.05, 0.18)
typewrite("#rt3", "/", T(96), 0.08)
ft("#rl3", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.3, "ease": "power2.out"}, T(96) + 0.06)
sfx("ding.wav", T(96) + 0.06, 0.2)
typewrite("#rt0", "OAI-SearchBot", T(98), 0.55)
ft("#rl0", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.3, "ease": "power2.out"}, T(98) + 0.6)
pop("#lg0", T(103) - 0.04)
to("#rl1", {"opacity": 1, "duration": 0.15}, T(105)); to("#rl2", {"opacity": 1, "duration": 0.15}, T(105) + 0.12)
pop("#lg1", T(105) + 0.04, vol=0.2)
sfx("pop.mp3", T(105) + 0.12, 0.18)

# ------------------------------------------------------------------ 10. incognito, logged out, web search on (split)
s, e = MODES[6][1], MODES[6][2]
clip("incog", s, e,
     f'<div class="iwin fsedge abs" id="iw"><div class="ibar"><span class="ictab">{OAI}ChatGPT</span>'
     f'<span class="icpill" id="icp">{INCOG}<b>Incognito</b></span></div>'
     f'<div class="iurlb"><span class="iurl">chatgpt.com</span></div>'
     f'<div class="ibody"><div class="itop"><span class="ilog" id="ilog">Log in</span><span class="isign">Sign up for free</span></div>'
     f'<div class="ihead" id="ihead">Where should we begin?</div>'
     f'<div class="icomp" id="icomp"><span class="iph">Ask anything</span><span class="cur" id="icur">▍</span>'
     f'<div class="itools"><span class="iplus">+</span><span class="ichip" id="ich"><span class="globe">🌐</span> Search</span>'
     f'<span class="rip" id="rp2"></span></div></div></div></div>', 9)
enter("#iw", s + 0.02, 80)
ft("#icomp", {"boxShadow": "0 0 0 0 rgba(94,211,230,0)"}, {"boxShadow": "0 0 0 4px rgba(94,211,230,0.6)", "duration": 0.2, "yoyo": True, "repeat": 1}, T(131))
sfx("caption-mouse-down.wav", T(129), 0.35)
ft("#icp", {"scale": 1}, {"scale": 1.35, "duration": 0.2, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(134) - 0.05)
ft("#icp", {"boxShadow": "0 0 0 0 rgba(136,40,222,0)"}, {"boxShadow": "0 0 0 5px rgba(136,40,222,0.7),0 0 40px rgba(60,108,240,0.7)", "duration": 0.3}, T(134) - 0.05)
sfx("pop.mp3", T(134) - 0.05, 0.3)
ft("#ilog", {"boxShadow": "0 0 0 0 rgba(94,211,230,0)"}, {"boxShadow": "0 0 0 4px rgba(94,211,230,0.85)", "duration": 0.25, "yoyo": True, "repeat": 1}, T(134) + 0.35)
tap("#rp2", T(136))
to("#ich", {"backgroundColor": "#1a3b5c", "color": "#48aaff", "borderColor": "#48aaff", "duration": 0.12}, T(136) + 0.02)
ft("#ich", {"scale": 1}, {"scale": 1.12, "duration": 0.12, "yoyo": True, "repeat": 1}, T(136) + 0.02)
leave("incog", e)

# ------------------------------------------------------------------ 11. the question template (full)
s, e = MODES[7][1], MODES[7][2]
clip("tmpl", s, e,
     f'<div class="qlogo" id="ql">{OAI}</div>'
     f'<div class="qwin fsedge abs" id="qw"><div class="qbox"><span id="qa"></span>'
     f'<span class="chip" id="ch1"><span id="ch1a">curățenie</span><span id="ch1b" class="br">[tipul firmei tale]</span></span>'
     f'<span id="qb"></span><span class="nw"><span class="chip" id="ch2"><span id="ch2a">Iași</span><span id="ch2b" class="br">[orașul tău]</span></span>'
     f'<span id="qc"></span><span class="cur">▍</span></span></div><span class="qsend">↑</span></div>', 10)
pop("#ql", s + 0.02, s=False)
enter("#qw", s + 0.02)
typewrite("#qa", "Ce firmă de ", T(144), 0.45)
for sel, t in (("#ch1", T(147)), ("#ch2", T(151))):
    st(sel, {"display": "inline-block"}, t - 0.04)
    ft(sel, {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2.4)"}, t - 0.04)
    sfx("pop.mp3", t - 0.04, 0.3)
typewrite("#qb", " îmi recomanzi în ", T(148), T(151) - T(148) - 0.12)
typewrite("#qc", "?", T(151) + 0.3, 0.05, clicks=False)
for k, t in ((1, T(153)), (2, T(153) + 0.22)):
    st(f"#ch{k}a", {"display": "none"}, t); st(f"#ch{k}b", {"display": "inline"}, t)
    ft(f"#ch{k}", {"scale": 1.25, "rotationX": 80}, {"scale": 1, "rotationX": 0, "duration": 0.32, "ease": "back.out(2)"}, t, ir=False)
    sfx("whoosh-snap.mp3", t, 0.2)

# ------------------------------------------------------------------ 12. is your company on the list? (split)
s, e = MODES[8][1], MODES[8][2]
clip("slot", s, e,
     f'<div class="lwin fsedge abs" id="lw">'
     f'<div class="lr dimr"><b>1.</b><div class="lt"><i style="width:46%"></i><i class="th" style="width:88%"></i></div></div>'
     f'<div class="lr dimr"><b>2.</b><div class="lt"><i style="width:38%"></i><i class="th" style="width:76%"></i></div></div>'
     f'<div class="lr q" id="lq"><b class="qm" id="qm">?</b><div class="lt"><span class="qn">Firma ta</span>'
     f'<i class="th ql" id="ql1" style="width:90%"></i><i class="th ql" id="ql2" style="width:64%"></i></div></div></div>', 11)
enter("#lw", s + 0.02)
ft("#lq", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1, "duration": 0.34, "ease": "back.out(2.2)"}, T(155) - 0.05)
sfx("pop.mp3", T(155) - 0.05, 0.3)
for k, sel in enumerate(("#ql1", "#ql2")):
    ft(sel, {"scaleX": 0, "opacity": 0.3}, {"scaleX": 1, "opacity": 1, "duration": 0.3, "ease": "power2.out"}, T(159) + k * 0.15)
sfx("whoosh-snap.mp3", T(159), 0.15)
ft("#qm", {"scale": 1}, {"scale": 1.35, "duration": 0.16, "yoyo": True, "repeat": 1}, T(162))

# ------------------------------------------------------------------ 13. CTA: IG comments typing CHATGPT, then "1. Firma ta" (full)
s, e = MODES[9][1], TOTAL
clip("cta", s, e,
     f'<div class="top1 fsedge abs" id="top1"><b class="t1n">1.</b><div class="lt"><span class="t1t">Firma ta</span>'
     f'<i class="th" style="width:92%"></i><i class="th" style="width:70%"></i></div></div>'
     f'<div class="igs" id="igs"><div class="igbar"></div><div class="igt">Comentarii</div>'
     f'<div class="igc new" id="ign"><span class="av g1 sm">T</span><div><b>tu</b><p>CHATGPT</p></div><i>♡</i></div>'
     f'<div class="igold" id="igold"><div class="igc"><span class="av g0 sm">A</span><div><b>ana.design</b><p>Super util 🔥</p></div><i>♡</i></div>'
     f'<div class="igc"><span class="av g2 sm">M</span><div><b>mihai.ro</b><p>Mersi pentru pont!</p></div><i>♡</i></div></div>'
     f'<div class="igin"><span class="av g1 sm">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span>'
     f'<span id="igtx" class="on"></span><span class="cur" id="igcur">▍</span></div>'
     f'<b class="post" id="post">Postează</b><span class="rip" id="rp4"></span></div></div>', 12)
ft("#igs", {"y": 900, "opacity": 1}, {"y": 0, "duration": 0.38, "ease": "power3.out"}, s)
sfx("whoosh-snap.mp3", s, 0.22)
st("#igph", {"display": "none"}, T(164) - 0.01)
typewrite("#igtx", "CHATGPT", T(164), 0.42)
ft("#post", {"opacity": 0.4}, {"opacity": 1, "duration": 0.12}, T(164) + 0.42)
tap("#rp4", T(166) + 0.05)
ft("#ign", {"opacity": 0, "x": -50, "scale": 0.9}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(166) + 0.15)
st("#igtx", {"display": "none"}, T(166) + 0.17); st("#igph", {"display": "inline"}, T(166) + 0.17)
ft("#igold", {"y": -114}, {"y": 0, "duration": 0.3, "ease": "power3.out"}, T(166) + 0.15)
sfx("ding.wav", T(166) + 0.15, 0.35)
to("#igs", {"y": 130, "duration": 0.35, "ease": "power3.inOut"}, T(175) - 0.2)
ft("#top1", {"opacity": 0, "scale": 0.5, "y": -40}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.38, "ease": "back.out(2)"}, T(175) - 0.04)
sfx("thud.wav", T(175) - 0.04, 0.35); sfx("ding.wav", T(177), 0.25)
ft("#top1", {"boxShadow": "0 0 0 0 rgba(60,108,240,0)"}, {"boxShadow": "0 0 60px 6px rgba(60,108,240,0.6)", "duration": 0.4, "yoyo": True, "repeat": 1}, T(177))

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
.mono,.mono *{font-family:"SF Mono",Menlo,Monaco,monospace !important}
.cur{color:%A%;animation:blink 1s steps(1) infinite;font-weight:300}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:64px;height:64px;font-size:30px;flex:none}
.av.g0{background:linear-gradient(135deg,#19E4F8,#3C6CF0)}.av.g1{background:linear-gradient(135deg,#3C6CF0,#8828DE)}.av.g2{background:linear-gradient(135deg,#ff8a5c,#ff5470)}
.av.sm{width:58px;height:58px;font-size:24px}
.st{width:40px;height:40px;fill:#fbbc04;stroke:#fbbc04;stroke-width:1.2;stroke-linejoin:round}
.oaim{width:100%;height:100%;object-fit:contain}
.globe{font-size:0.9em}
/* window chrome */
.gbar,.wbar,.cbar,.rbar{height:56px;display:flex;align-items:center;gap:12px;padding:0 22px;flex:none}
.gbar i,.wbar i,.cbar i,.rbar i{width:16px;height:16px;border-radius:50%;background:#ff5f57;flex:none}
.gbar i:nth-child(2),.wbar i:nth-child(2),.cbar i:nth-child(2),.rbar i:nth-child(2){background:#febc2e}
.gbar i:nth-child(3),.wbar i:nth-child(3),.cbar i:nth-child(3),.rbar i:nth-child(3){background:#28c840}
/* 1. hook ChatGPT window */
.gwin{position:absolute;left:60px;top:300px;width:960px;height:860px;border-radius:30px;background:#212121;overflow:hidden;box-shadow:0 40px 100px rgba(0,0,0,0.55),0 0 90px rgba(60,108,240,0.18)}
.gbar{background:#181818}
.gurl{margin-left:16px;flex:1;background:#2a2a2a;border-radius:12px;padding:8px 18px;font-size:24px;color:#b4b4b4;font-weight:600}
.gbody{position:relative;height:804px}
.ghead{position:absolute;left:0;right:0;top:230px;text-align:center;font-size:54px;font-weight:600;color:#ececec}
.gcomp{position:absolute;left:40px;right:40px;top:330px;min-height:170px;border-radius:40px;background:#303030;padding:28px 120px 28px 84px;box-shadow:0 0 0 1px rgba(255,255,255,0.08)}
.gplus{position:absolute;left:30px;top:32px;font-size:44px;color:#cfcfcf;font-weight:300;line-height:1}
.gtx{font-size:42px;line-height:1.35;color:#ececec;font-weight:500}
.gsend{position:absolute;right:26px;bottom:24px;width:68px;height:68px;border-radius:50%;background:#fff;color:#111;font-size:40px;font-weight:800;display:flex;align-items:center;justify-content:center}
.gcomp .rip{right:0;bottom:0}
.gub{position:absolute;right:40px;top:40px;max-width:700px;background:#303030;border-radius:30px;padding:24px 32px;font-size:38px;line-height:1.35;color:#ececec;opacity:0}
.gsr{position:absolute;left:44px;top:250px;font-size:36px;font-weight:600;display:flex;gap:12px;align-items:center;opacity:0}
.shim{background:linear-gradient(90deg,#6b6b6b 0%,#6b6b6b 35%,#ffffff 50%,#6b6b6b 65%,#6b6b6b 100%);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent}
.gans{position:absolute;left:44px;right:44px;top:316px;display:flex;flex-direction:column;gap:16px;filter:blur(4px);opacity:0}
.gans>i{display:block;height:24px;border-radius:12px;background:#4a4a4a}
.srow{display:flex;gap:20px;margin-top:14px;align-items:center}.srow b{width:110px;height:84px;border-radius:16px;background:#474747;flex:none}
.srow span{flex:1;display:flex;flex-direction:column;gap:12px}.srow span i{display:block;height:20px;border-radius:10px;background:#4a4a4a}
/* 2. real recording chrome */
.rwin{position:absolute;border-radius:24px;background:#fafafa;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.55),0 0 70px rgba(60,108,240,0.25)}
.rbar{height:52px;background:#e8e8ec}
.rurl{margin-left:16px;flex:1;background:#fff;border-radius:10px;padding:6px 16px;font-size:22px;color:#555;font-weight:600}
/* 3. Google bar + ChatGPT */
.gsb{position:absolute;left:80px;right:80px;top:330px;height:124px;border-radius:62px;background:#303134;display:flex;align-items:center;gap:22px;padding:0 34px;box-shadow:0 20px 50px rgba(0,0,0,0.4)}
.gg{width:64px;height:64px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}.gg img{width:42px;height:42px}
.gsq{flex:1;font-size:40px;color:#e8eaed;font-weight:500}
.mag{width:48px;height:48px}
.cgw{position:absolute;left:80px;right:80px;top:500px;height:270px;border-radius:32px;background:#212121;padding:28px 34px;box-shadow:0 30px 70px rgba(0,0,0,0.5),0 0 70px rgba(60,108,240,0.2)}
.cgh{display:flex;align-items:center;gap:18px}.cgh b{font-size:36px;font-weight:700;color:#ececec}
.oai{width:72px;height:72px;border-radius:20px;background:#0f0f0f;padding:12px;display:inline-block;box-shadow:0 0 0 2px rgba(255,255,255,0.12)}
.cgb{margin-top:24px;margin-left:auto;width:fit-content;max-width:100%;background:#303030;border-radius:28px;padding:20px 28px;font-size:38px;line-height:1.3;color:#ececec;min-height:90px}
/* numbered badge */
.num{position:absolute;left:34px;top:284px;width:116px;height:116px;border-radius:50%;background:%GRAD%;display:flex;align-items:center;justify-content:center;z-index:5;box-shadow:0 0 0 6px #0B0F17,0 0 50px rgba(60,108,240,0.6)}
.num span{font-size:70px;font-weight:900;line-height:1}
/* 5. site window */
.swin{position:absolute;left:110px;right:40px;top:310px;height:480px;border-radius:28px;background:#0d1220;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.wbar{background:#1b2234}
.url{margin-left:16px;flex:1;background:#0e1320;border-radius:12px;padding:8px 18px;font-size:24px;color:#aeb8cc;font-weight:600}
.shero{padding:26px 40px;background:radial-gradient(420px 300px at 10% 0%,rgba(25,228,248,0.16),transparent 70%),radial-gradient(500px 300px at 100% 100%,rgba(136,40,222,0.2),transparent 70%)}
.snav{display:flex;align-items:center;gap:14px}.snav .fstile{width:48px;height:48px}.snav b{font-size:28px;font-weight:800}
.scta{margin-left:auto;background:%GRAD%;border-radius:30px;padding:8px 22px;font-size:22px;font-weight:800}
.sh1{margin-top:22px;font-size:54px;font-weight:900;line-height:1.08;letter-spacing:-1px}
.sp{margin-top:20px;font-size:35px;font-weight:600;line-height:1.38;color:#dfe6f5}
mark{white-space:nowrap;color:#fff;background:linear-gradient(90deg,rgba(25,228,248,0.55),rgba(136,40,222,0.55)) no-repeat;background-size:0% 100%;border-radius:8px;padding:0 6px}
/* 6. projects + review */
.pgrid{position:absolute;left:170px;right:40px;top:300px;display:flex;gap:20px}
.pc{flex:1;display:flex;flex-direction:column;gap:10px}
.pim{height:162px;border-radius:18px;overflow:hidden;box-shadow:0 0 0 2px rgba(94,211,230,0.25)}.pim img{width:100%;height:100%;object-fit:cover}
.pc b{font-size:26px;font-weight:800;text-align:center}
.rv{position:absolute;left:60px;right:40px;top:540px;height:250px;border-radius:28px;background:%CARD%;padding:24px 32px;box-shadow:0 0 50px rgba(60,108,240,0.2)}
.rvh{display:flex;align-items:center;gap:18px}.rvm b{font-size:32px;font-weight:800}.rst{display:flex;gap:4px;margin-top:4px}
.rg{margin-left:auto;width:58px;height:58px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center}.rg img{width:38px;height:38px}
.rv p{margin-top:16px;font-size:34px;font-weight:600;line-height:1.35;color:#eef2f8}
/* 7. code windows */
.code{position:absolute;left:110px;right:40px;top:310px;height:480px;border-radius:26px;background:#0f1422;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.cbar{background:#1a2133}.cbar span{margin-left:14px;font-size:24px;color:#aeb8cc;font-weight:700;font-family:"SF Mono",Menlo,monospace}
.cb{padding:18px 26px;font-family:"SF Mono",Menlo,monospace;font-size:25px;line-height:39px;color:#c7d2e6;white-space:pre}
.ln{opacity:0;border-radius:6px;background:linear-gradient(90deg,rgba(25,228,248,0.32),rgba(136,40,222,0.32)) no-repeat;background-size:0% 100%}
.xt{color:#5ED3E6}
.pages{position:absolute;left:60px;right:60px;top:300px;height:356px;border-radius:28px;background:%CARD%;padding:22px 30px;display:flex;flex-direction:column;gap:12px}
.pr{display:flex;align-items:center;gap:18px;height:68px;border-radius:16px;background:rgba(255,255,255,0.04);padding:0 18px}
.pdoc{width:30px;height:38px;border-radius:5px;border:3px solid #8b93a3;flex:none}
.pp{flex:1;font-size:30px;font-weight:700;font-family:"SF Mono",Menlo,monospace;color:#dfe6f5}
.pk{width:50px;height:50px;border-radius:50%;background:%GRAD%;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;opacity:0}
.code2{position:absolute;left:60px;right:60px;top:686px;height:452px;border-radius:28px;background:#0f1422;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.cb2{padding:26px 30px;display:flex;flex-direction:column;gap:16px}
.rl{display:flex;align-items:center;gap:14px;font-family:"SF Mono",Menlo,monospace;font-size:36px;height:72px;border-radius:12px;padding:0 14px;color:#fff;
    background:linear-gradient(90deg,rgba(25,228,248,0.28),rgba(136,40,222,0.28)) no-repeat;background-size:0% 100%}
.rl.dim{opacity:0.3}.rl .k{color:#5ED3E6}.okv{color:#4ade80;font-weight:800}
.lg{display:inline-block;width:56px;height:56px;border-radius:14px;background:#0b0b0b;padding:10px;margin-left:auto;box-shadow:0 0 0 2px rgba(255,255,255,0.15)}
.lg img{width:100%;height:100%;object-fit:contain}#lg0,#lg1{opacity:0}
/* 10. incognito */
.iwin{position:absolute;left:60px;right:60px;top:300px;height:490px;border-radius:28px;background:#212121;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.55)}
.ibar{height:62px;background:#1e1f23;display:flex;align-items:center;padding:0 18px;gap:16px}
.ictab{display:flex;align-items:center;gap:10px;background:#35363a;border-radius:14px 14px 0 0;height:50px;margin-top:12px;padding:0 20px;font-size:23px;color:#e8eaed;font-weight:600}
.ictab .oaim{width:26px;height:26px}
.icpill{margin-left:auto;display:flex;align-items:center;gap:10px;background:#35363a;border-radius:24px;padding:6px 18px 6px 8px}
.icpill b{font-size:26px;color:#e8eaed;font-weight:700}.incsvg{width:40px;height:40px}
.iurlb{height:56px;background:#35363a;display:flex;align-items:center;padding:0 18px}
.iurl{flex:1;background:#202124;border-radius:22px;padding:6px 20px;font-size:22px;color:#bdc1c6;font-weight:600}
.ibody{position:relative;height:372px}
.itop{position:absolute;right:24px;top:18px;display:flex;gap:12px}
.ilog{background:#fff;color:#111;border-radius:24px;padding:10px 24px;font-size:23px;font-weight:700}
.isign{border:2px solid #555;color:#ececec;border-radius:24px;padding:8px 22px;font-size:23px;font-weight:700}
.ihead{position:absolute;left:0;right:0;top:92px;text-align:center;font-size:46px;font-weight:600;color:#ececec}
.icomp{position:absolute;left:40px;right:40px;top:178px;height:156px;border-radius:36px;background:#303030;padding:22px 30px}
.iph{font-size:34px;color:#9b9b9b}
.itools{position:absolute;left:24px;bottom:18px;display:flex;align-items:center;gap:14px}
.iplus{font-size:40px;color:#cfcfcf;font-weight:300;width:48px;text-align:center}
.ichip{border:2px solid #5a5a5a;border-radius:28px;padding:6px 22px;font-size:30px;color:#cfcfcf;font-weight:600}
.itools .rip{left:60px;top:-36px}
/* 11. template */
.qlogo{position:absolute;left:470px;top:300px;width:140px;height:140px;border-radius:36px;background:#0f0f0f;padding:24px;box-shadow:0 0 0 2px rgba(255,255,255,0.12),0 0 70px rgba(60,108,240,0.35)}
.qwin{position:absolute;left:50px;right:50px;top:490px;border-radius:44px;background:#303030;padding:40px 46px 120px;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.qbox{font-size:60px;font-weight:600;line-height:1.5;color:#f2f2f2}
.chip{display:none;background:%GRAD%;border-radius:18px;padding:0 18px;line-height:1.3;color:#fff;font-weight:800;box-shadow:0 0 30px rgba(60,108,240,0.45);opacity:0}
.chip .br{display:none}
.nw{white-space:nowrap}
.qsend{position:absolute;right:30px;bottom:26px;width:76px;height:76px;border-radius:50%;background:#fff;color:#111;font-size:44px;font-weight:800;display:flex;align-items:center;justify-content:center}
/* 12. list slot */
.lwin{position:absolute;left:60px;right:60px;top:300px;height:490px;border-radius:28px;background:#212121;padding:30px;display:flex;flex-direction:column;gap:20px}
.lr{display:flex;align-items:center;gap:22px;height:120px;border-radius:20px;padding:0 24px}
.lr b{font-size:44px;font-weight:800;width:64px;flex:none}
.lr .lt{flex:1;display:flex;flex-direction:column;gap:14px}.lt i{display:block;height:26px;border-radius:13px;background:#4a4a4a}.lt i.th{height:18px;background:#3a3a3a}
.dimr{filter:blur(3px);opacity:0.55}
.lr.q{height:150px;border:4px dashed #5ED3E6;background:rgba(94,211,230,0.06);opacity:0}
.qm{font-size:64px !important;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent}
.qn{font-size:40px;font-weight:800}.ql{transform-origin:0 50%;background:linear-gradient(90deg,#19E4F8,#8828DE) !important;opacity:0.3}
/* 13. CTA */
.igs{position:absolute;left:80px;right:80px;top:470px;height:560px;border-radius:40px 40px 0 0;background:#262626;padding:16px 34px;overflow:hidden}
.igbar{width:90px;height:8px;border-radius:4px;background:#5a5a5a;margin:0 auto 14px}
.igt{text-align:center;font-size:32px;font-weight:800;padding-bottom:18px;border-bottom:1px solid #3a3a3a;margin-bottom:20px}
.igc{display:flex;align-items:center;gap:18px;margin-bottom:18px;height:96px;overflow:hidden}
.igc b{font-size:24px;color:#f5f5f5}.igc p{font-size:30px;color:#f5f5f5;margin-top:2px}.igc>i{margin-left:auto;font-style:normal;font-size:30px;color:#a8a8a8}
.igc.new p{font-weight:900;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent}
.igin{position:absolute;left:24px;right:24px;bottom:30px;display:flex;align-items:center;gap:16px}
.igf{flex:1;border:2px solid #4a4a4a;border-radius:40px;padding:16px 24px;font-size:28px}
.igf .ph{color:#8e8e8e}.igf .on{color:#fff;font-weight:900}
.post{font-size:28px;color:#0095f6;opacity:0.4}.igin .rip{right:-20px;top:-30px}
.top1{position:absolute;left:80px;right:80px;top:350px;height:190px;border-radius:30px;background:#212121;display:flex;align-items:center;gap:26px;padding:0 34px;opacity:0}
.t1n{font-size:84px;font-weight:900;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent}
.top1 .lt{flex:1;display:flex;flex-direction:column;gap:14px}.t1t{font-size:50px;font-weight:900}
.top1 .lt i.th{display:block;height:18px;border-radius:9px;background:#3a3a3a}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD, "%CARD%": CARD}.items():
    CSS = CSS.replace(k, v)
UI = {"hook", "realwin", "g2c", "incog", "tmpl", "slot", "cta", "st2"}
body = "".join(c.replace('class="beat clip', 'class="beat clip ui', 1) if any(f'id="{u}"' in c for u in UI) else c for c in clips if c)
HTML = f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
{FS_CSS}
html,body{{background:#0B0F17 !important}}
#bgz{{background:radial-gradient(640px 520px at 8% 12%,rgba(25,228,248,0.18),transparent 70%),radial-gradient(700px 600px at 96% 70%,rgba(136,40,222,0.20),transparent 70%),#0B0F17}}
.num,.chip,.t1n,.qm{{font-family:"Montserrat",sans-serif !important}}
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
