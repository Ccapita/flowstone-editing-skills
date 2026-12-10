#!/usr/bin/env python3
"""„Oferta cerută vineri la 18:00” (FlowStone, popout pe fond închis, CTA OFERTA). HyperFrames cards, 1080x1920 navy plate.

Modes (the compositor puts the video on top): Full = cards fill the screen (main zone y 250-1260, caption lane
y 1290-1400 stays clear) · Split = cards in y 250-780, video frame below · Face = video full screen.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/tF/transcripts/cutF.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme import FS_CSS, SVG_DEFS, GRAD, CYAN, BLUE, VIOLET, RED

d = json.load(open(sys.argv[1]))
WS = [w for w in d["words"] if w.get("type") != "spacing" and w.get("start") is not None]
EXPECT = {2: "ofertă", 9: "marți?", 10: "Eu", 12: "completat", 15: "ora", 17: "formularul", 25: "normal.", 26: "Am",
          29: "site", 34: "florărie,", 36: "oferta", 42: "58", 44: "secunde", 45: "și", 49: "nimeni.", 50: "Un",
          51: "sistem", 53: "citește", 55: "vrea", 58: "bugetare", 61: "urgent", 63: "Îi", 68: "cu", 69: "numele",
          72: "preț", 76: "link", 78: "programare.", 79: "Iar", 83: "WhatsApp", 84: "clientul", 86: "calificat.",
          87: "Luni", 93: "concureța", 94: "abia", 95: "răspunde.", 96: "Câte", 105: "Dacă", 111: "scrie",
          115: "comentarii", 120: "contacta."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)
TOTAL = 38.76

# mode windows (cut timeline), shared with the compositor
MODES = [("full", 0.0, T(10)), ("split", T(10), T(26)), ("full", T(26), T(45)), ("face", T(45), T(50)),
         ("full", T(50), T(79)), ("split", T(79), T(96)), ("face", T(96), T(105)), ("full", T(105), TOTAL)]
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
    """Type text into an element with textContent (safe for any characters)."""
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
def pop(sel, t, dur=0.32, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.18): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def mark(sel, t, dur=0.26): ft(f"{sel} i", {"scaleX": 0}, {"scaleX": 1, "duration": dur, "ease": "power2.out"}, t)
def img(src, cls="", style="", id_=""):
    return f'<img src="{src}" class="{cls}" style="{style}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}/>'
E_ = html.escape
GREEN = "#29c46b"
CLOCK = ('<svg viewBox="0 0 24 24" width="26" height="26" style="vertical-align:-4px;margin-right:8px"><circle cx="12" cy="12" r="10" '
         'fill="none" stroke="#5ED3E6" stroke-width="2.4"/><path d="M12 6v6l4 2" fill="none" stroke="#5ED3E6" stroke-width="2.4" stroke-linecap="round"/></svg>')
WEBHOOK_SVG = ('<svg viewBox="0 0 64 64" width="62" height="62"><g fill="none" stroke="#ff6d5a" stroke-width="6" stroke-linecap="round">'
               '<circle cx="32" cy="16" r="9"/><circle cx="14" cy="46" r="9"/><circle cx="50" cy="46" r="9"/>'
               '<path d="M27 24 L19 38"/><path d="M23 46 H41"/><path d="M37 24 L45 38"/></g></svg>')
MSG = "Bună! Vreau un site de prezentare pentru o florărie. Buget 500 EUR. E urgent, în 2 săptămâni."

# ---------------------------------------------------------------- B1 hook: VINERI 18:00 -> MARTI (0 - 2.78)
DAYS = ["VINERI", "SÂMBĂTĂ", "DUMINICĂ", "LUNI", "MARȚI"]
t_flip = [T(5) - 0.04, T(7) + 0.04, T(8) - 0.1, T(9) - 0.16]          # Sâmbătă, Duminică, Luni, Marți
TIMES = ["18:00", "09:40", "13:15", "16:50", "11:30"]
days = "".join(f'<div class="dw{" on" if k == 0 else ""}" id="dw{k}">{w}</div>' for k, w in enumerate(DAYS))
digs = (''.join(f'<div class="flap"><div class="fch" id="tg{k}">{TIMES[0].replace(":", "")[k]}</div><div class="fmid"></div></div>'
                + ('<div class="tcol" id="tcol">:</div>' if k == 1 else '') for k in range(4)))
b1 = ('<div class="hk" id="hk"><div class="dayf fsedge" id="dayf">' + days + '<div class="fmid"></div></div>'
      '<div class="stamp" id="stamp"></div>'
      '<div class="tmrow" id="tmrow">' + digs + '</div></div>'
      '<div class="mrow card fsedge abs" id="mrow"><div class="mdot" id="mdot"></div><div class="mav">A</div>'
      '<div class="mtx"><div class="mt1">Andrei Popescu</div><div class="mt2">Cerere ofertă: site de prezentare</div></div>'
      '<div class="mtime">vin. 18:00</div></div>')
e1 = T(10) + 0.08
clip("b1", 0.0, e1, b1, 2)
ft("#hk", {"scale": 1.08}, {"scale": 1, "duration": T(9) - 0.1, "ease": "power1.out"}, 0.0)     # moving from frame 1
ft("#tcol", {"opacity": 1}, {"opacity": 0.25, "duration": 0.22, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, 0.12, ir=False)
ft("#mrow", {"opacity": 0, "y": -60, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.7)"}, T(2) - 0.02)
sfx("pop.mp3", T(2) - 0.02, 0.3)
ft("#mdot", {"scale": 1}, {"scale": 1.45, "duration": 0.25, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, T(2) + 0.3, ir=False)
pairs = []
for k, tk in enumerate(t_flip, start=1):
    to(f"#dw{k - 1}", {"rotationX": 90, "opacity": 0, "duration": 0.09, "ease": "power2.in"}, tk)
    ft(f"#dw{k}", {"opacity": 0, "rotationX": -90}, {"opacity": 1, "rotationX": 0, "duration": 0.13, "ease": "power2.out"}, tk + 0.08)
    for g in range(4):
        ft(f"#tg{g}", {"rotationX": -90}, {"rotationX": 0, "duration": 0.12, "ease": "power2.out"}, tk + 0.08 + g * 0.015, ir=False)
        pairs.append([round(tk + 0.08, 3), f"#tg{g}", TIMES[k].replace(":", "")[g]])
    sfx("caption-mouse-down.wav", tk, 0.22)
    sfx("caption-mouse-down.wav", tk + 0.08, 0.14)
steps_text(pairs, 0.0, e1)
t_st = t_flip[-1] + 0.1
ft("#stamp", {"opacity": 0, "scale": 1.6, "rotation": -9}, {"opacity": 1, "scale": 1, "rotation": -3, "duration": 0.14, "ease": "power4.in"}, t_st)
to("#dw4", {"color": RED, "duration": 0.08}, t_st + 0.12)
shake("#hk", t_st + 0.14, 16)
sfx("thud.wav", t_st + 0.12, 0.45)
to("#tmrow", {"opacity": 0.35, "duration": 0.2}, t_st + 0.14)
fade_out("#b1", e1 - 0.14, 0.12)

# ---------------------------------------------------------------- B2+B3 form: fill (split) -> zoom + markers (full)
s2, e2 = T(10) - 0.04, T(36) + 0.02
msg_mk = MSG.replace("site de prezentare", '<span class="mk" id="mf1"><i></i>site de prezentare</span>') \
            .replace("florărie", '<span class="mk" id="mf2"><i></i>florărie</span>')
b2 = ('<div class="fw" id="fw"><div class="sform" id="sform">'
      '<div class="sfhead fd"><div class="sfsteps"><i>1</i><b></b><i>2</i><b></b><i>3</i></div>'
      f'<div class="sfclock" id="sfclock">{CLOCK}vin. 18:00</div></div>'
      '<div class="sft fd">Spune-ne mai multe</div>'
      '<div class="sfrow fd"><div class="sffield"><div class="sfl">NUME</div><div class="sfi"><span id="fn"></span></div></div>'
      '<div class="sffield"><div class="sfl">EMAIL</div><div class="sfi"><span id="fe"></span></div></div></div>'
      '<div class="sfchips fd"><div class="sfchip" id="chip1">🌐 Dezvoltare Web</div><div class="sfchip">⚡ Automatizări</div></div>'
      '<div class="sfmsgw"><div class="sfl fd">MESAJUL TĂU</div><div class="sfmsg" id="sfmsg">'
      '<div class="layer" id="msgT"></div><div class="layer" id="msgM">' + msg_mk + '</div></div></div>'
      '<div class="sfbtn fd" id="sfbtn"><span>Trimite Mesajul →</span><span id="sfb2">✓ Trimis</span></div>'
      '</div></div>')
clip("b2", s2, e2, b2, 3)
st("#fw", {"scale": 0.84}, 0)
ft("#fw", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s2 + 0.04)
sfx("whoosh-snap.mp3", s2 + 0.04, 0.22)
typewrite("#fn", "Andrei Popescu", T(11), 0.36)
typewrite("#fe", "andrei.popescu@gmail.com", T(12) + 0.2, 0.42)
for k in range(5): sfx("caption-mouse-down.wav", T(11) + k * 0.09, 0.08)
pop("#sfclock", T(15) - 0.04, 0.3, 0.5)
sfx("pop.mp3", T(15) - 0.04, 0.22)
to("#chip1", {"borderColor": "rgba(94,211,230,0.7)", "backgroundColor": "rgba(94,211,230,0.14)", "color": "#5ED3E6", "duration": 0.12}, T(17))
punch("#chip1", T(17), 1.1)
sfx("first-click.wav", T(17), 0.22)
t_msg = T(17) + 0.45
typewrite("#msgT", MSG, t_msg, T(25) - 0.12 - t_msg)
for k in range(8): sfx("caption-mouse-down.wav", t_msg + k * 0.16, 0.07)
st("#msgT", {"opacity": 0}, T(25) - 0.1); st("#msgM", {"opacity": 1}, T(25) - 0.1)
punch("#sfbtn", T(25), 0.92, 0.07)
st("#sfb2", {"opacity": 1}, T(25) + 0.08)
sfx("first-click.wav", T(25), 0.4)
# full: the form grows into the whole screen, the rest dims, markers on the request
t_full = T(26)
to("#fw", {"scale": 1.15, "y": -50, "duration": 0.42, "ease": "power3.inOut"}, t_full - 0.16)
to(".fd", {"opacity": 0.3, "duration": 0.3}, t_full)
to("#sfmsg", {"borderColor": "rgba(94,211,230,0.7)", "boxShadow": "0 0 40px rgba(60,108,240,0.35)", "duration": 0.3}, t_full)
sfx("whoosh-snap.mp3", t_full - 0.16, 0.2)
mark("#mf1", T(29) - 0.02, 0.3); sfx("pop.mp3", T(29), 0.24)
mark("#mf2", T(34) - 0.02, 0.26); sfx("pop.mp3", T(34), 0.24)
to("#fw", {"opacity": 0, "y": -40, "duration": 0.16, "ease": "power2.in"}, e2 - 0.18)

# ---------------------------------------------------------------- B4 stopwatch 00 -> 58 s + Gmail notification
s4, e4 = T(36) - 0.04, T(45) + 0.16
b4 = ('<div class="sw" id="sw"><div class="flap big"><div class="fch" id="sw1">0</div><div class="fmid"></div></div>'
      '<div class="flap big"><div class="fch" id="sw2">0</div><div class="fmid"></div></div><div class="swu fsg">s</div></div>'
      '<div class="swbar" id="swbar"><div class="swfill" id="swfill"></div></div>'
      '<div class="gnotif" id="gn">' + img("assets/logos/gmail.svg", "gnico")
      + '<div class="gntx"><div class="gnt1"><b>Gmail</b><span>acum</span></div><div class="gnt2">FlowStone Agency</div>'
        '<div class="gnt3">Oferta ta de la FlowStone</div></div></div>')
clip("b4", s4, e4, b4, 4)
ft("#sw", {"opacity": 0, "scale": 0.86}, {"opacity": 1, "scale": 1, "duration": 0.26, "ease": "back.out(1.8)"}, s4 + 0.02)
ft("#swbar", {"opacity": 0}, {"opacity": 1, "duration": 0.2}, s4 + 0.1)
t_run, t_stop = s4 + 0.18, T(42)
js.append("(function(){const o={n:0};const a=document.querySelector('#sw1'),b=document.querySelector('#sw2');"
          "tl.to(o,{n:58,duration:%.3f,ease:'power1.in',onUpdate:()=>{const v=Math.round(o.n);a.textContent=Math.floor(v/10);b.textContent=v%%10}},%.3f);})();"
          % (t_stop - t_run, t_run))
ft("#swfill", {"scaleX": 0}, {"scaleX": 58 / 60, "duration": t_stop - t_run, "ease": "power1.in"}, t_run)
n_ticks = 12
for k in range(n_ticks):
    sfx("caption-mouse-down.wav", t_run + (t_stop - t_run) * (k / n_ticks) ** 0.7, 0.1)
punch("#sw", t_stop, 1.08, 0.1)
sfx("first-click.wav", t_stop, 0.4)
ft("#gn", {"opacity": 0, "y": -240}, {"opacity": 1, "y": 0, "duration": 0.32, "ease": "power3.out"}, T(44) - 0.08)
sfx("pop.mp3", T(44) - 0.06, 0.32)

# ---------------------------------------------------------------- B6 n8n: webhook -> AI reads what / budget / urgency
s6, e6 = T(50) - 0.22, T(63) + 0.06
nodes = [("wh", WEBHOOK_SVG, "Webhook"), ("ai", img("assets/fluent/robot.png", "nimg"), "AI Agent"),
         ("gs", img("assets/logos/google-sheets.svg", "nimg sm"), "Google Sheets"),
         ("gm", img("assets/logos/gmail.svg", "nimg"), "Gmail"), ("wa", img("assets/logos/whatsapp-icon.svg", "nimg"), "WhatsApp")]
nodes_html = "".join(f'<div class="node" id="nd{k}" style="left:{75 + i * 190}px"><div class="nbox" id="nb{k}">{ic}'
                     f'<div class="nok" id="nk{k}">✓</div></div><div class="nlbl">{lb}</div></div>' for i, (k, ic, lb) in enumerate(nodes))
links = "".join(f'<div class="nlink" id="nl{i}" style="left:{195 + i * 190}px"></div>' for i in range(4))
msg6 = (MSG.replace("site de prezentare", '<span class="mk" id="mm1"><i></i>site de prezentare</span>')
           .replace("500 EUR", '<span class="mk" id="mm2"><i></i>500 EUR</span>')
           .replace("urgent", '<span class="mk" id="mm3"><i></i>urgent</span>'))
b6 = ('<div class="n8n" id="n8n"><div class="n8nhd">' + img("assets/logos/n8n.svg", "n8nsm")
      + '<span>Ofertă automată</span><span class="n8nact">● Active</span></div>' + links + nodes_html + '</div>'
      '<div class="mcard" id="mcard"><div class="mcwho"><div class="mav">A</div><div><b>Andrei Popescu</b> · formular stoneflow.ro</div></div>'
      '<div class="mcmsg" id="mcmsg">' + msg6 + '<div class="scan" id="scan"></div></div></div>')
clip("b6", s6, e6, b6, 5)
ft("#n8n", {"opacity": 0, "y": -60, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s6 + 0.02)
ft("#mcard", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "power3.out"}, s6 + 0.16)
sfx("whoosh-snap.mp3", s6 + 0.04, 0.22)
for i in range(4):
    ft(f"#nl{i}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.12}, s6 + 0.3 + i * 0.05)
def light(k, t, col=GREEN, okt=None):
    glow = "rgba(41,196,107,0.55)" if col == GREEN else "rgba(60,108,240,0.6)"
    to(f"#nb{k}", {"borderColor": col, "boxShadow": f"0 0 34px 3px {glow}", "duration": 0.15}, t)
    if okt is not None: pop(f"#nk{k}", okt, 0.2, 0.3)
light("wh", T(51) - 0.02, GREEN, T(51) + 0.04); sfx("first-click.wav", T(51) - 0.02, 0.3)
to("#nl0", {"background": GREEN, "duration": 0.15}, T(53) - 0.04)
light("ai", T(53) - 0.04, BLUE); sfx("first-click.wav", T(53) - 0.04, 0.26)
ft("#nbai", {"scale": 1}, {"scale": 1.08, "duration": 0.32, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, T(53) + 0.08, ir=False)
ft("#scan", {"opacity": 0, "y": 0}, {"opacity": 1, "y": 190, "duration": T(55) - T(53), "ease": "none"}, T(53))
to("#scan", {"opacity": 0, "duration": 0.15}, T(55))
for k, w in [(1, 55), (2, 58), (3, 61)]:
    mark(f"#mm{k}", T(w) - 0.02)
    sfx("pop.mp3", T(w), 0.24)
light("ai", E(62) - 0.5, GREEN, E(62) - 0.48); sfx("first-click.wav", E(62) - 0.5, 0.22)
to("#nl1", {"background": GREEN, "duration": 0.12}, E(62) - 0.4)
light("gs", E(62) - 0.35, GREEN, E(62) - 0.3)
to("#nl2", {"background": GREEN, "duration": 0.12}, E(62) - 0.2)
light("gm", E(62) - 0.12, GREEN); sfx("whoosh-snap.mp3", E(62) - 0.1, 0.22)
punch("#nbgm", E(62) - 0.1, 1.15)
fade_out("#b6", e6 - 0.12, 0.12)

# ---------------------------------------------------------------- B7 received mail: name, price, Calendly link
s7, e7 = T(63) - 0.02, T(79) + 0.06
t_link, t_prog = T(76), T(78)
cal_days = "".join(f'<div class="cdh">{wd}</div>' for wd in ["L", "M", "M", "J", "V", "S", "D"]) + '<div class="cd"></div>' * 3
for day in range(1, 32):
    wkd = (3 + day - 1) % 7   # 1 oct 2026 = joi
    avail = day >= 12 and wkd < 5
    cls = "cd" + (" av" if avail else "")
    cal_days += (f'<div class="{cls}" id="cday"><span class="selbg"></span><b>{day}</b></div>' if day == 12 else f'<div class="{cls}">{day}</div>')
b7 = ('<div class="zoomw" id="zw"><div class="gmail" id="gmail">'
      '<div class="gmsub">Oferta ta de la FlowStone <span>Inbox</span></div>'
      '<div class="gmfrom">' + img("assets/logos/flowstone.png", "gmlogo")
      + '<div><div class="gmfn">FlowStone Agency <small>&lt;contact@stoneflow.ro&gt;</small></div><div class="gmto">către Andrei</div></div>'
        '<div class="gmtime">vin. 18:00</div></div>'
      '<div class="gmb"><div class="gml" id="gl1">Salut, <span class="mk" id="mn"><i></i>Andrei</span>,</div>'
      '<div class="gml" id="gl2">Mulțumim pentru cerere! Pentru un site de prezentare, oferta orientativă:</div>'
      '<div class="gprice" id="gprice"><span class="mk big" id="mkp"><i></i>de la 250 EUR</span></div>'
      '<div class="gml" id="gl3">Livrare în 14–28 de zile.</div>'
      '<div class="calbtn" id="calbtn">' + img("assets/logos/calendly.svg", "calico") + '<span>Programează un call · 30 min</span></div></div>'
      '</div></div>'
      + img("assets/fluent/pointer.png", "cursor", id_="cur")
      + '<div class="calpop" id="calpop"><div class="cph">' + img("assets/logos/calendly.svg", "cpico")
      + '<div><div class="cpt">Call gratuit · 30 min</div><div class="cps">FlowStone Agency</div></div></div>'
        '<div class="cpm">octombrie 2026</div><div class="cgrid">' + cal_days + '</div></div>')
clip("b7", s7, e7, b7, 6)
ft("#gmail", {"opacity": 0, "y": 140, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, s7 + 0.04)
sfx("whoosh-snap.mp3", s7 + 0.04, 0.24)
ft("#gl1", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.2}, T(65))
mark("#mn", T(69) - 0.02); sfx("pop.mp3", T(69), 0.24)
ft("#gl2", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.22}, T(70))
ft("#gprice", {"opacity": 0, "scale": 0.7}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2)"}, T(72) - 0.16)
mark("#mkp", T(72) + 0.06, 0.3); sfx("pop.mp3", T(72), 0.3)
ft("#gl3", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.22}, T(73))
pop("#calbtn", t_link - 0.1, 0.28, 0.6); sfx("pop.mp3", t_link - 0.08, 0.24)
to("#zw", {"scale": 1.22, "duration": 0.4, "ease": "power3.inOut"}, t_link + 0.02)
ft("#cur", {"opacity": 0, "x": 240, "y": 240}, {"opacity": 1, "x": 0, "y": 0, "duration": 0.3, "ease": "power3.out"}, t_link + 0.12)
punch("#cur", t_prog - 0.02, 0.82, 0.07)
punch("#calbtn", t_prog - 0.02, 0.93, 0.07)
sfx("first-click.wav", t_prog - 0.02, 0.38)
to("#zw", {"opacity": 0.2, "duration": 0.18}, t_prog + 0.12)
to("#cur", {"opacity": 0, "duration": 0.12}, t_prog + 0.12)
ft("#calpop", {"opacity": 0, "y": 80, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.6)"}, t_prog + 0.12)
sfx("pop.mp3", t_prog + 0.14, 0.26)
t_day = t_prog + 0.6
punch("#cday", t_day, 1.25, 0.12)
to("#cday .selbg", {"opacity": 1, "duration": 0.1}, t_day); to("#cday b", {"color": "#fff", "duration": 0.1}, t_day)
sfx("caption-mouse-down.wav", t_day, 0.3)
fade_out("#b7", e7 - 0.12, 0.12)

# ---------------------------------------------------------------- B8 split: iOS lock screen + WhatsApp
s8, e8 = T(79) - 0.04, T(87) - 0.2
b8 = ('<div class="lock" id="lock"><div class="lkdate">vineri, 9 octombrie</div><div class="lktime">18:01</div>'
      '<div class="lknot" id="lknot">' + img("assets/logos/whatsapp-icon.svg", "lkico")
      + '<div class="lktx"><div class="lkt1"><b>WhatsApp</b><span>acum</span></div>'
        '<div class="lkt2"><span class="mk" id="mw1"><i></i>Lead nou: Andrei Popescu</span></div>'
        '<div class="lkt3"><span class="mk" id="mw2"><i></i>Site de prezentare · florărie · 500 EUR · urgent</span></div></div></div></div>')
clip("b8", s8, e8, b8, 7)
ft("#lock", {"opacity": 0, "y": 40, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s8 + 0.06)
ft("#lknot", {"opacity": 0, "y": 120, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "back.out(1.6)"}, T(83) - 0.08)
sfx("pop.mp3", T(83) - 0.08, 0.36)
mark("#mw1", T(84) - 0.02, 0.25)
mark("#mw2", T(86) - 0.04, 0.34); sfx("pop.mp3", T(86), 0.2)
fade_out("#b8", e8 - 0.12, 0.12)

# ---------------------------------------------------------------- B9 split: our offer (Friday 18:01) vs rival (Monday)
s9, e9 = T(87) - 0.24, T(96) + 0.06
b9 = ('<div class="irow us card fsedge abs" id="ius">' + img("assets/logos/flowstone.png", "irlogo")
      + '<div class="irtx"><div class="irn">FlowStone Agency</div><div class="irm">Oferta ta: de la 250 EUR</div></div>'
        '<div class="irt"><b>vin. 18:01</b><span class="irok" id="iok">✓</span></div></div>'
      '<div class="irow them" id="ithem"><div class="irgrey">' + img("assets/fluent/building.png") + '</div>'
      '<div class="irtx"><div class="irn">Altă firmă</div><div class="irm">Mulțumim! Revenim în 24 h.</div></div>'
      '<div class="irt"><b id="itime">lun. 10:12</b></div></div>')
clip("b9", s9, e9, b9, 8)
ft("#ius", {"opacity": 0, "y": -40, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.7)"}, T(87) - 0.06)
sfx("pop.mp3", T(87) - 0.06, 0.3)
pop("#iok", T(89), 0.26, 0.3); sfx("first-click.wav", T(89), 0.22)
ft("#ithem", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.28, "ease": "power3.out"}, T(93) - 0.06)
sfx("whoosh-snap.mp3", T(93) - 0.06, 0.2)
shake("#ithem", T(94), 10); sfx("thud.wav", T(94), 0.3)
punch("#itime", T(94) + 0.05, 1.18, 0.12)
punch("#ius", T(95) + 0.3, 1.04, 0.14)
fade_out("#b9", e9 - 0.12, 0.12)

# ---------------------------------------------------------------- B11 CTA: Instagram comments OFERTA + DM
s11 = T(105) - 0.22
t_kw, t_post, t_dm = T(111), T(115) + 0.16, T(120) - 0.06
skel = "".join(f'<div class="igc sk"><div class="iga"></div><div><div class="skl" style="width:{w1}px"></div>'
               f'<div class="skl s" style="width:{w2}px"></div></div></div>' for w1, w2 in [(420, 300), (520, 220), (360, 260)])
b11 = ('<div class="dmn" id="dmn">' + img("assets/logos/instagram-icon.svg", "dmico")
       + '<div class="dmtx"><div class="dmt1"><b>Instagram</b><span>acum</span></div><div class="dmt2">flowstoneagy</div>'
         '<div class="dmt3">Salut! 👋 Ca să-ți spun cum ar arăta oferta automată pe site-ul tău…</div></div></div>'
       '<div class="igw" id="igw"><div class="ig" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>'
       '<div class="igc mine" id="mine"><div class="iga me">' + img("assets/fluent/person.png", "igme") + '</div>'
       '<div><div class="igu">tu <span>acum</span></div><div class="igtx kw">OFERTA</div></div><div class="igheart">♡</div></div>'
       '<div class="igskel" id="igskel">' + skel + '</div>'
       '<div class="iginput" id="iginput"><div class="iga me">' + img("assets/fluent/person.png", "igme") + '</div>'
       '<div class="igfield"><span class="igph" id="igph">Adaugă un comentariu…</span><span class="igtyped kw" id="igtyped"></span></div>'
       '<div class="igpost" id="igpost">Postează</div></div></div></div>')
clip("b11", s11, TOTAL, b11, 9)
ft("#ig", {"opacity": 0, "y": 500}, {"opacity": 1, "y": 0, "duration": 0.36, "ease": "power3.out"}, s11 + 0.02)
sfx("whoosh-snap.mp3", s11 + 0.02, 0.25)
st("#igph", {"opacity": 0}, t_kw - 0.04)
typewrite("#igtyped", "OFERTA", t_kw - 0.04, 0.34)
for k in range(6): sfx("caption-mouse-down.wav", t_kw - 0.04 + k * 0.058, 0.16)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_kw + 0.32)
punch("#igpost", t_post, 0.86, 0.07)
sfx("first-click.wav", t_post, 0.38)
st("#igtyped", {"opacity": 0}, t_post + 0.12)
st("#igph", {"opacity": 1}, t_post + 0.12)
ft("#mine", {"opacity": 0, "height": 0, "y": -20}, {"opacity": 1, "height": 150, "y": 0, "duration": 0.3, "ease": "back.out(1.6)"}, t_post + 0.12)
sfx("pop.mp3", t_post + 0.14, 0.34)
ft("#dmn", {"opacity": 0, "y": -220}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "power3.out"}, t_dm)
sfx("pop.mp3", t_dm + 0.02, 0.36); sfx("first-click.wav", t_dm + 0.2, 0.2)
punch("#mine .kw", t_dm + 0.5, 1.1, 0.14)

# ---------------------------------------------------------------- background (navy plate, decorative layer)
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 90) % 1820}px;'
                f'width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{260 + k * 520}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:140,y:220,scale:1.15,duration:6,yoyo:true,repeat:7,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:7},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{140 + (k % 4) * 60},duration:{dur},ease:"none",repeat:{int(45 / dur) + 1}}},0);')
    bg.append(f'tl.fromTo("#pt{k}",{{opacity:0.08}},{{opacity:0.5,duration:{dur / 2},yoyo:true,repeat:{int(90 / dur) + 1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:8}},{k * 1.5});')

CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards.css")).read()
CSS = CSS.replace("$GRAD", GRAD).replace("$BLUE", BLUE).replace("$CYAN", CYAN).replace("$VIOLET", VIOLET)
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
