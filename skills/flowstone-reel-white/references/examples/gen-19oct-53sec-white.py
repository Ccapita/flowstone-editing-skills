#!/usr/bin/env python3
"""„53 de secunde” (FlowStone, 19 oct, CTA BOT). HyperFrames cards, 1080x1920, white popout reel with a navy hook.

Hook 0 - 8.62: only the navy plate here (the words on the wall are drawn by ../hook_wall.py in compose).
Modes (the compositor puts the video on top): Full = cards fill the screen (zone y 240-1260, caption lane ~1345 clear)
· Split = cards in y 240-780, video frame below · Face = video full screen.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme_white import FS_CSS, SVG_DEFS, GRAD, CYAN, BLUE, VIOLET, RED

WS = json.load(open(sys.argv[1]))["words"]
EXPECT = {8: "3", 9: "zile,", 15: "3", 17: "dar", 21: "53", 23: "secunde", 26: "absolut", 28: "Am", 35: "vener", 38: "6,",
          39: "iar", 43: "AI", 44: "citește", 45: "cererea", 47: "vede", 49: "este", 51: "client", 52: "serios", 54: "nu.",
          55: "O", 58: "CRM", 60: "tot", 63: "scris", 65: "respectivă,", 66: "iar", 68: "53", 73: "oferta", 75: "mail",
          77: "numele", 80: "toate", 81: "detailele", 82: "și", 84: "propune", 87: "oră", 89: "apel", 91: "calendarul",
          93: "Întrebarea", 98: "câte", 108: "niciun", 110: "Dacă", 113: "asemenea", 114: "sistem", 116: "firma",
          118: "scrie", 119: "bot", 121: "comentarii", 124: "te", 126: "contacta."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)
CUT = 35.333
TOTAL = 36.03                     # +0.7 s hold on the CTA
HOOK_END = 8.62

MODES = [("face", 0.0, HOOK_END), ("split", HOOK_END, 11.15), ("full", 11.15, 22.07), ("split", 22.07, 25.37),
         ("face", 25.37, 30.02), ("full", 30.02, TOTAL)]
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
def shake(sel, t, amp=12):
    ft(sel, {"x": 0}, {"keyframes": [{"x": -amp, "duration": 0.035}, {"x": amp - 3, "duration": 0.035},
                                      {"x": -amp // 2, "duration": 0.035}, {"x": 0, "duration": 0.035}]}, t, ir=False)
def pop(sel, t, dur=0.3, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.16): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def mark(sel, t, dur=0.26): ft(f"{sel} i", {"scaleX": 0}, {"scaleX": 1, "duration": dur, "ease": "power2.out"}, t)
def enter(sel, t, dy=50, dur=0.28):
    ft(sel, {"opacity": 0, "y": dy}, {"opacity": 1, "y": 0, "duration": dur, "ease": "power3.out"}, t)
def img(src, cls="", style="", id_=""):
    return f'<img src="{src}" class="{cls}" style="{style}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}/>'
E_ = html.escape
CHECK = "✓"

# ---------------------------------------------------------------- B1 hook plate (navy), the wall text is in compose
clip("b1", 0.0, HOOK_END + 0.05, '<div class="hkbg"><div class="hkgrid" id="hkgrid"></div></div>', 2)
ft("#hkgrid", {"y": 0}, {"y": 110, "duration": HOOK_END, "ease": "none"}, 0.0)
sfx("whoosh-snap.mp3", 0.0, 0.22)                                   # the 3 falls in on frame 1
sfx("thud.wav", T(8) - 0.02, 0.42)                                  # 3 lands
for k in range(4): sfx("caption-mouse-down.wav", T(9) + 0.05 + k * 0.07, 0.16)   # ZILE locks letter by letter
sfx("whoosh-snap.mp3", T(10) - 0.04, 0.2)                           # „iar” - 3 ZILE moves up
sfx("pop.mp3", T(11) + 0.1, 0.26)                                    # strike
sfx("thud.wav", T(15) - 0.02, 0.38)                                  # 3 MINUTE slams
sfx("whoosh-snap.mp3", T(17) - 0.06, 0.24)                           # „dar”: both lines fly off, stopwatch in
t_run, t_stop = T(19) + 0.02, T(23) + 0.02
for k in range(12): sfx("caption-mouse-down.wav", t_run + (t_stop - t_run) * (k / 12) ** 0.8, 0.12)
sfx("first-click.wav", t_stop, 0.45); sfx("thud.wav", t_stop, 0.3)

# ---------------------------------------------------------------- timer pill: runs from „Trimite” (6) to „53” (mail beat)
t_send, t_53 = T(38), T(68)
clip("tp", t_send - 0.05, T(66) + 0.05, '<div class="tpill" id="tpill"><span class="dot"></span><span id="tpv">00:00</span></div>', 12)
pop("#tpill", t_send + 0.1, 0.26, 0.6)
js.append("(function(){const o={n:0};const el=document.querySelector('#tpv');"
          "tl.to(o,{n:53,duration:%.3f,ease:'none',onUpdate:()=>{const v=Math.floor(o.n);el.textContent='00:'+String(v).padStart(2,'0')}},%.3f);})();"
          % (t_53 - (t_send + 0.1), t_send + 0.1))
to("#tpill", {"y": 140, "scale": 1.6, "opacity": 0, "duration": 0.22, "ease": "power2.in"}, T(66) - 0.18)

# ---------------------------------------------------------------- B2 split: stoneflow.ro form (Am cerut ... la ora 6)
s2, e2 = HOOK_END - 0.02, 11.20
MSG = "Bună! Vreau un site de prezentare pentru florăria mea. Buget 500 EUR, în 2 săptămâni."
b2 = ('<div class="wcard brw" id="brw"><div class="brbar"><i></i><i></i><i></i><div class="brurl">🔒 <b>stoneflow.ro</b>/contact</div></div>'
      '<div class="sform"><div class="sfhead"><div class="sft">Cere o ofertă</div><div class="sfclock" id="sfclock">vin. 18:00</div></div>'
      '<div class="sfrow"><div class="sffield"><div class="sfl">NUME</div><div class="sfi"><span id="fn"></span></div></div>'
      '<div class="sffield"><div class="sfl">EMAIL</div><div class="sfi"><span id="fe"></span></div></div></div>'
      '<div class="sfmsg" id="sfmsg"><span id="fm"></span></div>'
      '<div class="sfbtn" id="sfbtn"><span>Trimite cererea →</span><span id="sfb2">✓ Trimis</span></div></div></div>')
clip("b2", s2, e2, b2, 3)
ft("#brw", {"opacity": 0, "y": -60, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, s2 + 0.04)
sfx("whoosh-snap.mp3", s2 + 0.04, 0.22)
typewrite("#fn", "Andrei Popescu", T(29), 0.3)
typewrite("#fe", "andrei.popescu@gmail.com", T(31), 0.36)
for k in range(5): sfx("caption-mouse-down.wav", T(29) + k * 0.08, 0.08)
typewrite("#fm", MSG, T(33) - 0.05, T(37) - T(33) - 0.05)
for k in range(7): sfx("caption-mouse-down.wav", T(33) + k * 0.14, 0.07)
pop("#sfclock", T(35) - 0.06, 0.28, 0.5); sfx("pop.mp3", T(35) - 0.04, 0.26)
punch("#sfbtn", t_send - 0.04, 0.92, 0.07); sfx("first-click.wav", t_send - 0.04, 0.42)
st("#sfb2", {"opacity": 1}, t_send + 0.06)
to("#brw", {"opacity": 0, "y": -40, "duration": 0.16, "ease": "power2.in"}, e2 - 0.18)

# ---------------------------------------------------------------- B3 full: the AI agent reads the request, serious or not
s3, e3 = 11.15, T(55) - 0.02
req = (MSG.replace("site de prezentare", '<span class="mk" id="mr1"><i></i>site de prezentare</span>')
          .replace("500 EUR", '<span class="mk" id="mr2"><i></i>500 EUR</span>')
          .replace("în 2 săptămâni", '<span class="mk" id="mr3"><i></i>în 2 săptămâni</span>'))
b3 = ('<div class="wcard aihd" id="aihd"><div class="aiico">' + img("assets/fluent/robot.png") + '</div>'
      '<div class="ain">Agent AI</div><div class="ais" id="ais"><i></i><span id="aist">citește cererea…</span></div></div>'
      '<div class="wcard req fsedge" id="req"><div class="reqw"><div class="rav">A</div><div><b>Andrei Popescu</b> · formular stoneflow.ro · vin. 18:00</div></div>'
      '<div class="reqm" id="reqm">' + req + '<div class="scan" id="scan"></div></div></div>'
      '<div class="verd abs"><div class="vp ok" id="vok"><div class="vi" id="voki">✓</div><span>Client serios</span></div>'
      '<div class="vp no" id="vno"><div class="vi">✕</div><span class="vt">Nu e serios</span></div></div>')
clip("b3", s3 - 0.02, e3, b3, 4)
ft("#aihd", {"opacity": 0, "y": -50}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "power3.out"}, s3)
ft("#req", {"opacity": 0, "y": 120, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, s3 + 0.08)
sfx("whoosh-snap.mp3", s3, 0.22)
pop("#aihd .aiico", T(43) - 0.06, 0.26, 0.5); sfx("pop.mp3", T(43) - 0.04, 0.24)
ft("#ais i", {"opacity": 1}, {"opacity": 0.2, "duration": 0.22, "yoyo": True, "repeat": 9, "ease": "sine.inOut"}, T(44), ir=False)
ft("#scan", {"opacity": 0, "y": 0}, {"opacity": 1, "y": 240, "duration": T(47) - T(44), "ease": "none"}, T(44))
to("#scan", {"opacity": 0, "duration": 0.15}, T(47))
for k, w in [(1, 45), (2, 47), (3, 49)]:
    mark(f"#mr{k}", T(w) - 0.02); sfx("pop.mp3", T(w), 0.22)
pop("#vok", T(48) - 0.04, 0.26, 0.7); pop("#vno", T(48) + 0.06, 0.26, 0.7); sfx("whoosh-snap.mp3", T(48) - 0.04, 0.18)
to("#vok", {"boxShadow": "0 18px 44px rgba(41,196,107,0.28),0 0 0 5px #29c46b", "duration": 0.15}, T(52) - 0.04)
to("#voki", {"backgroundColor": "#29c46b", "duration": 0.12}, T(52) - 0.04)
punch("#vok", T(52) - 0.04, 1.08, 0.1); sfx("first-click.wav", T(52) - 0.04, 0.38)
st("#aist", {"textContent": "client serios ✓"}, T(52)); to("#ais", {"color": "#1f9d57", "duration": 0.1}, T(52))
to("#vno", {"opacity": 0.35, "scale": 0.94, "duration": 0.2}, T(54) - 0.04)
fade_out("#b3 .wcard", e3 - 0.16, 0.14); fade_out("#b3 .verd", e3 - 0.16, 0.14)

# ---------------------------------------------------------------- B4 full: CRM, the lead with everything the person wrote
s4, e4 = T(55) - 0.04, T(66) - 0.06
skel = "".join(f'<div class="crow"><div class="ca"></div><div class="sk" style="width:{a}px"></div><div class="sk" style="width:{b}px;margin-left:30px"></div></div>'
               for a, b in [(230, 160), (190, 210)])
FIELDS = [("NUME", "Andrei Popescu"), ("EMAIL", "andrei.popescu@gmail.com"), ("SERVICIU", "Site de prezentare"),
          ("BUGET", "500 EUR"), ("TERMEN", "2 săptămâni"), ("MESAJ", "„Vreau un site de prezentare pentru florăria mea.”")]
det = "".join(f'<div class="k">{k}</div><div class="v{" msgv" if k == "MESAJ" else ""}" id="cv{i}">{E_(v)}</div>' for i, (k, v) in enumerate(FIELDS))
b4 = ('<div class="wcard crm" id="crm"><div class="crmh"><div class="lg">C</div><div class="crmt">CRM · Lead-uri</div><div class="crmc" id="crmc">2 lead-uri</div></div>'
      '<div class="crow new" id="cnew"><div class="ca">A</div><b>Andrei Popescu</b><span style="color:#6b7385">· site de prezentare</span>'
      '<div class="st" id="cst">Nou</div></div>' + skel
      + '<div class="cdet" id="cdet">' + det + '<div class="k">STATUS</div><div class="v" id="cvq"><span class="qchip">✓ Calificat de AI</span></div></div></div>')
clip("b4", s4, e4, b4, 5)
ft("#crm", {"opacity": 0, "y": 100, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s4 + 0.02)
sfx("whoosh-snap.mp3", s4 + 0.02, 0.22)
ft("#cnew", {"opacity": 0, "height": 0}, {"opacity": 1, "height": 110, "duration": 0.32, "ease": "back.out(1.6)"}, T(58) - 0.1)
st("#crmc", {"textContent": "3 lead-uri"}, T(58) - 0.05)
sfx("pop.mp3", T(58) - 0.08, 0.32)
ft("#cdet", {"opacity": 0}, {"opacity": 1, "duration": 0.2}, T(59) - 0.06)
for i in range(len(FIELDS)):
    ti = T(60) + i * (T(65) - T(60)) / len(FIELDS)
    ft(f"#cv{i}", {"opacity": 0, "x": -24}, {"opacity": 1, "x": 0, "duration": 0.2, "ease": "power2.out"}, ti)
    sfx("caption-mouse-down.wav", ti, 0.14)
pop("#cvq", T(65), 0.28, 0.6); sfx("first-click.wav", T(65), 0.32)
st("#cst", {"textContent": "Calificat"}, T(65))
fade_out("#crm", e4 - 0.16, 0.14)

# ---------------------------------------------------------------- B5 full: 00:53 + the offer in his inbox
s5, e5 = T(66) - 0.08, 22.10
b5 = ('<div class="big53 abs" id="big53"><span class="fsg" id="b53">00:53</span></div><div class="bar53 abs" id="bar53"><i id="bar53i"></i></div>'
      '<div class="gnot abs" id="gnot">' + img("assets/logos/gmail.svg")
      + '<div><div class="gnt1"><b>Gmail</b><span>acum</span></div><div class="gnt2">FlowStone Agency · Oferta ta, Andrei</div></div></div>'
      '<div class="wcard mail fsedge" id="mail"><div class="msub">Oferta pentru site-ul florăriei tale</div>'
      '<div class="mfrom">' + img("assets/logos/flowstone.png")
      + '<div><div class="mfn">FlowStone Agency <small>&lt;contact@stoneflow.ro&gt;</small></div><div class="mto">către Andrei Popescu</div></div>'
        '<div class="mtime">vin. 18:00</div></div>'
        '<div class="mb"><div class="ml" id="ml1">Salut, <span class="mk" id="mkn"><i></i>Andrei</span>! Mulțumim pentru cerere.</div>'
        '<div class="mli" id="mli1"><span class="ck">✓</span><span>Site de prezentare pentru florărie</span></div>'
        '<div class="mli" id="mli2"><span class="ck">✓</span><span>Gata în 2 săptămâni, cum ai cerut</span></div>'
        '<div class="mli" id="mli3"><span class="ck">✓</span><span>Ce include și cum lucrăm, pe pași</span></div>'
        '<div class="pdf" id="pdf"><span class="pi">PDF</span>Oferta-Andrei-Popescu.pdf</div></div></div>')
clip("b5", s5, e5, b5, 6)
ft("#big53", {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2)"}, t_53 - 0.12)
ft("#bar53", {"opacity": 0}, {"opacity": 1, "duration": 0.16}, t_53 - 0.1)
ft("#bar53i", {"scaleX": 0}, {"scaleX": 1, "duration": 0.4, "ease": "power2.out"}, t_53 - 0.1)
punch("#big53", t_53 + 0.2, 1.06, 0.1)
sfx("thud.wav", t_53 - 0.06, 0.38); sfx("first-click.wav", t_53 + 0.2, 0.3)
t_not = T(73) - 0.1
to("#big53", {"y": -150, "scale": 0.42, "opacity": 0, "duration": 0.3, "ease": "power3.inOut"}, t_not - 0.05)
to("#bar53", {"opacity": 0, "duration": 0.14}, t_not - 0.05)
ft("#gnot", {"opacity": 0, "y": -200}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, t_not)
sfx("pop.mp3", t_not + 0.02, 0.34)
ft("#mail", {"opacity": 0, "y": 140, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, T(75) - 0.08)
sfx("whoosh-snap.mp3", T(75) - 0.08, 0.2)
to("#gnot", {"opacity": 0, "y": -60, "duration": 0.2}, T(75) + 0.25)
ft("#ml1", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0, "duration": 0.2}, T(76) - 0.04)
mark("#mkn", T(77)); sfx("pop.mp3", T(77) + 0.02, 0.26)
for k, w in [(1, 79), (2, 80), (3, 81)]:
    tk = T(w) - 0.04 if k < 3 else T(81) + 0.2
    ft(f"#mli{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.22, "ease": "back.out(1.6)"}, tk)
    sfx("caption-mouse-down.wav", tk, 0.18)
pop("#pdf", T(81) + 0.45, 0.28, 0.7); sfx("pop.mp3", T(81) + 0.47, 0.3)
fade_out("#mail", e5 - 0.16, 0.14)

# ---------------------------------------------------------------- B6 split: an hour for the call, from my calendar
s6, e6 = 22.05, 25.40
SL = [("10:00", False), ("11:30", True), ("14:00", False), ("16:30", True)]
slots = "".join(f'<div class="slot{" busy" if b else ""}" id="sl{k}"><div class="sbg"></div><span class="stx">{h}</span></div>' for k, (h, b) in enumerate(SL))
b6 = ('<div class="wcard cal fsedge" id="cal"><div class="calh">' + img("assets/logos/flowstone.png")
      + '<div><div class="calt">Apel cu Codrin · 30 min</div><div class="cals">Calendarul FlowStone</div></div></div>'
        '<div class="cald">Luni, 19 octombrie</div><div class="slots">' + slots + '</div>'
        '<div class="calok" id="calok">✓ Invitație trimisă lui Andrei</div></div>')
clip("b6", s6, e6, b6, 7)
ft("#cal", {"opacity": 0, "y": -60, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s6 + 0.04)
sfx("whoosh-snap.mp3", s6 + 0.04, 0.22)
for k in range(4):
    pop(f"#sl{k}", T(84) + k * 0.07, 0.24, 0.6)
    if k % 2 == 0: sfx("pop.mp3", T(84) + k * 0.07, 0.18)
to("#sl0 .sbg", {"opacity": 1, "duration": 0.14}, T(87) - 0.04)
to("#sl0 .stx", {"color": "#fff", "duration": 0.14}, T(87) - 0.04)
punch("#sl0", T(87) - 0.04, 1.1, 0.1); sfx("first-click.wav", T(87) - 0.04, 0.4)
ft("#calok", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "back.out(1.7)"}, T(91) - 0.06)
sfx("pop.mp3", T(91) - 0.04, 0.3)
fade_out("#cal", e6 - 0.16, 0.14)

# ---------------------------------------------------------------- B8 full CTA: the system -> comment BOT -> DM
s8 = 30.02
NODES = [("assets/fluent/globe.png", "Formular"), ("assets/fluent/robot.png", "Agent AI"), (None, "CRM"),
         ("assets/logos/gmail.svg", "Ofertă"), ("assets/fluent/phone.png", "Apel")]
nodes = ""
for k, (ic, lb) in enumerate(NODES):
    inner = img(ic) if ic else '<span class="ftx fsg">CRM</span>'
    nodes += f'<div class="fn" id="fn{k}"><div class="fnb">{inner}</div><div class="fnl">{lb}</div></div>'
lines = "".join(f'<div class="fln" id="fl{k}" style="left:{164 + k * 197.5}px"></div>' for k in range(4))
skel = "".join(f'<div class="igc"><div class="iga"></div><div><div class="skl" style="width:{w1}px"></div>'
               f'<div class="skl s" style="width:{w2}px"></div></div></div>' for w1, w2 in [(420, 300), (520, 220), (360, 260)])
t_kw, t_post, t_dm = T(119) - 0.08, T(121) + 0.25, T(124) - 0.1
b8 = ('<div class="flow abs" id="flow">' + lines + nodes + '</div>'
      '<div class="ig abs" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>'
      '<div class="igc mine" id="mine"><div class="iga">' + img("assets/fluent/person.png", "igme") + '</div>'
      '<div><div class="igu">tu <span>acum</span></div><div class="igtx fsg">BOT</div></div><div class="igheart">♡</div></div>'
      + skel + '<div class="iginput"><div class="iga">' + img("assets/fluent/person.png", "igme") + '</div>'
      '<div class="igfield"><span class="igph" id="igph">Adaugă un comentariu…</span><span class="igtyped fsg" id="igtyped"></span></div>'
      '<div class="igpost" id="igpost">Postează</div></div></div>'
      '<div class="dmnot abs" id="dmnot">' + img("assets/logos/instagram-icon.svg")
      + '<div class="dmnt"><div class="dmt1"><b>flowstoneagy</b><span>acum</span></div>'
        '<div class="dmt3">Salut! 👋 Îți arăt cum ar arăta sistemul pe firma ta.</div></div></div>')
clip("b8", s8, TOTAL, b8, 8)
for k in range(5):
    tk = s8 + 0.06 + k * 0.12                                   # from the first frame of the CTA (v1 had 0.4 s of empty card)
    ft(f"#fn{k}", {"opacity": 0, "y": 40, "scale": 0.7}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "back.out(1.8)"}, tk)
    if k < 4: ft(f"#fl{k}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.14}, tk + 0.12)
    sfx("pop.mp3", tk, 0.18)
for k in range(5): punch(f"#fn{k} .fnb", T(116) + k * 0.06, 1.1, 0.07)
to("#flow", {"y": -60, "scale": 0.82, "opacity": 0.0, "duration": 0.24, "ease": "power2.in"}, T(118) - 0.2)
ft("#ig", {"opacity": 0, "y": 200}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "power3.out"}, T(118) - 0.16)
sfx("whoosh-snap.mp3", T(118) - 0.16, 0.26)
st("#igph", {"opacity": 0}, t_kw)
typewrite("#igtyped", "BOT", t_kw, 0.22)
for k in range(3): sfx("caption-mouse-down.wav", t_kw + k * 0.07, 0.2)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_kw + 0.22)
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.42)
st("#igtyped", {"opacity": 0}, t_post + 0.1); st("#igph", {"opacity": 1}, t_post + 0.1)
ft("#mine", {"opacity": 0, "height": 0, "y": -20}, {"opacity": 1, "height": 170, "y": 0, "duration": 0.32, "ease": "back.out(1.6)"}, t_post + 0.1)
sfx("pop.mp3", t_post + 0.12, 0.36)
ft("#dmnot", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "power3.out"}, t_dm)
sfx("pop.mp3", t_dm + 0.02, 0.36)
punch("#mine .igtx", E(126) + 0.05, 1.14, 0.16)
punch("#mine .igtx", CUT + 0.25, 1.1, 0.14)

# ---------------------------------------------------------------- background (white plate, decorative layer)
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 90) % 1820}px;'
                f'width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{260 + k * 520}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:140,y:220,scale:1.15,duration:6,yoyo:true,repeat:6,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:6},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{140 + (k % 4) * 60},duration:{dur},ease:"none",repeat:{int(40 / dur) + 1}}},0);')
    bg.append(f'tl.fromTo("#pt{k}",{{opacity:0.08}},{{opacity:0.45,duration:{dur / 2},yoyo:true,repeat:{int(80 / dur) + 1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:7}},{k * 1.5});')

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
