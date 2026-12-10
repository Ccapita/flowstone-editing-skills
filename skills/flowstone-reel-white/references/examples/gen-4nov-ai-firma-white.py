#!/usr/bin/env python3
"""„Toată lumea zice că a implementat AI. Fals.” (FlowStone, mie 4 nov, CTA AI). HyperFrames cards, 1080x1920, white
popout reel, navy wall hook (TOȚI AU / AI → FALS. is drawn on the wall by ../hook_wall.py in compose).

Modes (the compositor puts the video on top): split = cards in y 236-796, video frame below · face = video full screen ·
broll = the Higgsfield clip full screen · full = cards only (platform modules, CTA).
Every platform screen is a demo (small „demo” tag); no prices, no client numbers.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme_white import FS_CSS, SVG_DEFS

WS = json.load(open(sys.argv[1]))["words"]
EXPECT = {6: "AI", 9: "Fals.", 15: "Un", 16: "ChatGPT", 19: "browser", 20: "nu", 23: "implementare", 25: "Tu", 33: "Și",
          36: "cont", 38: "datele", 44: "antrenarea", 46: "O", 56: "O", 57: "platformă", 58: "a", 61: "uz", 63: "unde",
          65: "absolut", 67: "Clienți,", 68: "comenzi,", 69: "oferte,", 70: "follow-up-uri,", 71: "e-mailuri,", 72: "ba",
          75: "facturi.", 76: "Și", 78: "asistent", 80: "știe", 83: "firma", 88: "întreb", 93: "astăzi", 97: "răspunde.",
          98: "Automatizări", 99: "făcute", 101: "munca", 103: "repetitivă,", 104: "nu", 107: "șablon", 108: "oarecare.",
          109: "Un", 110: "agent", 112: "răspunde", 113: "clienților", 115: "pregătește", 117: "absolut", 118: "singur.",
          119: "O", 124: "foarte", 132: "Dacă", 136: "astfel", 138: "implementare", 140: "firma", 142: "scrie", 143: "AI",
          145: "comentarii", 147: "dă-mi", 149: "mesaj", 151: "privat."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
TOTAL = 50.35
HOOK_END = 3.55
SINK = (T(119) - 0.04, T(126) - 0.02)              # „O asemenea platformă o au foarte puțini”: push + red vignette, lifts on „Deci”
B_SPLIT1 = (T(15) - 0.10, T(25) - 0.14)            # ChatGPT tab
B_ROLL = (B_SPLIT1[1], T(33) - 0.08)               # „Tu îl întrebi, dar tot tu faci munca.”
B_SET = (B_ROLL[1], T(46) - 0.08)                  # training toggle
B_PLAT = (T(56) - 0.08, T(67) - 0.08)              # Platforma ta builds
B_MODS = (B_PLAT[1], T(76) - 0.08)                 # full: the modules, word by word
B_ASST = (B_MODS[1], T(98) - 0.10)                 # assistant chat
B_FLOW = (B_ASST[1], T(109) - 0.10)                # automation flow
B_AGT = (B_FLOW[1], T(119) - 0.12)                 # agent
B_CTA = (T(132) - 0.08, TOTAL)                     # full CTA

MODES = [("face", 0.0, B_SPLIT1[0]), ("split", B_SPLIT1[0], B_ROLL[0]), ("broll", B_ROLL[0], B_ROLL[1]),
         ("split", B_SET[0], B_SET[1]), ("face", B_SET[1], B_PLAT[0]), ("split", B_PLAT[0], B_PLAT[1]),
         ("full", B_MODS[0], B_MODS[1]), ("split", B_ASST[0], B_AGT[1]), ("face", B_AGT[1], B_CTA[0]), ("full", B_CTA[0], TOTAL)]
json.dump({"modes": MODES, "hook_end": HOOK_END, "total": TOTAL, "sink": SINK}, open("../edit/modes.json", "w"))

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
def strike(sel, t, dur=0.14):
    ft(sel, {"scaleX": 0}, {"scaleX": 1, "duration": dur, "ease": "power3.out"}, t); sfx("first-click.wav", t, 0.3)
def img(src, cls="", style="", id_=""):
    return f'<img src="{src}" class="{cls}" style="{style}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}/>'
E_ = html.escape

def ico(name, col="#0B0F17", w=2.2):
    P = {"users": '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 19.5c.6-3.4 3.1-5.2 6.2-5.2s5.6 1.8 6.2 5.2"/><circle cx="17" cy="9" r="2.6"/><path d="M16.4 14.2c2.6.2 4.3 1.9 4.8 4.8"/>',
         "cart": '<path d="M3 4h2.4l2.2 10.4h10.2L20 7H6.4"/><circle cx="9.4" cy="19" r="1.5"/><circle cx="16.6" cy="19" r="1.5"/>',
         "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
         "loop": '<path d="M20 11a8 8 0 0 0-14-4.6L4 8.6"/><path d="M4 4v4.6h4.6"/><path d="M4 13a8 8 0 0 0 14 4.6l2-2.2"/><path d="M20 20v-4.6h-4.6"/>',
         "mail": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/>',
         "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
         "inbox": '<path d="M4 13h4l1.6 3h4.8L16 13h4"/><path d="M5.5 5h13L20 13v6H4v-6z"/>',
         "crm": '<ellipse cx="12" cy="5.6" rx="7" ry="2.6"/><path d="M5 5.6v12.8c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6V5.6"/><path d="M5 12c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6"/>',
         "bolt": '<path d="M13 2 4.5 13.5H12L11 22l8.5-11.5H12z"/>',
         "spark": '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7z"/><path d="M19 15c.3 1.7 1.2 2.6 3 3-1.8.4-2.7 1.3-3 3-.3-1.7-1.2-2.6-3-3 1.8-.4 2.7-1.3 3-3z"/>',
         "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.6"/>',
         "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.4"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
         "plane": '<path d="M21.5 3 10.5 13.6"/><path d="M21.5 3 15 21l-4.5-7.4L3 9.5z"/>',
         "send": '<path d="M12 19V5"/><path d="m5.5 11.5 6.5-6.5 6.5 6.5"/>',
         "copy": '<rect x="8" y="8" width="12" height="13" rx="2.4"/><path d="M16 8V5.6A2.6 2.6 0 0 0 13.4 3H6.6A2.6 2.6 0 0 0 4 5.6v8.8A2.6 2.6 0 0 0 6.6 17H8"/>'}
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')
def head(title, extra=""):
    return f'<div class="ph1">{img("assets/logos/flowstone.png")}<b>{E_(title)}</b>{extra}</div>'
DEMO = '<div class="demo">DEMO</div>'

# ---------------------------------------------------------------- B1 hook plate (navy), TOȚI AU / AI / FALS are on the wall (compose)
clip("b1", 0.0, HOOK_END + 0.08, '<div class="hkbg"><div class="hkgrid" id="hkgrid"></div></div>', 2)
ft("#hkgrid", {"y": 0}, {"y": 60, "duration": HOOK_END, "ease": "none"}, 0.0)
sfx("whoosh-snap.mp3", 0.0, 0.28)                                    # TOȚI AU slams in
sfx("thud.wav", 0.16, 0.34)                                          # AI lands
sfx("pop.mp3", T(6) - 0.02, 0.22)                                    # „AI” spoken: punch
sfx("first-click.wav", 2.50, 0.32)                                   # the red strike
sfx("thud.wav", 2.64, 0.5)                                           # FALS.

# ---------------------------------------------------------------- B2 split: ChatGPT in a browser tab, struck through
s2, e2 = B_SPLIT1
b2 = ('<div class="wcard gpt" id="gpt"><div class="brbar"><i></i><i></i><i></i><div class="brurl" id="gurl">🔒 <b>chatgpt.com</b></div></div>'
      '<div class="gbody"><div class="glogo" id="glogo">' + img("assets/logos/openai-white.svg") + '</div>'
      '<div class="ghead">Cu ce te pot ajuta?</div>'
      '<div class="gin"><span class="pl">+</span>Întreabă orice<div class="go">' + ico("send", "#212121", 2.8) + '</div></div></div>'
      '<div class="gdim" id="gdim"></div></div>'
      '<div class="strike" id="stk2" style="left:40px;top:500px;width:1000px;transform:rotate(-8deg) scaleX(0)"></div>')
clip("b2", s2, e2, b2, 3)
drop_in("#gpt", s2 + 0.02); sfx("whoosh-snap.mp3", s2 + 0.02, 0.22)
punch("#glogo", T(16) - 0.02, 1.18, 0.1); sfx("pop.mp3", T(16), 0.22)
ft("#gurl", {"boxShadow": "0 0 0 0px rgba(60,108,240,0)"}, {"boxShadow": "0 0 0 4px rgba(60,108,240,0.9)", "duration": 0.12}, T(19) - 0.04)
punch("#gurl", T(19) - 0.04, 1.05, 0.08)
js.append(f'tl.fromTo("#stk2",{{scaleX:0,rotation:-8}},{{scaleX:1,rotation:-8,duration:0.16,ease:"power3.out"}},{T(20) - 0.04:.3f});')
sfx("first-click.wav", T(20) - 0.04, 0.32); sfx("thud.wav", T(20) + 0.1, 0.3)
to("#gdim", {"backgroundColor": "rgba(255,84,112,0.16)", "duration": 0.16}, T(20) - 0.02)
ft("#gpt", {"x": 0}, {"x": 10, "duration": 0.05, "yoyo": True, "repeat": 3}, T(20) + 0.1, ir=False)
punch("#gpt", T(23) - 0.02, 0.97, 0.1)
fade_out("#gpt", e2 - 0.14, 0.12); fade_out("#stk2", e2 - 0.14, 0.12)

# ---------------------------------------------------------------- B3 split: „Improve the model for everyone”, on
s3, e3 = B_SET
rows3 = ('<div class="srow"><div class="sl"><div class="s1"></div><div class="s2"></div></div><div class="tg0"></div></div>'
         '<div class="srow hot" id="hot"><div class="sl"><div class="nm">Improve the model for everyone</div>'
         '<div class="ds">Folosește conversațiile tale la antrenare</div></div><div class="tg" id="tg"><i></i></div>'
         '<div class="ringr" id="ringr"></div></div>'
         '<div class="srow"><div class="sl"><div class="s1" style="width:300px"></div><div class="s2" style="width:200px"></div></div><div class="tg0"></div></div>')
FILES = [("Clienți.xlsx", "XLS", "#1d7a45"), ("Oferte.pdf", "PDF", "#ff5470"), ("Facturi.pdf", "PDF", "#ff5470")]
files = "".join(f'<div class="file" id="f{k}" style="left:{90 + k * 300}px;top:690px"><b style="background:{c}">{x}</b>{E_(n)}</div>'
                for k, (n, x, c) in enumerate(FILES))
b3 = ('<div class="wcard set" id="set"><div class="seth">' + img("assets/logos/openai-white.svg") + 'Setări <span>· Controale de date</span></div>'
      + rows3 + '</div>' + files)
clip("b3", s3, e3, b3, 4)
drop_in("#set", s3 + 0.02); sfx("whoosh-snap.mp3", s3 + 0.02, 0.22)
punch("#hot", T(36) - 0.04, 1.03, 0.1)                                # „cont obișnuit”
to("#hot", {"backgroundColor": "rgba(255,255,255,0.06)", "duration": 0.14}, T(36) - 0.04)
for k in range(3):                                                    # „datele firmei tale” fly into the setting
    tk = T(38) - 0.06 + k * 0.16
    ft(f"#f{k}", {"opacity": 0, "y": 80, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "back.out(1.7)"}, tk)
    sfx("pop.mp3", tk, 0.2)
for k in range(3):
    tk = T(41) + k * 0.1                                              # „pot ajunge”: they slide up into the toggle row
    to(f"#f{k}", {"x": 650 - (90 + k * 300), "y": -330, "scale": 0.25, "opacity": 0, "duration": 0.42, "ease": "power2.in"}, tk)
sfx("whoosh-snap.mp3", T(41), 0.24)
ft("#ringr", {"opacity": 0, "scale": 1.1}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "back.out(2)"}, T(44) - 0.06)
sfx("thud.wav", T(44) - 0.04, 0.34)
punch("#tg", T(44) + 0.1, 1.25, 0.1)
fade_out("#set", e3 - 0.14, 0.12)

# ---------------------------------------------------------------- B4 split: Platforma ta builds itself
s4, e4 = B_PLAT
SIDE = ["users", "cart", "doc", "loop", "mail", "receipt"]
side = "".join(f'<i id="sd{k}">{ico(n, "#3C6CF0", 2.2)}</i>' for k, n in enumerate(SIDE))
PANS = [(130, 100, 380, 200, "#3C6CF0"), (530, 100, 384, 200, "#8828DE"), (130, 318, 784, 220, "#19E4F8")]
def spark(w, h, col, k):
    pts = [(0, h - 40), (w * 0.2, h - 70 - 10 * k), (w * 0.4, h - 60), (w * 0.6, h - 110), (w * 0.8, h - 95), (w, h - 140)]
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><path d="{d} L{w},{h} L0,{h}Z" fill="{col}" opacity="0.12"/>'
            f'<path id="spk{k}" d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="1400"/></svg>')
pans = "".join(f'<div class="pan" id="pn{k}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="pt1"></div>'
               f'<div class="pv" id="pv{k}">{["128", "34", ""][k]}</div>{spark(w, h, c, k)}</div>' for k, (x, y, w, h, c) in enumerate(PANS))
b4 = ('<div class="wcard plat fsedge" id="plat">' + head("Platforma ta", f'<div class="lock" id="lock">{ico("lock", "#3C6CF0", 2.6)}uz intern</div>')
      + DEMO + f'<div class="side">{side}</div>' + pans + '</div>')
clip("b4", s4, e4, b4, 5)
drop_in("#plat", s4 + 0.02); sfx("whoosh-snap.mp3", s4 + 0.02, 0.24)
for k in range(6):
    tk = s4 + 0.12 + k * 0.06
    pop(f"#sd{k}", tk, 0.22, 0.5)
    if k % 2 == 0: sfx("pop.mp3", tk, 0.14)
for k in range(3):
    tk = T(57) + 0.25 + k * 0.14
    ft(f"#pn{k}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, tk)
pop("#lock", T(61) - 0.04, 0.26, 0.6); sfx("pop.mp3", T(61) - 0.04, 0.22)
t_all = T(65) - 0.04                                                  # „absolut tot”: everything lights up
for k in range(3):
    to(f"#pn{k}", {"backgroundColor": "#ffffff", "boxShadow": "0 14px 36px rgba(60,108,240,0.18),0 0 0 3px #3C6CF0", "duration": 0.16}, t_all + k * 0.07)
    to(f"#pv{k}", {"color": "#0B0F17", "duration": 0.16}, t_all + k * 0.07)
    to(f"#spk{k}", {"strokeDashoffset": 0, "duration": 0.5, "ease": "power2.out"}, t_all + k * 0.07)
for k in range(6):
    to(f"#sd{k}", {"backgroundColor": "rgba(60,108,240,0.14)", "duration": 0.12}, t_all + k * 0.04)
punch("#plat", t_all + 0.05, 1.03, 0.1); sfx("whoosh-snap.mp3", t_all, 0.26); sfx("thud.wav", t_all + 0.12, 0.26)
to("#plat", {"opacity": 0, "scale": 1.06, "duration": 0.14, "ease": "power2.in"}, e4 - 0.15)

# ---------------------------------------------------------------- B5 full: the modules, one per word
s5, e5 = B_MODS
MODS = [("users", "Clienți", "128", 67), ("cart", "Comenzi", "34", 68), ("doc", "Oferte", "12", 69),
        ("loop", "Follow-up", "9", 70), ("mail", "E-mailuri", "41", 71), ("receipt", "Facturi", "27", 75)]
tiles = "".join(f'<div class="mt" id="mt{k}"><div class="ic"><div class="icg" id="icg{k}"></div>{ico(ic, "#3C6CF0", 2.2)}</div>'
                f'<div class="nm">{E_(nm)}</div><div class="v fsg" id="v{k}">{v}</div></div>' for k, (ic, nm, v, _) in enumerate(MODS))
b5 = (f'<div class="mods abs" id="mods"><div class="mhd" id="mhd">{img("assets/logos/flowstone.png")}<b>Platforma ta</b>{DEMO}</div>'
      f'<div class="mgrid">{tiles}</div></div>')
clip("b5", s5, e5, b5, 6)
ft("#mods", {"opacity": 0, "y": 80}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "power3.out"}, s5)
sfx("whoosh-snap.mp3", s5, 0.22)
for k, (ic, nm, v, wi) in enumerate(MODS):
    tk = T(wi) - 0.05
    if k == 5: tk = T(72) + 0.02                                      # „ba chiar și facturi”: lands early, punches on „facturi”
    ft(f"#mt{k}", {"opacity": 0.28, "scale": 0.94}, {"opacity": 1, "scale": 1, "duration": 0.24, "ease": "back.out(2.2)"}, tk)
    to(f"#mt{k}", {"boxShadow": "0 18px 44px rgba(60,108,240,0.16),0 0 0 3px #3C6CF0", "duration": 0.14}, tk)
    to(f"#icg{k}", {"opacity": 1, "duration": 0.14}, tk)
    js.append(f'tl.set("#mt{k} .ic svg",{{attr:{{stroke:"#ffffff"}}}},{tk:.3f});')
    pop(f"#v{k}", tk + 0.08, 0.24, 0.5)
    sfx("pop.mp3", tk, 0.24 if k < 5 else 0.3)
punch("#mt5", T(75) - 0.02, 1.07, 0.1); sfx("thud.wav", T(75), 0.28)
to("#mods", {"opacity": 0, "y": -50, "duration": 0.16, "ease": "power2.in"}, e5 - 0.17)

# ---------------------------------------------------------------- B6 split: the assistant knows the firm
s6, e6 = B_ASST
Q = "Câte oferte am trimis astăzi?"
CH6 = [("users", "Clienți"), ("doc", "Oferte"), ("receipt", "Facturi")]
chips = "".join(f'<div class="chip" id="cp{k}">{ico(i, "#3C6CF0", 2.2)}{n}</div>' for k, (i, n) in enumerate(CH6))
b6 = ('<div class="wcard asst fsedge" id="asst"><div class="ph1"><div class="av2" id="av2">' + img("assets/logos/flowstone.png")
      + '</div><div class="onl"></div><b>Asistentul firmei</b></div>' + DEMO
      + f'<div class="chips" id="chips">{chips}</div>'
      + '<div class="ab"><div class="mb u" id="q6">' + E_(Q) + '</div><div class="typ2" id="typ6"><i></i><i></i><i></i></div>'
        '<div class="mb a" id="a6">Azi ai trimis <b class="fsg">7 oferte</b>. 3 așteaptă răspuns.</div></div>'
        '<div class="ain"><span class="ph" id="ph6">Întreabă ceva despre firmă…</span><span class="tx" id="tx6"></span>'
        '<div class="snd" id="snd6">' + ico("send", "#ffffff", 2.8) + '</div></div></div>')
clip("b6", s6, e6, b6, 7)
drop_in("#asst", s6 + 0.02); sfx("whoosh-snap.mp3", s6 + 0.02, 0.22)
pop("#av2", T(78) - 0.04, 0.3, 0.5); sfx("pop.mp3", T(78) - 0.04, 0.22)
for k in range(3):                                                    # „știe tot despre firma ta”
    tk = T(80) - 0.04 + k * 0.12
    pop(f"#cp{k}", tk, 0.24, 0.6); sfx("pop.mp3", tk, 0.16)
punch("#chips", T(83) - 0.02, 1.06, 0.1)
t_q = T(88) + 0.02                                                    # „îl întreb” → types the question
st("#ph6", {"display": "none"}, t_q)                                  # display, not opacity: the typed text starts at the left
to("#chips", {"opacity": 0, "y": -30, "duration": 0.16}, t_q)
t_typed = T(92) + 0.1                                                 # typed by „trimis”, sent on „astăzi”
typewrite("#tx6", Q, t_q, t_typed - t_q)
for k in range(8): sfx("caption-mouse-down.wav", t_q + k * (t_typed - t_q) / 8, 0.1)
t_send = T(93) - 0.02
to("#snd6", {"backgroundColor": "#3C6CF0", "duration": 0.08}, t_send - 0.12)
punch("#snd6", t_send, 0.85, 0.06); sfx("first-click.wav", t_send, 0.3)
st("#tx6", {"display": "none"}, t_send + 0.06); st("#ph6", {"display": "inline"}, t_send + 0.06)
ft("#q6", {"opacity": 0, "y": 40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "back.out(1.6)"}, t_send + 0.06)
sfx("pop.mp3", t_send + 0.06, 0.24)
ft("#typ6", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, t_send + 0.24)
for k in range(3):
    ft(f"#typ6 i:nth-child({k + 1})", {"y": 0}, {"y": -8, "duration": 0.14, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t_send + 0.26 + k * 0.07, ir=False)
t_a = T(94) - 0.1                                                     # the answer lands on „și îți va răspunde” and holds ~1 s
st("#typ6", {"display": "none"}, t_a)
ft("#a6", {"opacity": 0, "y": 30, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.5)"}, t_a)
sfx("pop.mp3", t_a, 0.3)
punch("#a6", t_a + 0.36, 1.04, 0.1)
fade_out("#asst", e6 - 0.14, 0.12)

# ---------------------------------------------------------------- B7 split: automations on his flow, not a template
s7, e7 = B_FLOW
NODES = [("inbox", "Cerere nouă", 20, 30), ("doc", "Ofertă", 268, 30), ("mail", "E-mail", 516, 30), ("crm", "CRM", 764, 30)]
nodes = "".join(f'<div class="nd" id="nd{k}" style="left:{x}px;top:{y}px"><div class="ic">{ico(i, "#ffffff", 2.3)}</div><b>{E_(n)}</b></div>'
                for k, (i, n, x, y) in enumerate(NODES))
LN = "M 126 128 L 870 128"
lines = (f'<svg class="ln" width="980" height="560" viewBox="0 0 980 560"><path d="{LN}" stroke="#e3e7ef" stroke-width="8" fill="none"/>'
         f'<path id="fl7" d="{LN}" stroke="url(#fsg)" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="744" stroke-dashoffset="744"/>'
         '<circle id="dot7" cx="126" cy="128" r="13" fill="#19E4F8" opacity="0" style="filter:drop-shadow(0 0 10px #19E4F8)"/></svg>')
tpl = f'<div class="tpl" id="tpl"><div class="ic">{ico("copy", "#9aa1b2", 2.2)}</div><b>Șablon</b></div>'
b7 = (f'<div class="flow abs" id="flow">{lines}{nodes}{tpl}'
      '<div class="strike" id="stk7" style="left:300px;top:462px;width:380px;transform:rotate(-10deg) scaleX(0)"></div></div>')
clip("b7", s7, e7, b7, 8)
ft("#flow", {"opacity": 0}, {"opacity": 1, "duration": 0.12}, s7)
NT = [s7 + 0.04, T(99) - 0.04, T(101) - 0.04, T(103) - 0.04]
for k, tk in enumerate(NT):
    pop(f"#nd{k}", tk, 0.26, 0.5); sfx("pop.mp3", tk, 0.22)
to("#fl7", {"strokeDashoffset": 0, "duration": NT[3] - NT[0] + 0.1, "ease": "none"}, NT[0] + 0.05)
ft("#dot7", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, NT[3] + 0.15)
ft("#dot7", {"attr": {"cx": 126}}, {"attr": {"cx": 870}, "duration": 0.7, "ease": "power1.inOut", "repeat": 2}, NT[3] + 0.15, ir=False)
for k in range(4): to(f"#nd{k}", {"boxShadow": "0 18px 44px rgba(60,108,240,0.18),0 0 0 3px #3C6CF0", "duration": 0.12}, NT[3] + 0.15 + k * 0.23)
pop("#tpl", T(104) - 0.06, 0.26, 0.7); sfx("pop.mp3", T(104) - 0.06, 0.18)
js.append(f'tl.fromTo("#stk7",{{scaleX:0,rotation:-10}},{{scaleX:1,rotation:-10,duration:0.14,ease:"power3.out"}},{T(108) - 0.04:.3f});')
sfx("first-click.wav", T(108) - 0.04, 0.32)
to("#tpl", {"y": 60, "rotation": 6, "opacity": 0.35, "duration": 0.3, "ease": "power2.in"}, T(108) + 0.16)
to("#stk7", {"opacity": 0, "duration": 0.2}, T(108) + 0.3)
fade_out("#flow", e7 - 0.14, 0.12)

# ---------------------------------------------------------------- B8 split: the agent answers and prepares the offer alone
s8, e8 = B_AGT
b8 = ('<div class="wcard agt fsedge" id="agt"><div class="ph1"><div class="av2" id="av8">' + img("assets/logos/flowstone.png")
      + '</div><div class="onl"></div><b>Agent AI</b><span style="font-size:22px;color:#1fb866;font-weight:700;margin-left:6px">online</span></div>' + DEMO
      + '<div class="ab"><div class="mb a" id="c8" style="opacity:1">Bună! Îmi trimiteți o ofertă pentru 50 de tricouri cu logo?</div>'
        '<div class="typ2" id="typ8"><i></i><i></i><i></i></div>'
        '<div class="mb u" id="r8">Sigur! Vă pregătesc oferta acum.</div>'
        '<div class="pdf" id="pdf8"><div class="pi">PDF</div><div><div class="pn">Oferta_0147.pdf</div><div class="pb"><i id="pb8"></i></div></div>'
        '<div class="ok" id="ok8">✓</div></div></div></div>')
clip("b8", s8, e8, b8, 9)
drop_in("#agt", s8 + 0.02); sfx("whoosh-snap.mp3", s8 + 0.02, 0.22)
punch("#av8", T(110) - 0.02, 1.2, 0.1)
ft("#typ8", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, T(112) - 0.1)
for k in range(3):
    ft(f"#typ8 i:nth-child({k + 1})", {"y": 0}, {"y": -8, "duration": 0.14, "yoyo": True, "repeat": 2, "ease": "sine.inOut"}, T(112) - 0.08 + k * 0.07, ir=False)
t_r = T(113) - 0.02
st("#typ8", {"display": "none"}, t_r)
ft("#r8", {"opacity": 0, "y": 30, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.5)"}, t_r)
sfx("pop.mp3", t_r, 0.28)
t_p = T(115) - 0.04
ft("#pdf8", {"opacity": 0, "y": 40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.6)"}, t_p)
sfx("whoosh-snap.mp3", t_p, 0.2)
to("#pb8", {"scaleX": 1, "duration": T(117) - t_p - 0.1, "ease": "power1.inOut"}, t_p + 0.2)
pop("#ok8", T(117) + 0.02, 0.26, 0.4); sfx("thud.wav", T(117) + 0.02, 0.26)
punch("#pdf8", T(118) - 0.02, 1.05, 0.1)
fade_out("#agt", e8 - 0.14, 0.12)

# ---------------------------------------------------------------- face: „foarte puțini” (the push and the red are in compose)
sfx("whoosh-snap.mp3", SINK[0], 0.2)
sfx("thud.wav", T(124) - 0.02, 0.42)                                  # „foarte puțini” lands
sfx("whoosh-snap.mp3", SINK[1], 0.18)                                 # „Deci nu ești chiar în urmă”: the red lifts

# ---------------------------------------------------------------- B9 full CTA: the three offers → comment AI → DM
s9, e9 = B_CTA
OFF = [("grid", "Platforma ta"), ("bolt", "Automatizări"), ("spark", "Agent AI")]
offs = "".join(f'<div class="op fsedge" id="op{k}"><div class="ic">{ico(i, "#ffffff", 2.3)}</div>{E_(n)}</div>' for k, (i, n) in enumerate(OFF))
skel = "".join(f'<div class="igc"><div class="iga"></div><div><div class="skl" style="width:{w1}px"></div>'
               f'<div class="skl s" style="width:{w2}px"></div></div></div>' for w1, w2 in [(420, 300)])
b9 = (f'<div class="offer abs" id="offer">{offs}</div>'
      '<div class="ig cta abs" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>'
      '<div class="igc mine" id="mine"><div class="iga">tu</div><div><div class="igu">tu <span>acum</span></div><div class="igtx fsg">AI</div></div></div>'
      + skel + '<div class="iginput"><div class="iga">tu</div>'
      '<div class="igfield"><span class="igph" id="igph">Adaugă un comentariu…</span><span class="igtyped fsg" id="igtyped"></span></div>'
      '<div class="igpost" id="igpost">Postează</div></div></div>'
      f'<div class="dmp abs" id="dmp">{ico("plane", "#ffffff", 2.2)}Mesaj în privat</div>')
clip("b9", s9, e9, b9, 10)
OT = [s9 + 0.04, T(136) - 0.04, T(138) - 0.04]
for k, tk in enumerate(OT):
    ft(f"#op{k}", {"opacity": 0, "y": 40, "scale": 0.85}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.8)"}, tk)
    sfx("pop.mp3", tk, 0.24)
for k in range(3): punch(f"#op{k}", T(140) - 0.04 + k * 0.06, 1.06, 0.08)
t_kw, t_post = T(143) - 0.04, T(145) + 0.06
to("#offer", {"opacity": 0.35, "scale": 0.8, "y": -210, "duration": 0.24, "ease": "power2.out"}, T(142) - 0.2)
ft("#ig", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "power3.out"}, T(142) - 0.16)
sfx("whoosh-snap.mp3", T(142) - 0.16, 0.24)
st("#igph", {"opacity": 0}, t_kw)
typewrite("#igtyped", "AI", t_kw, 0.14)
for k in range(2): sfx("caption-mouse-down.wav", t_kw + k * 0.07, 0.2)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_kw + 0.14)
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.42)
st("#igtyped", {"opacity": 0}, t_post + 0.08); st("#igph", {"opacity": 1}, t_post + 0.08)
ft("#mine", {"opacity": 0, "height": 0}, {"opacity": 1, "height": 150, "duration": 0.26, "ease": "back.out(1.6)"}, t_post + 0.08)
sfx("pop.mp3", t_post + 0.1, 0.34)
pop("#dmp", T(147) - 0.04, 0.3, 0.6); sfx("whoosh-snap.mp3", T(147) - 0.04, 0.22)
punch("#dmp", T(151) - 0.02, 1.06, 0.1); sfx("pop.mp3", T(151), 0.24)
punch("#mine", T(151) + 0.5, 1.03, 0.1)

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
for m in MODES: print(f"  {m[0]:6s} {m[1]:6.2f}-{m[2]:6.2f}")
