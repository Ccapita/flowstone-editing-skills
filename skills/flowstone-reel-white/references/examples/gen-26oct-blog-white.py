#!/usr/bin/env python3
"""„Blogul care se scrie singur” (FlowStone, luni 26 oct, CTA BLOG). HyperFrames cards, 1080x1920, white popout reel,
navy hook (the Google search on the wall is drawn by ../hook_wall.py in compose).

Modes (the compositor puts the video on top): Split = cards in y 236-796, video frame below · Face = video full screen.
Green beats 17.0-31.2 („ce câștigi”), red/dark plate 31.2-43.5 („dacă n-ai blog”). Proof is real: stoneflow.ro screenshots
(23 oct) and the agent's log lines from the GitHub run of 23 oct (Blog daily, run 39948660680).
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme_white import FS_CSS, SVG_DEFS

WS = json.load(open(sys.argv[1]))["words"]
EXPECT = {5: "Google", 11: "Eu", 21: "fiecare", 29: "Își", 32: "subiectul,", 34: "surse,", 35: "scrie", 38: "verifică",
          39: "absolut", 40: "tot.", 43: "publică", 44: "singur", 46: "site.", 49: "a", 51: "14", 54: "eu", 59: "nimic.",
          60: "Ceea", 67: "Google", 71: "zeci", 77: "numele", 79: "Ai", 86: "ChatGPT", 88: "alte", 89: "modele", 90: "AI",
          92: "cineva", 95: "domeniul", 101: "clientul", 104: "știi", 110: "sune.", 111: "Dacă", 123: "Concurentul",
          126: "răspunde", 128: "întrebările", 131: "Și", 133: "lună", 141: "el", 144: "tu", 146: "Câte", 154: "Iar",
          160: "agent", 169: "scrie", 170: "blog", 172: "vorbim", 176: "privat."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
TOTAL = 52.90
HOOK_END = 3.05
GREEN = (17.0, 31.22)
DARK = (34.74, 43.48)

MODES = [("face", 0.0, HOOK_END), ("split", HOOK_END, 31.22), ("face", 31.22, DARK[0]), ("split", DARK[0], DARK[1]),
         ("face", DARK[1], 45.62), ("split", 45.62, TOTAL)]
json.dump(MODES, open("../edit/modes.json", "w"))

clips, js, cues = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
def clip(cid, s, e, inner, track):
    clips.append(f'<div class="beat clip" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">{inner}</div>')
def typewrite(sel, text, t, dur):
    js.append("(function(){const o={n:0};const el=document.querySelector(%s);const s=%s;"
              "tl.to(o,{n:s.length,duration:%.3f,ease:\"none\",onUpdate:()=>{el.textContent=s.slice(0,Math.round(o.n))}},%.3f);})();"
              % (J(sel), J(text), dur, t))
def pop(sel, t, dur=0.3, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.16): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def drop_in(sel, t, dy=-60):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, t)
def img(src, cls="", style="", id_=""):
    return f'<img src="{src}" class="{cls}" style="{style}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}/>'
E_ = html.escape
SC = 940 / 1290                                   # mobile screenshots (1290 px wide) inside the 940 px browser card
def browser(id_, url, inner, cls="brw"):
    return (f'<div class="wcard {cls}" id="{id_}"><div class="brbar"><i></i><i></i><i></i><div class="brurl">🔒 <b>stoneflow.ro</b>{E_(url)}</div></div>'
            f'<div class="view">{inner}</div></div>')
MAG = ('<svg viewBox="0 0 24 24" fill="none" stroke="#6b7385" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/>'
       '<path d="M15.5 15.5 21 21"/></svg>')
PHONE = ('<svg viewBox="0 0 24 24" fill="#fff"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1L6.6 10.8z"/></svg>')

# ---------------------------------------------------------------- B1 hook plate (navy), the search on the wall is in compose
clip("b1", 0.0, HOOK_END + 0.08, '<div class="hkbg"><div class="hkgrid" id="hkgrid"></div></div>', 2)
ft("#hkgrid", {"y": 0}, {"y": 60, "duration": HOOK_END, "ease": "none"}, 0.0)
for k in range(9): sfx("caption-mouse-down.wav", 0.02 + k * 0.035, 0.07)              # the query types in
for k in range(4): sfx("whoosh-snap.mp3" if k % 2 == 0 else "pop.mp3", 0.45 + k * 0.1, 0.15)   # results fall
sfx("thud.wav", 0.98, 0.45)                                           # „TU: —” slams (lands on „Google”)
sfx("first-click.wav", T(8) - 0.02, 0.22)                             # „caută”: the bar punches

# ---------------------------------------------------------------- B2 split: the real blog, one article a day
s2, e2 = HOOK_END - 0.03, T(29) - 0.04
clip("b2", s2, e2, browser("brw2", "/blog/", img("assets/shots/rest.jpg", id_="list2")), 3)
drop_in("#brw2", s2 + 0.03); sfx("whoosh-snap.mp3", s2 + 0.03, 0.22)
ft("#list2", {"y": 0}, {"y": -2350, "duration": e2 - (s2 + 0.35), "ease": "power1.inOut"}, s2 + 0.35)
for k in range(4): sfx("caption-mouse-down.wav", s2 + 0.9 + k * 0.9, 0.08)
punch("#brw2", T(21) - 0.03, 1.025, 0.08)                             # „în fiecare zi”
fade_out("#brw2", e2 - 0.15, 0.13)

# ---------------------------------------------------------------- B3 split: the agent's 4 steps, real log lines (run of 23 oct)
s3, e3 = T(29) - 0.06, 12.12
STEPS = [("01", "Alege subiectul", "Topic: seo sau google ads"), ("02", "Caută surse", "→ research"),
         ("03", "Scrie și verifică", "→ draft · validator: 2369 words, 0 errors"), ("04", "Publică", "✓ published /blog/seo-sau-google-ads/")]
rows = "".join(f'<div class="st" id="st{k}"><div class="nb"><div class="nbg"></div><span>{n}</span></div><div class="tx"><div class="nm">{E_(nm)}</div>'
               f'<div class="lg" id="lg{k}"></div></div><div class="ok" id="ok{k}">✓</div></div>' for k, (n, nm, _) in enumerate(STEPS))
b3 = ('<div class="wcard steps fsedge" id="steps"><div class="sthd">' + img("assets/logos/github.svg", "gh")
      + '<b>Blog daily</b><span>· node scripts/blog/agent.mjs</span></div>' + rows + '</div>')
clip("b3", s3, e3, b3, 4)
drop_in("#steps", s3 + 0.02); sfx("whoosh-snap.mp3", s3 + 0.02, 0.2)
def light(k, t):
    to(f"#st{k}", {"opacity": 1, "backgroundColor": "#ffffff", "duration": 0.14}, t)
    to(f"#st{k} .nbg", {"opacity": 1, "duration": 0.14}, t)
    to(f"#st{k} .nb", {"color": "#ffffff", "duration": 0.14}, t)
    to(f"#st{k}", {"boxShadow": "0 14px 36px rgba(60,108,240,0.18),0 0 0 3px #3C6CF0", "duration": 0.14}, t)
    punch(f"#st{k}", t, 1.03, 0.08)
    typewrite(f"#lg{k}", STEPS[k][2], t + 0.04, min(0.45, 0.012 * len(STEPS[k][2]) + 0.1))
    sfx("first-click.wav", t, 0.3)
def check(k, t):
    pop(f"#ok{k}", t, 0.26, 0.4); sfx("pop.mp3", t, 0.24)
    to(f"#st{k}", {"boxShadow": "0 10px 26px rgba(31,184,102,0.14),0 0 0 2px #1fb866", "duration": 0.16}, t)
light(0, T(32) - 0.05); check(0, T(33) - 0.08)
light(1, T(34) - 0.05); check(1, T(35) - 0.1)
light(2, T(35))
typewrite("#lg2", "→ review: publish · 0 blockers", T(38), 0.34)
check(2, T(39) - 0.02)
for k in range(3): punch(f"#ok{k}", T(40) + k * 0.06, 1.25, 0.07)
light(3, T(43) - 0.04); check(3, T(44) + 0.05)
to("#steps", {"opacity": 0, "y": -40, "duration": 0.16, "ease": "power2.in"}, e3 - 0.17)

# ---------------------------------------------------------------- B4 split: the new article lands on top of the list
s4, e4 = 12.08, T(47) - 0.03
H1 = round(1040 * SC)
b4 = browser("brw4", "/blog/", img("assets/shots/rest.jpg", id_="list4") + img("assets/shots/card1.jpg", "c1", id_="card1")
             + '<div class="c1glow" id="c1glow"></div>')
clip("b4", s4, e4, b4, 5)
ft("#brw4", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.22, "ease": "power3.out"}, s4)
ft("#list4", {"y": 0}, {"y": H1, "duration": 0.34, "ease": "power3.inOut"}, T(44) - 0.08)
ft("#card1", {"opacity": 0, "y": -H1 - 40, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.34, "ease": "back.out(1.3)"}, T(44) - 0.08)
sfx("whoosh-snap.mp3", T(44) - 0.08, 0.22); sfx("thud.wav", T(44) + 0.24, 0.3)
ft("#c1glow", {"opacity": 0}, {"opacity": 1, "duration": 0.14, "yoyo": True, "repeat": 3}, T(46) - 0.05, ir=False)
fade_out("#brw4", e4 - 0.15, 0.13)

# ---------------------------------------------------------------- B5 split: 0 -> 14 articles, me: 0
s5, e5 = T(47) - 0.06, GREEN[0]
sq = "".join(f'<i id="q{k}" style="display:inline-block;width:30px;height:30px;border-radius:8px;margin:5px;background:#e6e9f0"></i>' for k in range(14))
b5 = ('<div class="cnt abs" id="cnt"><div class="cbox" id="cai"><div class="cpill">' + img("assets/logos/flowstone.png")
      + 'Agentul AI</div><div class="cnum fsg it" id="cnum">0</div><div class="csub">articole</div>'
        f'<div style="width:300px;text-align:center;margin-top:14px">{sq}</div></div>'
        '<div class="cbox me" id="cme"><div class="cpill">Eu</div><div class="cnum it" id="cme0">0</div><div class="csub">articole</div>'
        '<div style="height:94px"></div></div></div>')
clip("b5", s5, e5, b5, 6)
st("#cai", {"x": 229}, s5)                                           # alone in the middle until „eu”
pop("#cai", s5 + 0.02, 0.3, 0.8); sfx("whoosh-snap.mp3", s5 + 0.02, 0.2)
t0, t1 = T(49) - 0.1, T(51) + 0.02
pairs = [[round(t0 + (t1 - t0) * (n / 14) ** 0.9, 3), "#cnum", str(n)] for n in range(1, 15)]
js.append("(function(){const P=%s;tl.to({},{duration:%.3f,onUpdate:function(){const t=this.time()+%.3f;let v='0';"
          "for(const [tt,sel,tx] of P){if(t>=tt)v=tx;}const el=document.querySelector('#cnum');if(el.textContent!==v)el.textContent=v;}},%.3f);})();"
          % (J(pairs), e5 - s5, s5, s5))
for n, (tt, _, _) in enumerate(pairs):
    to(f"#q{n}", {"background": "linear-gradient(135deg,#19E4F8,#3C6CF0 52%,#8828DE)", "duration": 0.05}, tt)
    if n % 2 == 0: sfx("caption-mouse-down.wav", tt, 0.12)
punch("#cnum", t1, 1.14, 0.09); sfx("thud.wav", t1, 0.42)
to("#cai", {"x": 0, "duration": 0.3, "ease": "power3.inOut"}, T(54) - 0.22)
ft("#cme", {"opacity": 0, "x": 120}, {"opacity": 1, "x": 0, "duration": 0.3, "ease": "power3.out"}, T(54) - 0.12)
sfx("whoosh-snap.mp3", T(54) - 0.12, 0.18)
punch("#cme0", T(59), 1.18, 0.1); sfx("first-click.wav", T(59), 0.3)
fade_out("#cnt", e5 - 0.16, 0.14)

# ---------------------------------------------------------------- green zone (17.0 - 31.2)
clip("gz", GREEN[0] - 0.1, GREEN[1] + 0.1, '<div class="gzone" id="gzone"></div>', 1)
ft("#gzone", {"opacity": 0}, {"opacity": 1, "duration": 0.4}, GREEN[0])
to("#gzone", {"opacity": 0, "duration": 0.2}, GREEN[1] - 0.15)

# ---------------------------------------------------------------- B6 split green: Google finds you on dozens of searches
s6, e6 = GREEN[0] - 0.02, T(79) - 0.04
KW = ["seo sau google ads", "cât costă un magazin online", "chatbot whatsapp business preț", "site cabinet stomatologic",
      "flowstone", "cum apari pe google maps", "asistent virtual telefonic", "cât costă reclama pe google",
      "agenți AI pentru companii", "n8n sau make sau zapier"]
pills = "".join(f'<div class="sp{" name" if w == "flowstone" else ""}" id="sp{k}">{MAG}<span>{E_(w)}</span><span class="up">{"↑" if w != "flowstone" else "✓"}</span></div>'
                for k, w in enumerate(KW))
b6 = ('<div class="abs" style="left:450px;top:236px;width:180px;height:70px;display:flex;justify-content:center" id="gg">'
      + img("assets/logos/google.svg", style="width:64px;height:64px") + '</div>'
      '<div class="srch abs" id="srch" style="top:300px;height:500px">' + pills + '</div>')
clip("b6", s6, e6, b6, 7)
NAME = KW.index("flowstone")
pop(f"#sp{NAME}", s6 + 0.05, 0.3, 0.6); sfx("pop.mp3", s6 + 0.05, 0.26)
pop("#gg", T(67) - 0.06, 0.28, 0.4); sfx("pop.mp3", T(67) - 0.04, 0.24)
order = [k for k in range(len(KW)) if k != NAME]
for n, k in enumerate(order):
    tk = T(71) - 0.08 + n * 0.075
    pop(f"#sp{k}", tk, 0.26, 0.5)
    if n % 2 == 0: sfx("pop.mp3", tk, 0.16)
punch(f"#sp{NAME}", T(77) - 0.02, 1.12, 0.1); sfx("first-click.wav", T(77) - 0.02, 0.24)
for n, k in enumerate(order): punch(f"#sp{k} .up", T(77) + 0.18 + n * 0.03, 1.3, 0.07)
fade_out("#b6 .sp", e6 - 0.16, 0.14); fade_out("#gg", e6 - 0.16, 0.14)

# ---------------------------------------------------------------- B7 split green: AI models read the real short answer
s7, e7 = T(79) - 0.06, T(100) - 0.06
AIS = [("gpt", "assets/logos/openai.svg"), ("cl", "assets/logos/claude.svg"), ("gm", "assets/logos/gemini.svg"), ("px", "assets/logos/perplexity.svg")]
b7 = ('<div class="rsp abs" id="rsp">' + img("assets/shots/raspuns.jpg", id_="rspimg") + '<div class="hl" id="hl"></div><div class="scan" id="scan"></div></div>'
      '<div class="ais abs">' + "".join(f'<div class="ai{" gpt" if c == "gpt" else ""}" id="ai{c}">{img(s)}</div>' for c, s in AIS) + '</div>')
clip("b7", s7, e7, b7, 8)
ft("#rsp", {"opacity": 0, "y": 70, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s7 + 0.02)
sfx("whoosh-snap.mp3", s7 + 0.02, 0.2)
ft("#hl", {"scaleX": 0}, {"scaleX": 1, "duration": 0.26, "ease": "power2.out"}, T(83) - 0.04)
pop("#aigpt", T(86) - 0.06, 0.3, 0.4); sfx("pop.mp3", T(86) - 0.04, 0.3)
for n, (c, tw) in enumerate([("cl", T(88)), ("gm", T(89) - 0.04), ("px", T(90) - 0.08)]):
    pop(f"#ai{c}", tw, 0.28, 0.4); sfx("pop.mp3", tw + 0.02, 0.22)
ft("#scan", {"opacity": 0, "y": 0}, {"opacity": 1, "y": 380, "duration": T(99) - T(92), "ease": "none"}, T(92))
to("#scan", {"opacity": 0, "duration": 0.15}, T(99))
ft("#rspimg", {"y": 0}, {"y": -110, "duration": T(99) - T(92), "ease": "power1.inOut"}, T(92))
ft("#hl", {"y": 0}, {"y": -110, "duration": T(99) - T(92), "ease": "power1.inOut"}, T(92), ir=False)   # the mark scrolls with the text
for n, c in enumerate(["gpt", "cl", "gm", "px"]): punch(f"#ai{c}", T(95) + n * 0.07, 1.12, 0.08)
fade_out("#rsp", e7 - 0.16, 0.14); fade_out("#b7 .ais", e7 - 0.16, 0.14)

# ---------------------------------------------------------------- B8 split green: the article with his name, then the call
s8, e8 = T(100) - 0.08, GREEN[1] + 0.02
b8 = (browser("art", "/blog/seo-sau-google-ads/", img("assets/shots/arthead.jpg", id_="artimg", style="top:-300px"), "art")
      + '<div class="uline abs" id="uline"></div>'
        '<div class="call abs" id="call"><div class="ph"><div class="ring" id="ring"></div>' + PHONE + '</div>'
        '<div><div class="c1t">Apel primit</div><div class="c2t">Client nou</div></div></div>')
clip("b8", s8, e8, b8, 9)
drop_in("#art", s8 + 0.02); sfx("whoosh-snap.mp3", s8 + 0.02, 0.2)
ft("#uline", {"scaleX": 0}, {"scaleX": 1, "duration": 0.3, "ease": "power2.out"}, T(104) - 0.04); sfx("pop.mp3", T(104), 0.22)
ft("#call", {"opacity": 0, "y": 120, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.6)"}, T(110) - 0.1)
sfx("pop.mp3", T(110) - 0.08, 0.32)
ft("#ring", {"boxShadow": "0 0 0 0 rgba(31,184,102,0.6)"}, {"boxShadow": "0 0 0 26px rgba(31,184,102,0)", "duration": 0.5, "repeat": 2}, T(110) + 0.1, ir=False)
for k in range(3): ft("#call .ph", {"rotation": 0}, {"rotation": 12, "duration": 0.05, "yoyo": True, "repeat": 3}, T(110) + 0.1 + k * 0.4, ir=False)

# ---------------------------------------------------------------- red/dark plate (31.2 - 43.5): under the darkened face, then the split
clip("rz", GREEN[1] - 0.02, DARK[1] + 0.2, '<div class="rzone" id="rzone"><div class="hkgrid"></div></div>', 1)
ft("#rzone", {"opacity": 0}, {"opacity": 1, "duration": 0.5}, GREEN[1] + 0.1)

# ---------------------------------------------------------------- B10 split dark: the competitor's article climbs to #1
s10, e10 = DARK[0] - 0.02, T(131) - 0.04
Q = "cât costă un instalator în Piatra Neamț?"
RW = [("o", 1), ("o", 2), ("o", 3), ("c", 4)]
rws = ""
for k, (kind, rank) in enumerate(RW):
    if kind == "c":
        inner = ('<div class="fv"></div><div><div class="t1">Cât costă un instalator? Prețuri 2026</div>'
                 '<div class="t2" style="background:#5a3340;width:300px"></div></div><div class="arr" id="arr">↑</div>')
    else:
        inner = f'<div class="fv"></div><div><div class="s1" style="width:{[430, 380, 460][k]}px"></div><div class="t2"></div></div>'
    rws += f'<div class="rw{" comp" if kind == "c" else ""}" id="rw{k}" style="top:{k * 104}px"><div class="k" id="rk{k}">{rank}</div>{inner}</div>'
b10 = ('<div class="serp abs" id="serp"><div class="sq">' + img("assets/logos/google.svg") + f'<span id="sqt"></span></div>'
       f'<div class="rows">{rws}</div></div>')
clip("b10", s10, e10, b10, 10)
drop_in("#serp", s10 + 0.02); sfx("whoosh-snap.mp3", s10 + 0.02, 0.2)
typewrite("#sqt", Q, s10 + 0.08, 0.5)
for k in range(5): sfx("caption-mouse-down.wav", s10 + 0.1 + k * 0.1, 0.08)
for k in range(4): ft(f"#rw{k}", {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0, "duration": 0.2, "ease": "power2.out"}, s10 + 0.55 + k * 0.07)
tc = T(126) - 0.06                                                    # „răspunde”: it climbs from 4 to 1
to("#rw3", {"y": -312, "duration": 0.42, "ease": "power3.inOut"}, tc)
for k in range(3): to(f"#rw{k}", {"y": 104, "duration": 0.42, "ease": "power3.inOut"}, tc)
pairs = [[round(tc + 0.2, 3), f"#rk{k}", str(k + 2)] for k in range(3)] + [[round(tc + 0.2, 3), "#rk3", "1"]]
js.append("(function(){const P=%s;tl.to({},{duration:%.3f,onUpdate:function(){const t=this.time()+%.3f;"
          "for(const [tt,sel,tx] of P){const el=document.querySelector(sel);const v=t>=tt?tx:el.dataset.o||(el.dataset.o=el.textContent);"
          "if(el.textContent!==v)el.textContent=v;}}},%.3f);})();" % (J(pairs), e10 - s10, s10, s10))
pop("#arr", tc + 0.36, 0.26, 0.4); sfx("whoosh-snap.mp3", tc, 0.26); sfx("thud.wav", tc + 0.4, 0.34)
to("#rw3", {"boxShadow": "0 0 0 3px #ff5470, 0 0 50px rgba(255,84,112,0.45)", "duration": 0.2}, tc + 0.36)
punch("#rw3", T(128) - 0.03, 1.04, 0.09)
fade_out("#serp", e10 - 0.16, 0.14)

# ---------------------------------------------------------------- B11 split dark: he climbs, you don't (no numbers)
s11, e11 = T(131) - 0.06, DARK[1] + 0.02
X0, X1, Y0, Y1 = 90, 830, 470, 90                                     # plot box inside the 940x560 card
xs = [X0 + (X1 - X0) * k / 5 for k in range(6)]
el = [Y0 - (Y0 - Y1) * ((k / 5) ** 1.6) * 0.92 for k in range(6)]
tu = [Y0 - 22 for _ in range(6)]
def path(ys): return "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in zip(xs, ys))
area = path(el) + f" L{X1},{Y0} L{X0},{Y0} Z"
months = "".join(f'<text x="{x:.0f}" y="{Y0 + 46}" fill="#6f7686" font-size="22" font-family="-apple-system,Helvetica,Arial" text-anchor="middle">luna {k + 1}</text>'
                 for k, x in enumerate(xs))
grid = "".join(f'<line x1="{X0}" x2="{X1}" y1="{y}" y2="{y}" stroke="rgba(255,255,255,0.06)" stroke-width="2"/>' for y in (Y1, (Y0 + Y1) // 2))
svg = (f'<svg width="940" height="560" viewBox="0 0 940 560"><defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1">'
       '<stop offset="0" stop-color="#ff5470" stop-opacity="0.35"/><stop offset="1" stop-color="#ff5470" stop-opacity="0"/></linearGradient></defs>'
       + grid + f'<line x1="{X0}" x2="{X1}" y1="{Y0}" y2="{Y0}" stroke="rgba(255,255,255,0.18)" stroke-width="3"/>' + months
       + f'<path id="elarea" d="{area}" fill="url(#ar)" opacity="0"/>'
       f'<path id="elp" d="{path(el)}" fill="none" stroke="#ff5470" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1400" stroke-dashoffset="1400"/>'
       f'<path id="tup" d="{path(tu)}" fill="none" stroke="#9aa1b2" stroke-width="10" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900"/>'
       f'<circle id="eld" cx="{X1}" cy="{el[-1]:.0f}" r="16" fill="#ff5470" opacity="0"/><circle id="tud" cx="{X1}" cy="{tu[-1]:.0f}" r="16" fill="#9aa1b2" opacity="0"/></svg>')
b11 = (f'<div class="chart abs" id="chart">{svg}<div class="lbl el" id="lel" style="left:{X1 + 22}px;top:{el[-1] - 40:.0f}px">el</div>'
       f'<div class="lbl tu" id="ltu" style="left:{X1 + 22}px;top:{tu[-1] - 44:.0f}px">tu</div></div>')
clip("b11", s11, e11, b11, 11)
drop_in("#chart", s11 + 0.02); sfx("whoosh-snap.mp3", s11 + 0.02, 0.2)
td0, td1 = T(133) - 0.05, T(141) - 0.05                               # both draw month by month, „lună” -> „el”
ft("#elp", {"strokeDashoffset": 1400}, {"strokeDashoffset": 0, "duration": td1 - td0, "ease": "power1.in"}, td0)
ft("#tup", {"strokeDashoffset": 900}, {"strokeDashoffset": 0, "duration": td1 - td0, "ease": "none"}, td0)
for k in range(6): sfx("caption-mouse-down.wav", td0 + (td1 - td0) * k / 5, 0.1)
to("#elarea", {"opacity": 1, "duration": 0.3}, td1 - 0.1)
pop("#eld", T(141) - 0.04, 0.22, 0.2); pop("#lel", T(141) - 0.04, 0.28, 0.5); sfx("thud.wav", T(141) - 0.02, 0.36)
punch("#lel", T(142), 1.15, 0.1)
pop("#tud", T(144) - 0.04, 0.22, 0.2); pop("#ltu", T(144) - 0.04, 0.28, 0.5); sfx("first-click.wav", T(144) - 0.02, 0.3)

# ---------------------------------------------------------------- B13 split CTA: question -> comment BLOG -> Instagram DM
s13 = 45.60
t_kw, t_post, t_dm = T(169) + 0.06, T(170) + 0.24, T(172) - 0.06
skel = "".join(f'<div class="igc"><div class="iga"></div><div><div class="skl" style="width:{w1}px"></div>'
               f'<div class="skl s" style="width:{w2}px"></div></div></div>' for w1, w2 in [(420, 300), (520, 220)])
MSG = "Salut! 👋 Mersi că ai scris. Ca să-ți spun cum ar merge la tine: ce firmă ai și ce vinzi? Ai deja site?"
b13 = ('<div class="ctat abs" id="ctat"><span id="cq1">Vrei unul</span> <span id="cq2">și pe</span><br/><span class="fsg" id="cq3">site-ul tău?</span></div>'
       '<div class="ig abs" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>'
       '<div class="igc mine" id="mine"><div class="iga">tu</div><div><div class="igu">tu <span>acum</span></div><div class="igtx fsg">BLOG</div></div></div>'
       + skel + '<div class="iginput"><div class="iga">tu</div>'
       '<div class="igfield"><span class="igph" id="igph">Adaugă un comentariu…</span><span class="igtyped fsg" id="igtyped"></span></div>'
       '<div class="igpost" id="igpost">Postează</div></div></div>'
       '<div class="dm abs" id="dm"><div class="dmh"><div class="av">' + img("assets/logos/flowstone.png") + '</div>'
       '<div class="dmn">flowstoneagy<small>FlowStone Agency</small></div>' + img("assets/logos/instagram-icon.svg", "dmig") + '</div>'
       '<div class="dmb"><div class="typ" id="typ"><i></i><i></i><i></i></div><div class="bub them" id="bub">' + E_(MSG) + '</div></div></div>')
clip("b13", s13, TOTAL, b13, 12)
for k, tk in enumerate([T(154) - 0.04, T(156) - 0.02, T(160) - 0.06]):
    ft(f"#cq{k + 1}", {"opacity": 0, "y": 40, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.8)"}, tk)
    sfx("pop.mp3", tk, 0.22)
punch("#cq3", T(167), 1.08, 0.1)
to("#ctat", {"opacity": 0, "y": -60, "scale": 0.9, "duration": 0.2, "ease": "power2.in"}, T(169) - 0.2)
ft("#ig", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "power3.out"}, T(169) - 0.14)
sfx("whoosh-snap.mp3", T(169) - 0.14, 0.24)
st("#igph", {"opacity": 0}, t_kw)
typewrite("#igtyped", "BLOG", t_kw, 0.24)
for k in range(4): sfx("caption-mouse-down.wav", t_kw + k * 0.06, 0.2)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_kw + 0.24)
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.42)
st("#igtyped", {"opacity": 0}, t_post + 0.08); st("#igph", {"opacity": 1}, t_post + 0.08)
ft("#mine", {"opacity": 0, "height": 0}, {"opacity": 1, "height": 150, "duration": 0.26, "ease": "back.out(1.6)"}, t_post + 0.08)
sfx("pop.mp3", t_post + 0.1, 0.34)
to("#ig", {"opacity": 0, "y": -50, "scale": 0.95, "duration": 0.18, "ease": "power2.in"}, t_dm + 0.3)
ft("#dm", {"opacity": 0, "y": 160, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, t_dm + 0.36)
sfx("whoosh-snap.mp3", t_dm + 0.36, 0.24)
t_typ = t_dm + 0.62
ft("#typ", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, t_typ)
for k in range(3):
    ft(f"#typ i:nth-child({k + 1})", {"y": 0}, {"y": -8, "duration": 0.16, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t_typ + k * 0.08, ir=False)
st("#typ", {"display": "none"}, t_typ + 0.62)
ft("#bub", {"opacity": 0, "y": 30, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.5)"}, t_typ + 0.62)
sfx("pop.mp3", t_typ + 0.64, 0.36)
punch("#bub", T(176) + 0.15, 1.03, 0.1)

# ---------------------------------------------------------------- background (white plate, decorative layer)
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 90) % 1820}px;'
                f'width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{260 + k * 520}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:140,y:220,scale:1.15,duration:6,yoyo:true,repeat:9,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:9},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{140 + (k % 4) * 60},duration:{dur},ease:"none",repeat:{int(60 / dur) + 1}}},0);')
    bg.append(f'tl.fromTo("#pt{k}",{{opacity:0.08}},{{opacity:0.45,duration:{dur / 2},yoyo:true,repeat:{int(120 / dur) + 1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:10}},{k * 1.5});')

CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards.css")).read()
HTML = ('<!doctype html><html lang="ro"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>'
        '<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>'
        f'<style>{CSS}{FS_CSS}</style></head><body>{SVG_DEFS}'
        f'<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="1080" data-height="1920">'
        f'<div id="bgz" class="clip" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="0"><div id="grid"></div><div id="glow"></div>{streaks}{parts}</div>'
        + "".join(clips) +
        '</div><script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});\n'
        + "\n".join(bg) + "\n" + "\n".join(js) + '\nwindow.__timelines["main"]=tl;</script></body></html>')
open("index.html", "w").write(HTML)
json.dump(sorted(cues, key=lambda c: c["t"]), open("../edit/sfx_cues.json", "w"), indent=1)
print(f"{len(clips)} beats, {len(js)} tweens, {len(cues)} sfx cues, total {TOTAL}s")
print("modes", MODES)
