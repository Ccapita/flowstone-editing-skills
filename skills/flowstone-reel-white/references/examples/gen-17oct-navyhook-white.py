#!/usr/bin/env python3
"""„Cine răspunde când tu ești ocupat?” (FlowStone, 17 oct, CTA MESAJ). HyperFrames cards, 1080x1920.

Hook on the navy plate (0 - 4.18, „telefonul explodează”), everything after on the white plate (fs_theme_white).
Modes (the compositor puts the video on top): Full = cards fill the screen (main zone y 250-1260, caption lane
y 1290-1400 stays clear) · Split = cards in y 250-780, video frame below · Face = video full screen.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/tF/transcripts/cutF.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme_white import FS_CSS, SVG_DEFS, GRAD, CYAN, BLUE, VIOLET, RED

d = json.load(open(sys.argv[1]))
WS = [w for w in d["words"] if w.get("type") != "spacing" and w.get("start") is not None]
EXPECT = {0: "Plătești", 1: "reclame", 4: "scrie", 5: "clienții,", 7: "cine", 8: "răspunde", 10: "tu", 12: "ocupat?",
          13: "Imaginează-ți,", 16: "10", 17: "seara", 19: "cineva", 26: "platformă", 28: "aveți", 32: "cât", 35: "Tu",
          39: "dimineață,", 40: "dar", 43: "omul", 47: "comandat", 50: "altă", 52: "Noi", 55: "automatizare", 57: "preia",
          61: "răspunde", 63: "informațiile", 64: "magazinului", 66: "Pune", 67: "întrebările", 68: "necesare,",
          69: "salvează", 70: "cererea", 72: "streamă-te", 74: "rezumat", 77: "caută", 81: "ai", 83: "făcut", 87: "Iar",
          91: "întrebare", 94: "nu", 97: "rezolva,", 99: "trimite", 101: "către", 103: "Înainte", 105: "Black",
          108: "sărbători,", 109: "merită", 111: "verifici", 116: "mesajele", 119: "după", 121: "Tu", 125: "afacere,",
          131: "primul", 133: "Scrie", 134: "mesaj", 136: "comentarii", 139: "privat", 141: "spunem", 153: "automatiza."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
# CLAUDE.md rule 3: words after a cut pause start where the speech really starts (energy envelope, not whisper)
ONSET = {13: 4.24, 52: 16.56, 103: 33.74, 133: 43.66}
for i, t in ONSET.items(): WS[i] = {**WS[i], "start": t}
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)
TOTAL = 50.83
HOOK_END = 4.18

MODES = [("full", 0.0, HOOK_END), ("split", HOOK_END, T(35)), ("face", T(35), T(40)), ("full", T(40), 16.50),
         ("split", 16.50, T(66)), ("full", T(66), T(87)), ("split", T(87), 33.68), ("full", 33.68, 39.78),
         ("face", 39.78, 43.60), ("split", 43.60, TOTAL)]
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
def steps_text(pairs, t0, t1):
    """Seek-safe text switches: pairs = [(time, selector, text), ...] applied on every render between t0 and t1."""
    js.append("(function(){const P=%s;tl.to({},{duration:%.3f,onUpdate:function(){const t=this.time()+%.3f;const last={};"
              "for(const [tt,sel,tx] of P){if(t>=tt)last[sel]=tx;}for(const sel in last){const el=document.querySelector(sel);"
              "if(el.textContent!==last[sel])el.textContent=last[sel];}}},%.3f);})();" % (J(pairs), t1 - t0, t0, t0))
def shake(sel, t, amp=12):
    ft(sel, {"x": 0}, {"keyframes": [{"x": -amp, "duration": 0.035}, {"x": amp - 3, "duration": 0.035},
                                      {"x": -amp // 2, "duration": 0.035}, {"x": 0, "duration": 0.035}]}, t, ir=False)
def pop(sel, t, dur=0.3, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.16): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def mark(sel, t, dur=0.26): ft(f"{sel} i", {"scaleX": 0}, {"scaleX": 1, "duration": dur, "ease": "power2.out"}, t)
def img(src, cls="", style="", id_=""):
    return f'<img src="{src}" class="{cls}" style="{style}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}/>'
def enter(sel, t, dy=50, dur=0.28):
    ft(sel, {"opacity": 0, "y": dy}, {"opacity": 1, "y": 0, "duration": dur, "ease": "power3.out"}, t)
E_ = html.escape

def flaps(prefix, hhmm):
    s = hhmm.replace(":", "")
    return "".join(f'<div class="flap"><div class="fch" id="{prefix}{k}">{s[k]}</div><div class="fmid"></div></div>'
                   + ('<div class="tcol">:</div>' if k == 1 else '') for k in range(4))
def flip_to(prefix, old, new, t, pairs):
    o, n = old.replace(":", ""), new.replace(":", "")
    for g in range(4):
        if o[g] == n[g]: continue
        ft(f"#{prefix}{g}", {"rotationX": -90}, {"rotationX": 0, "duration": 0.12, "ease": "power2.out"}, t + g * 0.015, ir=False)
        pairs.append([round(t, 3), f"#{prefix}{g}", n[g]])

def dm(id_, top, body, extra=""):
    return (f'<div class="dm" id="{id_}" style="top:{top}px{extra}"><div class="dmh"><div class="dmav"><div>A</div></div>'
            '<div class="dmn">Ana M.<small>Instagram · activă acum</small></div>'
            + img("assets/logos/instagram-icon.svg", "dmig") + f'</div><div class="dmb">{body}</div></div>')
def msg(id_, cls, text, show=False):
    return f'<div class="msg {cls}" id="{id_}"{" style=" + chr(34) + "opacity:1" + chr(34) if show else ""}>{text}</div>'
DOTS = '<i></i><i></i><i></i>'
def bounce_dots(sel, t0, t1):
    n = max(1, int((t1 - t0) / 0.36))
    for k in range(3):
        ft(f"{sel} i:nth-child({k + 1})", {"y": 0}, {"y": -9, "duration": 0.18, "yoyo": True, "repeat": n * 2 - 1, "ease": "sine.inOut"},
           t0 + k * 0.1, ir=False)

# ---------------------------------------------------------------- B1 HOOK (navy): bills -> messages explode -> nobody answers
NOTIFS = [("Ana M.", "Cât costă livrarea?", "#e1306c"), ("Radu", "Mai aveți mărimea M?", BLUE), ("Ioana P.", "Sunteți deschiși mâine?", VIOLET),
          ("Mihai", "Bună, e cineva acolo?", "#29a36b"), ("Elena", "Se poate livra azi?", "#f08c2a"), ("Cristi", "Aveți pe stoc?", "#19b5c8")]
nts = "".join(f'<div class="nt" id="nt{k}" style="top:{196 + k * 106}px"><div class="ntav" style="background:{c}">{n[0]}</div>'
              f'<div class="nttx"><div class="ntn">{E_(n)}<span>acum</span></div><div class="ntm">{E_(m)}</div></div></div>'
              for k, (n, m, c) in enumerate(NOTIFS))
BUBS = [("Cât costă livrarea?", 40, 360, 0), ("Mai aveți mărimea M?", 560, 470, 1), ("Sunteți deschiși?", 60, 590, 0),
        ("Bună, e cineva?", 650, 700, 1), ("Se poate azi?", 40, 820, 0), ("Aveți pe stoc?", 660, 930, 1),
        ("Ce culori aveți?", 70, 1050, 0), ("Răspundeți?", 650, 1140, 1)]
bubs = "".join(f'<div class="bb{" r" if r else ""}" id="bb{k}" style="left:{x}px;top:{y}px">{E_(t)}<b></b></div>' for k, (t, x, y, r) in enumerate(BUBS))
BILLS = [(-360, -430, -25, 18), (390, -380, 20, -14), (-430, 110, -15, 10), (430, 190, 18, -10), (-210, -560, -10, 22), (270, 520, 12, -18)]
bills = "".join(f'<div class="bill" id="bl{k}" style="left:425px;top:640px">100 <small>LEI</small></div>' for k in range(len(BILLS)))
b1 = ('<div class="hkbg" id="hkbg"><div class="hkgrid" id="hkgrid"></div><div class="hkcam" id="hkcam">'
      '<div class="ph" id="ph"><div class="phnotch"></div><div class="phs"><div class="phtime">22:00</div>' + nts
      + '<div class="typ" id="typ">' + DOTS + '</div></div></div>'
      + bills + '<div class="badge" id="badge">1</div>' + bubs + '</div><div class="hkvig" id="hkvig"></div></div>')
clip("b1", 0.0, HOOK_END + 0.02, b1, 2)
ft("#hkcam", {"scale": 1.07}, {"scale": 1, "duration": 1.0, "ease": "power2.out"}, 0.0)                     # moving from frame 1
ft("#hkgrid", {"y": 0}, {"y": 110, "duration": 4.2, "ease": "none"}, 0.0)
ft("#ph", {"x": -5}, {"x": 5, "duration": 0.05, "yoyo": True, "repeat": 19, "ease": "none"}, 0.0, ir=False)   # vibrating
st("#nt0", {"opacity": 1}, 0.0)
ft("#badge", {"scale": 1}, {"scale": 1.12, "duration": 0.2, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, 0.05, ir=False)
for k, (dx, dy, r0, r1) in enumerate(BILLS):                       # „Plătești reclame”: the money goes into the phone
    tb = 0.0 + k * 0.15
    ft(f"#bl{k}", {"opacity": 1, "x": dx, "y": dy, "rotation": r0, "scale": 1.1},
       {"opacity": 0, "x": 0, "y": 0, "rotation": r1, "scale": 0.22, "duration": 0.42, "ease": "power2.in"}, tb, ir=True)
    punch("#ph", tb + 0.4, 1.025, 0.05)
    if k % 2 == 0: sfx("whoosh-snap.mp3", tb + 0.05, 0.16)
counter = [[0.0, "#badge", "1"]]
t_b0 = T(4)                                                        # „scrie clienții”: messages burst out
for k, (t, x, y, r) in enumerate(BUBS):
    tk = t_b0 + k * 0.12
    w = len(t) * 19 + 60
    ft(f"#bb{k}", {"opacity": 0, "scale": 0.3, "x": 540 - (x + w / 2), "y": 780 - (y + 40)},
       {"opacity": 1, "scale": 1, "x": 0, "y": 0, "duration": 0.22, "ease": "back.out(1.6)"}, tk)
    punch("#hkcam", tk, 1.03, 0.05)
    sfx("pop.mp3", tk, 0.18)
for k in range(1, 6):
    ft(f"#nt{k}", {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0, "duration": 0.16, "ease": "power2.out"}, t_b0 + 0.06 + (k - 1) * 0.19)
for k, n in enumerate([2, 4, 5, 7, 9, 11, 13, 16, 18, 21, 23, 25, 27]):
    tk = t_b0 + k * 0.08
    counter.append([round(tk, 3), "#badge", str(n)])
    if k % 2 == 0: sfx("caption-mouse-down.wav", tk, 0.12)
    if k % 3 == 0: punch("#badge", tk, 1.18, 0.05)
t_freeze = T(7)                                                    # „cine răspunde”: everything stops, typing…
to(".bb", {"opacity": 0.4, "duration": 0.16}, t_freeze)
pop("#typ", T(8) - 0.06, 0.24, 0.4)
sfx("first-click.wav", T(8) - 0.06, 0.18)
bounce_dots("#typ", T(8) + 0.1, T(10) - 0.1)
to("#typ", {"opacity": 0, "scale": 0.3, "duration": 0.18, "ease": "power2.in"}, T(10) - 0.08)   # … and nobody answers
t_bury = T(12) - 0.16                                              # „ocupat”: buried in messages, lands before the word
for k, (t, x, y, r) in enumerate(BUBS):
    w = len(t) * 19 + 60
    to(f"#bb{k}", {"opacity": 1, "x": (540 - (x + w / 2)) * 0.5, "y": (760 - (y + 40)) * 0.42, "rotation": (-1) ** k * (4 + k % 3 * 3),
                   "scale": 1.04, "duration": 0.16, "ease": "power3.in"}, t_bury + k * 0.025)
counter.append([round(t_bury + 0.12, 3), "#badge", "41"])
punch("#badge", t_bury + 0.12, 1.35, 0.1)
to("#hkvig", {"opacity": 1, "duration": 0.2}, t_bury + 0.1)
shake("#hkcam", t_bury + 0.2, 18)
sfx("thud.wav", t_bury + 0.18, 0.5)
ft("#badge", {"scale": 1}, {"scale": 1.1, "duration": 0.22, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t_bury + 0.36, ir=False)
steps_text(counter, 0.0, HOOK_END)
to("#hkcam", {"scale": 1.22, "opacity": 0, "duration": 0.12, "ease": "power2.in"}, HOOK_END - 0.11)
sfx("whoosh-snap.mp3", HOOK_END - 0.1, 0.26)

# ---------------------------------------------------------------- B2 split: 22:00 (+ AI B-roll 6.00-8.42 in the compositor)
s2 = HOOK_END - 0.04
b2 = (f'<div class="clk" id="clk2" style="top:385px">{flaps("c2", "21:59")}</div>'
      + img("assets/fluent/moon.png", "cico", "left:880px;top:285px;opacity:0", "moon2"))
clip("b2", s2, 8.5, b2, 3)
enter("#clk2", s2 + 0.06, 60)
ft("#clk2", {"scale": 1}, {"scale": 1.05, "duration": 4.0, "ease": "sine.inOut"}, s2 + 0.3, ir=False)
sfx("whoosh-snap.mp3", s2 + 0.04, 0.2)
p2 = []
flip_to("c2", "21:59", "22:00", T(16) - 0.05, p2)
sfx("caption-mouse-down.wav", T(16) - 0.05, 0.24); sfx("caption-mouse-down.wav", T(16) + 0.03, 0.14)
steps_text(p2, s2, 8.5)
pop("#moon2", T(17) - 0.04, 0.3, 0.3)
ft("#moon2", {"rotation": -8}, {"rotation": 8, "duration": 1.2, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, T(17) + 0.3, ir=False)
sfx("pop.mp3", T(17) - 0.02, 0.2)

s2b = 8.36
body2 = ('<div class="dts">azi, 22:00</div>' + msg("m2a", "in", "Bună! Mai aveți produsul ăsta?") + msg("m2b", "in", "Cât costă livrarea?"))
clip("b2b", s2b, T(35) + 0.06, dm("dm2", 250, body2), 4)
enter("#dm2", s2b + 0.04, 40, 0.26)
sfx("whoosh-snap.mp3", s2b + 0.04, 0.18)
pop("#m2a", T(28) - 0.06, 0.26, 0.7); sfx("pop.mp3", T(28) - 0.06, 0.24)
pop("#m2b", T(32) - 0.06, 0.26, 0.7); sfx("pop.mp3", T(32) - 0.06, 0.24)

# ---------------------------------------------------------------- B4 full: the night passes, 08:12 reply, „am comandat din altă parte”
s4 = T(40) - 0.04
NIGHT = ["22:01", "23:40", "01:15", "03:30", "05:50", "08:12"]
body4 = ('<div class="dts">azi, 22:00</div>' + msg("m4a", "in", "Bună! Mai aveți produsul ăsta?", True)
         + msg("m4b", "in", "Cât costă livrarea?", True) + '<div class="dts" id="d4" style="opacity:0">mâine, 08:12</div>'
         + msg("m4c", "out", "Bună dimineața! Da, îl avem 😊")
         + msg("m4d", "in lost", 'Mersi, am comandat deja <span class="mk red" id="mk4"><i></i>din altă parte.</span>'))
b4 = (f'<div class="clk" id="clk4" style="top:290px">{flaps("c4", NIGHT[0])}</div>'
      + img("assets/fluent/moon.png", "cico", "left:880px;top:250px", "moon4") + '<div class="sun" id="sun4" style="left:888px;top:258px"></div>'
      + dm("dm4", 600, body4))
clip("b4", s4, 16.56, b4, 5)
ft("#clk4", {"opacity": 0, "scale": 0.9}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(1.6)"}, s4)
enter("#dm4", s4 + 0.06, 60, 0.26)
sfx("whoosh-snap.mp3", s4, 0.2)
p4 = []
for k in range(1, len(NIGHT)):
    tk = s4 + 0.1 + k * 0.17
    flip_to("c4", NIGHT[k - 1], NIGHT[k], tk, p4)
    punch("#clk4", tk, 1.03, 0.05)
    sfx("caption-mouse-down.wav", tk, 0.2)
steps_text(p4, s4, 16.56)
t_sun = s4 + 0.1 + 4 * 0.17
to("#moon4", {"opacity": 0, "rotation": 90, "scale": 0.4, "duration": 0.16}, t_sun)
pop("#sun4", t_sun + 0.08, 0.3, 0.3)
pop("#d4", T(43) - 0.2, 0.2, 0.8)
pop("#m4c", T(43) - 0.06, 0.26, 0.7); sfx("pop.mp3", T(43) - 0.06, 0.22)
pop("#m4d", T(47) - 0.1, 0.28, 0.7); sfx("pop.mp3", T(47) - 0.08, 0.26)
mark("#mk4", T(50) - 0.04, 0.3)
shake("#m4d", T(50), 12); sfx("thud.wav", T(50), 0.4)
fade_out("#b4", 16.56 - 0.14, 0.12)

# ---------------------------------------------------------------- B5 split: FlowStone builds it -> instant reply from the store info
s5 = 16.50
body5 = ('<div class="dts">azi, 22:00</div>' + msg("m5a", "in", "Cât costă livrarea?", True)
         + f'<div class="msg out fs dots" id="m5t">{DOTS}</div>'
         + msg("m5b", "out fs", "Da, e pe stoc ✓ Livrarea e prin curier, în 1–2 zile.")
         + '<div class="chips"><div class="chip fsedge" id="ch1">📦 Stoc</div><div class="chip fsedge" id="ch2">🚚 Livrare</div>'
           '<div class="chip fsedge" id="ch3">🏷️ Prețuri</div></div>')
b5 = ('<div class="fsh" id="fsh">' + img("assets/logos/flowstone.png", "fstile") + '<div class="fsname">FlowStone</div></div>'
      + dm("dm5", 250, body5, ";opacity:0"))
clip("b5", s5, T(66) + 0.06, b5, 6)
st("#m5t", {"display": "none"}, s5)
ft("#fsh", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(52) - 0.04)
sfx("pop.mp3", T(52) - 0.02, 0.3)
to("#fsh", {"opacity": 0, "scale": 0.5, "y": -120, "duration": 0.18, "ease": "power2.in"}, T(55) - 0.12)
ft("#dm5", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, T(55) - 0.02)
sfx("whoosh-snap.mp3", T(55) - 0.04, 0.2)
st("#m5t", {"display": "flex"}, T(57) - 0.06)
pop("#m5t", T(57) - 0.06, 0.22, 0.6); sfx("first-click.wav", T(57) - 0.06, 0.16)
bounce_dots("#m5t", T(57) + 0.1, T(61) - 0.12)
st("#m5t", {"display": "none"}, T(61) - 0.1)
pop("#m5b", T(61) - 0.1, 0.28, 0.7); sfx("pop.mp3", T(61) - 0.08, 0.3)
for k, t in [(1, T(63) - 0.04), (2, T(63) + 0.3), (3, T(64) - 0.02)]:
    pop(f"#ch{k}", t, 0.24, 0.5); sfx("pop.mp3", t, 0.16)

# ---------------------------------------------------------------- B6 full: questions -> request saved -> WhatsApp summary
s6 = T(66) - 0.04
body6 = (msg("m6a", "out fs", "Ce mărime porți?") + msg("m6b", "in", "M") + msg("m6c", "out fs", "Unde livrăm?") + msg("m6d", "in", "Iași"))
b6 = (dm("dm6", 250, body6)
      + '<div class="srow" id="srow" style="top:790px">' + img("assets/logos/google-sheets.svg")
      + '<div class="scell">Ana M.</div><div class="scell">hanorac gri</div><div class="scell">M</div><div class="scell">Iași</div>'
        '<div class="sok" id="sok">✓</div></div>'
      '<div class="lock" id="lock6" style="top:950px"><div class="lknot" id="lkn6">' + img("assets/logos/whatsapp-icon.svg", "lkico")
      + '<div class="lktx"><div class="lkt1"><b>WhatsApp</b><span>acum</span></div><div class="lkt2">Rezumat: Ana M.</div>'
        '<div class="lkt3"><span class="mk" id="mk6a"><i></i>Caută: hanorac gri, M, livrare în Iași</span></div>'
        '<div class="lkt3"><span class="mk" id="mk6b"><i></i>De făcut: confirmi comanda</span></div></div></div></div>')
clip("b6", s6, T(87) + 0.06, b6, 7)
enter("#dm6", s6 + 0.02, 50, 0.24)
pop("#m6a", T(67) - 0.04, 0.24, 0.7); sfx("pop.mp3", T(67) - 0.04, 0.22)
pop("#m6b", T(67) + 0.3, 0.22, 0.7); sfx("pop.mp3", T(67) + 0.3, 0.16)
pop("#m6c", T(68) - 0.04, 0.24, 0.7); sfx("pop.mp3", T(68) - 0.04, 0.22)
pop("#m6d", T(68) + 0.34, 0.22, 0.7); sfx("pop.mp3", T(68) + 0.34, 0.16)
ft("#srow", {"opacity": 0, "x": -120}, {"opacity": 1, "x": 0, "duration": 0.28, "ease": "power3.out"}, T(69) - 0.06)
sfx("whoosh-snap.mp3", T(69) - 0.06, 0.2)
to("#dm6", {"opacity": 0.45, "duration": 0.25}, T(69))
pop("#sok", T(70) + 0.08, 0.24, 0.3); sfx("first-click.wav", T(70) + 0.08, 0.3)
ft("#lock6", {"opacity": 0, "y": 60, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "power3.out"}, T(72) - 0.06)
ft("#lkn6", {"opacity": 0, "y": 80, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.6)"}, T(74) - 0.1)
sfx("pop.mp3", T(74) - 0.08, 0.34)
to("#srow", {"opacity": 0.45, "duration": 0.25}, T(74))
mark("#mk6a", T(77) - 0.04, 0.34); sfx("pop.mp3", T(77), 0.18)
mark("#mk6b", T(81) - 0.04, 0.3); sfx("pop.mp3", T(81), 0.18)
fade_out("#b6", T(87) + 0.06 - 0.14, 0.12)

# ---------------------------------------------------------------- B7 split: a question it can't answer -> straight to you
s7 = T(87) - 0.04
b7 = ('<div class="dm" id="q7" style="top:262px;width:700px;opacity:0"><div class="dmb" style="flex-direction:row;align-items:center;gap:16px;padding:18px 24px">'
      '<div class="dmav" style="width:60px;height:60px"><div style="line-height:48px;font-size:22px">A</div></div>'
      '<div class="msg in" style="opacity:1;max-width:none">Puteți să-mi brodați numele pe el?</div></div></div>'
      '<div class="rob fsedge" id="rob">' + img("assets/fluent/robot.png") + '<div class="qm" id="qm">?</div></div>'
      '<svg class="arw" viewBox="0 0 480 190"><path id="arp" d="M30 95 Q240 -30 450 95" fill="none" stroke="url(#fsg)" stroke-width="10" '
      'stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560"/><path id="arh" d="M418 64 L456 98 L410 112" fill="none" '
      'stroke="#8828DE" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity="0"/></svg>'
      '<div class="you fsedge" id="you">' + img("assets/fluent/phone.png") + img("assets/logos/whatsapp-icon.svg", "youwa") + '</div>'
      '<div class="ynot" id="ynot" style="left:400px;top:676px;width:620px">' + img("assets/logos/whatsapp-icon.svg")
      + '<div><b>WhatsApp · acum</b><span>Întrebare nouă de la Ana M.</span></div></div>')
clip("b7", s7, 33.74, b7, 8)
pop("#rob", s7 + 0.08, 0.3, 0.6); sfx("whoosh-snap.mp3", s7 + 0.04, 0.2)
ft("#q7", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "back.out(1.6)"}, T(91) - 0.08)
sfx("pop.mp3", T(91) - 0.06, 0.26)
pop("#qm", T(94) - 0.04, 0.26, 0.3); sfx("pop.mp3", T(94) - 0.02, 0.2)
shake("#rob", T(97), 10)
pop("#you", T(99) - 0.2, 0.26, 0.6)
to("#arp", {"strokeDashoffset": 0, "duration": 0.4, "ease": "power2.inOut"}, T(99) - 0.04)
to("#arh", {"opacity": 1, "duration": 0.08}, T(99) + 0.34)
sfx("whoosh-snap.mp3", T(99) - 0.02, 0.24)
punch("#you", T(99) + 0.38, 1.12, 0.1)
ft("#ynot", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "back.out(1.6)"}, T(101) - 0.06)
sfx("pop.mp3", T(101) - 0.04, 0.32)

# ---------------------------------------------------------------- B8 full: Black Friday + holidays -> messages after hours
s8 = 33.68 - 0.04
BAG = ('<svg viewBox="0 0 64 64"><path d="M14 22h36l-3 34H17z" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
       '<path d="M24 26v-8a8 8 0 0 1 16 0v8" fill="none" stroke="url(#fsg)" stroke-width="4" stroke-linecap="round"/></svg>')
GIFT = ('<svg viewBox="0 0 64 64"><rect x="10" y="26" width="44" height="30" rx="5" fill="none" stroke="url(#fsg)" stroke-width="4"/>'
        '<rect x="7" y="18" width="50" height="10" rx="4" fill="none" stroke="url(#fsg)" stroke-width="4"/>'
        '<path d="M32 18v38" stroke="url(#fsg)" stroke-width="4"/><path d="M32 18c-6-10-16-8-14-2s14 2 14 2c6-10 16-8 14-2s-14 2-14 2" '
        'fill="none" stroke="#ff5470" stroke-width="4" stroke-linejoin="round"/></svg>')
piles_html, work_html = "", ""
EVE = [(500, 5), (590, 4), (680, 5), (770, 3), (860, 5)]          # after-hours piles (x centre, height)
pid = 0
for x, h in EVE:
    piles_html += f'<div class="pile" style="left:{x - 33}px">' + "".join(f'<div class="pb" id="pb{pid + j}"></div>' for j in range(h)) + '</div>'
    pid += h
N_PB = pid
work_html = "".join(f'<div class="pile" style="left:{x - 33}px">' + "".join(
    '<div class="pb" style="opacity:1;background:#e7f8ee"></div>' for _ in range(2)) + '</div>' for x in (150, 280))
b8 = (f'<div class="evt bf" id="bf">{BAG}<div class="et">BLACK<br>FRIDAY</div></div>'
      f'<div class="evt xm" id="xm">{GIFT}<div class="et fsg">SĂRBĂTORI</div></div>'
      '<div class="day" id="day">' + img("assets/fluent/building.png", "dico", "left:70px;top:40px")
      + img("assets/fluent/moon.png", "dico", "left:800px;top:40px;opacity:0", "dmoon") + work_html + piles_html
      + '<div class="dbar"><div class="dwork"></div><div class="deve" id="deve"></div></div>'
        '<div class="dtk" style="left:50px">09:00</div><div class="dtk" style="left:454px">17:00</div><div class="dtk" style="left:910px">24:00</div></div>')
clip("b8", s8, 39.84, b8, 9)
ft("#bf", {"opacity": 0, "y": -60, "rotation": -4}, {"opacity": 1, "y": 0, "rotation": 0, "duration": 0.3, "ease": "back.out(1.7)"}, T(105) - 0.1)
sfx("pop.mp3", T(105) - 0.08, 0.3)
ft("#xm", {"opacity": 0, "y": -60, "rotation": 4}, {"opacity": 1, "y": 0, "rotation": 0, "duration": 0.3, "ease": "back.out(1.7)"}, T(108) - 0.08)
sfx("pop.mp3", T(108) - 0.06, 0.3)
enter("#day", T(109) - 0.06, 80, 0.3); sfx("whoosh-snap.mp3", T(109) - 0.06, 0.2)
to("#bf", {"scale": 0.9, "opacity": 0.6, "duration": 0.3}, T(109)); to("#xm", {"scale": 0.9, "opacity": 0.6, "duration": 0.3}, T(109))
t_pb = T(116) - 0.1
for j in range(N_PB):
    tj = t_pb + j * 0.045
    ft(f"#pb{j}", {"opacity": 0, "y": -40, "scale": 0.6}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.16, "ease": "back.out(2)"}, tj)
    if j % 3 == 0: sfx("caption-mouse-down.wav", tj, 0.1)
t_red = T(119) - 0.04
to("#deve", {"backgroundColor": "rgba(255,84,112,0.55)", "duration": 0.2}, t_red)
to(".pb[id]", {"backgroundColor": "#ffe1e7", "boxShadow": "inset 0 0 0 2px rgba(255,84,112,0.5)", "duration": 0.2}, t_red)
pop("#dmoon", t_red, 0.3, 0.3); sfx("thud.wav", t_red + 0.02, 0.3)
shake("#day", t_red + 0.05, 8)

# ---------------------------------------------------------------- B10 split CTA: Instagram comments MESAJ + DM
s10 = 43.60 - 0.04
t_kw, t_post, t_dm = T(134) - 0.06, T(136) + 0.18, T(141) - 0.12
skel = "".join(f'<div class="igc"><div class="iga"></div><div><div class="skl" style="width:{w1}px"></div>'
               f'<div class="skl s" style="width:{w2}px"></div></div></div>' for w1, w2 in [(420, 300), (520, 220)])
b10 = ('<div class="dmnot" id="dmnot">' + img("assets/logos/instagram-icon.svg")
       + '<div class="dmnt"><div class="dmt1"><b>flowstoneagy</b><span>acum</span></div>'
         '<div class="dmt3">Salut! 👋 Spune-mi ce vinzi și îți arăt ce parte din conversații se poate automatiza.</div></div></div>'
       '<div class="ig" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>'
       '<div class="igc mine" id="mine"><div class="iga">' + img("assets/fluent/person.png", "igme") + '</div>'
       '<div><div class="igu">tu <span>acum</span></div><div class="igtx kw">MESAJ</div></div><div class="igheart">♡</div></div>'
       + skel + '<div class="iginput"><div class="iga">' + img("assets/fluent/person.png", "igme") + '</div>'
       '<div class="igfield"><span class="igph" id="igph">Adaugă un comentariu…</span><span class="igtyped kw" id="igtyped"></span></div>'
       '<div class="igpost" id="igpost">Postează</div></div></div>')
clip("b10", s10, TOTAL, b10, 10)
ft("#ig", {"opacity": 0, "y": 160}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "power3.out"}, s10 + 0.02)
sfx("whoosh-snap.mp3", s10 + 0.02, 0.24)
st("#igph", {"opacity": 0}, t_kw)
typewrite("#igtyped", "MESAJ", t_kw, 0.3)
for k in range(5): sfx("caption-mouse-down.wav", t_kw + k * 0.06, 0.16)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_kw + 0.3)
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.38)
st("#igtyped", {"opacity": 0}, t_post + 0.12); st("#igph", {"opacity": 1}, t_post + 0.12)
ft("#mine", {"opacity": 0, "height": 0, "y": -20}, {"opacity": 1, "height": 120, "y": 0, "duration": 0.3, "ease": "back.out(1.6)"}, t_post + 0.12)
sfx("pop.mp3", t_post + 0.14, 0.34)
ft("#dmnot", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "power3.out"}, t_dm)
sfx("pop.mp3", t_dm + 0.02, 0.34)
to("#dmnot", {"opacity": 0, "y": 120, "duration": 0.24, "ease": "power2.in"}, T(149) - 0.2)
punch("#mine .kw", T(149) + 0.1, 1.12, 0.14)
punch("#mine .kw", T(153), 1.12, 0.14)

# ---------------------------------------------------------------- background (white plate, decorative layer)
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 90) % 1820}px;'
                f'width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{260 + k * 520}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:140,y:220,scale:1.15,duration:6,yoyo:true,repeat:8,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:8},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{140 + (k % 4) * 60},duration:{dur},ease:"none",repeat:{int(55 / dur) + 1}}},0);')
    bg.append(f'tl.fromTo("#pt{k}",{{opacity:0.08}},{{opacity:0.45,duration:{dur / 2},yoyo:true,repeat:{int(110 / dur) + 1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:9}},{k * 1.5});')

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
