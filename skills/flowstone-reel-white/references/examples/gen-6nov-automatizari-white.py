#!/usr/bin/env python3
"""„Ce sunt automatizările” (6 nov, white popout). HyperFrames cards for the split beats, 1080x1920, cards in y 230-870,
video frame below (compose.py). Face beats: video full screen, wall text drawn by ../lucru/wall.py.
Every screen is a demo (posts, form, SPV, chat, comment). Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json.
Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
from fs_theme_white import FS_CSS, SVG_DEFS

WS = json.load(open(sys.argv[1]))["words"]
EXPECT = {6: "20", 9: "30", 16: "lună.", 17: "Peste", 22: "vezi", 24: "toată", 26: "vorbește", 28: "automatizări,", 29: "dar",
          45: "două", 47: "Primele,", 49: "clasice,", 50: "rezolvă", 55: "faci", 56: "la", 58: "în", 61: "Clientul", 62: "completează",
          66: "site", 68: "primește", 70: "oferta", 72: "mail,", 75: "Sau,", 76: "facturile", 79: "descarcă", 80: "singure", 82: "SPV.",
          83: "Nu", 85: "intri", 86: "tu.", 87: "Al", 93: "complexe.", 94: "Aici", 95: "lucrează", 97: "agent", 99: "nu", 103: "De",
          105: "răspunde", 107: "mesajele", 110: "Dar", 118: "o", 121: "verifică", 125: "ca", 128: "Și", 146: "Scrie-mi", 148: "comentarii",
          149: "ce", 152: "zilnic,", 155: "enervează", 157: "îți", 160: "dacă", 163: "automatiza", 167: "cât", 171: "economisi."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
TOTAL = 51.36
HOOK_END, RW_END = 4.90, T(17)                      # hook on the wall, then the tape rewinds until „Peste”
B_POSTS = (RW_END, T(29) - 0.10)
B_MAP1 = (T(47) - 0.10, T(61) - 0.10)
B_FORM = (B_MAP1[1], T(75) - 0.10)
B_SPV = (B_FORM[1], T(87) - 0.10)
B_MAP2 = (B_SPV[1], T(94) - 0.10)
B_RULE = (B_MAP2[1], T(103) - 0.10)
B_CHAT = (B_RULE[1], T(110) - 0.10)
B_VER = (T(118) - 0.10, T(128) - 0.10)
B_CTA = (T(146) - 0.10, TOTAL)
MODES = [("face", 0.0, B_POSTS[0]), ("split", *B_POSTS), ("face", B_POSTS[1], B_MAP1[0]), ("split", B_MAP1[0], B_CHAT[1]),
         ("face", B_CHAT[1], B_VER[0]), ("split", *B_VER), ("face", B_VER[1], B_CTA[0]), ("split", *B_CTA)]
json.dump({"modes": MODES, "hook_end": HOOK_END, "rw_end": RW_END, "total": TOTAL}, open("../edit/modes.json", "w"))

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
def counter(sel, a, b, t, dur, plus_at=None):
    js.append("(function(){const o={n:%d};const el=document.querySelector(%s);"
              "tl.fromTo(o,{n:%d},{n:%d,duration:%.3f,ease:\"none\",immediateRender:false,onUpdate:()=>{const v=Math.round(o.n);el.textContent=(%s&&v>=%s)?v+\"+\":v}},%.3f);})();"
              % (a, J(sel), a, b, dur, "true" if plus_at else "false", plus_at or 0, t))
def pop(sel, t, dur=0.3, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.14): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def drop_in(sel, t, dy=-60):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, t)
def img(src, cls="", style=""): return f'<img src="{src}" class="{cls}" style="{style}"/>'
E_ = html.escape
GLOW = "0 18px 44px rgba(60,108,240,0.20),0 0 0 4px #3C6CF0"

def ico(name, col="#0B0F17", w=2.2):
    P = {"bell": '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 2H4.4z"/><path d="M10 21h4"/>',
         "loop": '<path d="M20 11a8 8 0 0 0-14-4.6L4 8.6"/><path d="M4 4v4.6h4.6"/><path d="M4 13a8 8 0 0 0 14 4.6l2-2.2"/><path d="M20 20v-4.6h-4.6"/>',
         "spark": '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7z"/><path d="M19 15c.3 1.7 1.2 2.6 3 3-1.8.4-2.7 1.3-3 3-.3-1.7-1.2-2.6-3-3 1.8-.4 2.7-1.3 3-3z"/>',
         "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.4"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
         "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
         "mail": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/>',
         "send": '<path d="M21.5 3 10.5 13.6"/><path d="M21.5 3 15 21l-4.5-7.4L3 9.5z"/>',
         "inbox": '<path d="M4 13h4l1.6 3h4.8L16 13h4"/><path d="M5.5 5h13L20 13v6H4v-6z"/>',
         "gear": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
         "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
         "check": '<path d="m4.5 12.5 5 5 10-11"/>',
         "down": '<path d="M12 3v15"/><path d="m5.5 12 6.5 6.5 6.5-6.5"/>',
         "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.4 2"/>'}
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')
DEMO = '<div class="demo">DEMO</div>'
FOLDER = ('<svg class="fi" viewBox="0 0 250 210"><defs><linearGradient id="fg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#19E4F8"/>'
          '<stop offset=".52" stop-color="#3C6CF0"/><stop offset="1" stop-color="#8828DE"/></linearGradient></defs>'
          '<path d="M14 30a16 16 0 0 1 16-16h64l22 24h104a16 16 0 0 1 16 16v126a16 16 0 0 1-16 16H30a16 16 0 0 1-16-16z" fill="url(#fg)" opacity=".35"/>'
          '<path d="M10 70a16 16 0 0 1 16-16h198a16 16 0 0 1 16 16v110a16 16 0 0 1-16 16H26a16 16 0 0 1-16-16z" fill="url(#fg)"/></svg>')
CURSOR = ('<svg class="cur" id="{id}" viewBox="0 0 24 24"><path d="M5 3l14 8.2-6.2 1.4 3.6 6.6-2.6 1.4-3.6-6.6L5 18z" fill="#0B0F17" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>')

# ---------------------------------------------------------------- hook / face SFX (the wall text is drawn in compose)
sfx("whoosh-snap.mp3", 0.0, 0.26)                     # SCAPI DE slams in
for k in range(6): sfx("tick.wav", 0.18 + k * 0.19, 0.16)   # 20 counts up
sfx("thud.wav", T(6) - 0.02, 0.30)                    # „20”
sfx("thud.wav", T(9) - 0.04, 0.48)                    # „30” slams
sfx("pop.mp3", T(11) - 0.03, 0.24)                    # ORE
sfx("pop.mp3", T(16) - 0.03, 0.22)                    # PE LUNĂ
sfx("fs-rewind.wav", HOOK_END - 0.02, 0.55)           # the tape rewinds
sfx("pop.mp3", T(34) - 0.03, 0.26)                    # „?” on the wall
sfx("thud.wav", T(45) - 0.05, 0.42)                   # „2 FELURI”
sfx("thud.wav", T(132) - 0.04, 0.42)                  # „20–30 ORE” comes back
sfx("thud.wav", T(139) - 0.04, 0.40)                  # „DE MÂNĂ” in red
sfx("fs-vibra.wav", T(141) - 0.02, 0.30)              # „zeci de ori”: shake
for a, b in zip(MODES, MODES[1:]):                    # every face ↔ split change
    if b[1] > RW_END: sfx("whoosh-snap.mp3", b[1] - 0.02, 0.16)

# ---------------------------------------------------------------- B2 split: the feed where everyone talks automation
s, e = B_POSTS
POSTS = [("C", "Creator AI", "Automatizează-ți firma în 5 minute", "linear-gradient(135deg,#19E4F8,#3C6CF0)"),
         ("G", "Guru de business", "Fără automatizări rămâi în urmă!", "linear-gradient(135deg,#8828DE,#ff5470)"),
         ("A", "Agenție digitală", "Cum am automatizat tot cu AI", "linear-gradient(135deg,#3C6CF0,#8828DE)")]
posts = "".join(f'<div class="post" id="po{k}"><div class="pav" style="background:{g}">{l}</div><div><div class="pnm">{E_(n)}<span>· acum</span></div>'
                f'<div class="ptx">{E_(tx)}</div><div class="tag" id="tg{k}">#automatizări</div></div></div>' for k, (l, n, tx, g) in enumerate(POSTS))
b2 = (f'<div class="wcard feed" id="feed">{DEMO}<div class="fhd"><b>Feed</b><div class="bell" id="bell">{ico("bell", "#0B0F17", 2.2)}'
      f'<div class="bdg" id="bdg">3</div></div></div><div class="posts">{posts}</div></div>')
clip("b2", s, e, b2, 3)
ft("#feed", {"opacity": 0, "scale": 0.94, "y": 40}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.24, "ease": "power3.out"}, s)
PT = [s + 0.05, T(24) - 0.06, T(26) - 0.06]
for k, tk in enumerate(PT):
    drop_in(f"#po{k}", tk, -70); sfx("pop.mp3", tk, 0.22)
counter("#bdg", 3, 99, s + 0.1, T(27) - s, plus_at=99)
for k in range(8): sfx("tick.wav", s + 0.15 + k * 0.32, 0.10)
punch("#bell", T(26) - 0.04, 1.15, 0.08)
for k in range(3):
    tk = T(28) - 0.04 + k * 0.06                     # „automatizări”: the tag lights in every post
    to(f"#tg{k}", {"backgroundColor": "#3C6CF0", "color": "#ffffff", "duration": 0.1}, tk)
    punch(f"#tg{k}", tk, 1.12, 0.08)
sfx("pop.mp3", T(28) - 0.04, 0.26)
fade_out("#feed", e - 0.14)

# ---------------------------------------------------------------- B3 split: the map of the two kinds + the same task every day
def tiles(big=False):
    t1 = (f'<div class="tile" id="t1{big}"><div class="n">1</div><div class="ic">{ico("loop", "#3C6CF0", 2.3)}<div class="icg" id="t1g{big}"></div></div>'
          f'<div class="nm">Clasice</div>' + ('<div class="ok">✓</div>' if big else '') + '</div>')
    t2 = (f'<div class="tile dim" id="t2{big}"><div class="n">2</div><div class="ic">{ico("spark", "#3C6CF0", 2.3)}<div class="icg" id="t2g{big}"></div></div>'
          f'<div class="nm">Complexe</div><div class="lk" id="lk{big}">{ico("lock", "#ffffff", 2.4)}</div></div>')
    return f'<div class="tiles">{t1}{t2}</div>'
s, e = B_MAP1
DAYS = ["Lu", "Ma", "Mi", "Jo", "Vi"]
days = "".join(f'<div class="day" id="d{k}"><div class="dl">{d}</div><div class="dic">{ico("doc", "#3C6CF0", 2.3)}<div class="dicg" id="dg{k}"></div></div>'
               f'<div class="sk"></div><div class="sk s"></div><div class="rp" id="rp{k}">{ico("loop", "#ffffff", 2.6)}</div></div>' for k, d in enumerate(DAYS))
b3 = f'<div class="map abs" id="map1"><div class="prog" id="pg1">1/2</div>{tiles()}<div class="week">{days}</div></div>'
clip("b3", s, e, b3, 4)
ft("#map1", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, s)
punch("#pg1", T(47) - 0.02, 1.15, 0.08)
tc = T(49) - 0.04                                    # „clasice”: tile 1 lights
to("#t1gFalse", {"opacity": 1, "duration": 0.14}, tc); js.append(f'tl.set("#t1False .ic svg",{{attr:{{stroke:"#ffffff"}}}},{tc:.3f});')
to("#t1False", {"boxShadow": GLOW, "duration": 0.14}, tc); punch("#t1False", tc, 1.05, 0.1); sfx("thud.wav", tc, 0.26)
step = (T(55) - T(50)) / 4
for k in range(5):
    tk = T(50) - 0.04 + k * step
    ft(f"#d{k}", {"opacity": 0.22, "y": 24, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.24, "ease": "back.out(1.8)"}, tk)
    sfx("pop.mp3", tk, 0.16)
for k in range(5):                                   # „la fel”: the same repeat badge on every day
    pop(f"#rp{k}", T(56) - 0.04, 0.22, 0.4)
sfx("pop.mp3", T(56) - 0.04, 0.26)
for k in range(5):                                   # „în fiecare zi”: the days light one after another
    tk = T(58) - 0.02 + k * 0.1
    to(f"#d{k}", {"boxShadow": GLOW, "duration": 0.1}, tk); to(f"#dg{k}", {"opacity": 1, "duration": 0.1}, tk)
    js.append(f'tl.set("#d{k} .dic svg",{{attr:{{stroke:"#ffffff"}}}},{tk:.3f});'); sfx("tick.wav", tk, 0.16)
fade_out("#map1", e - 0.14)

# ---------------------------------------------------------------- B4 split: the form fills itself → the offer lands in the inbox
s, e = B_FORM
b4 = ('<div class="wcard site" id="site">' + DEMO + '<div class="brbar"><i></i><i></i><i></i><div class="brurl">🔒 <b>firma-ta.ro</b>/oferta</div></div>'
      '<div class="fbody"><div class="ftitle">Cere o ofertă</div><div class="frow">'
      '<div class="fld" id="fl0"><small>Nume</small><span id="fn"></span></div><div class="fld" id="fl1"><small>Email</small><span id="fe"></span></div></div>'
      f'<div class="fbtn" id="fbtn">{ico("send", "#ffffff", 2.4)}Trimite</div></div></div>'
      f'<div class="env" id="env">{ico("mail", "#ffffff", 2.4)}</div>'
      f'<div class="wcard inbox" id="inbox"><div class="ihd">{ico("inbox", "#3C6CF0", 2.2)}<b>Inbox</b></div>'
      f'<div class="mrow" id="mrow"><div class="mav">{ico("mail", "#ffffff", 2.4)}</div><div><div class="mfrom">Firma ta <span>acum</span></div>'
      '<div class="msub">Oferta ta de preț</div></div><div class="mpdf" id="mpdf"><i>PDF</i>Oferta.pdf</div></div></div>')
clip("b4", s, e, b4, 5)
drop_in("#site", s + 0.02); ft("#inbox", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s + 0.08)
sfx("whoosh-snap.mp3", s + 0.02, 0.2)
to("#fl0", {"boxShadow": "0 0 0 3px #3C6CF0", "duration": 0.1}, T(61) - 0.02)
typewrite("#fn", "Andrei Popescu", T(61), T(63) - T(61) - 0.04)
to("#fl0", {"boxShadow": "0 0 0 2px #e3e7ef", "duration": 0.1}, T(63) - 0.04)
to("#fl1", {"boxShadow": "0 0 0 3px #3C6CF0", "duration": 0.1}, T(63) - 0.04)
typewrite("#fe", "andrei@email.ro", T(63) - 0.02, T(66) - T(63) - 0.1)
for k in range(10): sfx("caption-mouse-down.wav", T(61) + k * (T(66) - T(61) - 0.1) / 10, 0.08)
t_send = T(66) - 0.02
punch("#fbtn", t_send, 0.88, 0.06); sfx("first-click.wav", t_send, 0.32)
to("#fl1", {"boxShadow": "0 0 0 2px #e3e7ef", "duration": 0.1}, t_send)
ft("#env", {"opacity": 0, "x": 770, "y": 270, "scale": 0.5}, {"opacity": 1, "scale": 1, "duration": 0.1}, t_send + 0.04)
to("#env", {"x": 470, "y": 560, "rotation": 12, "duration": 0.34, "ease": "power2.in"}, t_send + 0.1)
to("#env", {"opacity": 0, "scale": 0.4, "duration": 0.08}, t_send + 0.44)
sfx("whoosh-snap.mp3", t_send + 0.1, 0.22)
t_m = max(T(68) - 0.02, t_send + 0.46)              # „primește”: the mail lands
ft("#mrow", {"opacity": 0, "y": -40, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.7)"}, t_m)
sfx("pop.mp3", t_m, 0.28)
pop("#mpdf", T(70) - 0.04, 0.26, 0.5); sfx("pop.mp3", T(70) - 0.04, 0.22)   # „oferta”
to("#mrow", {"boxShadow": "0 0 0 4px #3C6CF0,0 14px 34px rgba(60,108,240,0.22)", "duration": 0.12}, T(72) - 0.04)
punch("#mrow", T(72) - 0.04, 1.03, 0.1)
fade_out("#site", e - 0.14); fade_out("#inbox", e - 0.14)

# ---------------------------------------------------------------- B5 split: SPV invoices download into the folder, no login
s, e = B_SPV
INV = [("F-0183", "Furnizor Energie SRL"), ("F-0184", "Curier Rapid SRL"), ("F-0185", "Materiale Construct SRL")]
rows = "".join(f'<div class="irow" id="ir{k}"><div class="ipdf">PDF</div><div><div class="inm">Factura {n}</div><div class="ifr">{E_(f)}</div>'
               f'<div class="ibar"><i id="ib{k}"></i></div></div></div>' for k, (n, f) in enumerate(INV))
flies = "".join(f'<div class="fly" id="fy{k}">PDF</div>' for k in range(3))
b5 = (f'<div class="wcard spv" id="spv">{DEMO}<div class="shd"><div class="sl">SPV</div><b>SPV</b><span>· e-Factura · facturi primite</span></div>'
      f'<div class="irows">{rows}</div><div class="fold" id="fold">{FOLDER}<div class="fcnt" id="fcnt">0</div><b>Facturi</b></div>{flies}</div>'
      '<div class="wcard login" id="login"><div class="lt">Autentificare</div><div class="lf">Utilizator</div><div class="lf">Parolă</div>'
      '<div class="lb">Intră în cont</div></div>'
      '<div class="strike" id="stk5" style="left:200px;top:540px;width:680px;transform:rotate(-12deg) scaleX(0)"></div>')
clip("b5", s, e, b5, 6)
drop_in("#spv", s + 0.02); sfx("whoosh-snap.mp3", s + 0.02, 0.2)
for k in range(3): punch(f"#ir{k}", T(76) - 0.04 + k * 0.06, 1.03, 0.08)
for k in range(3):                                   # „se descarcă”: the bars fill
    to(f"#ib{k}", {"scaleX": 1, "duration": 0.38, "ease": "power1.inOut"}, T(79) - 0.06 + k * 0.12)
for k in range(3):                                   # „singure”: each PDF flies into the folder
    tk = T(80) - 0.04 + k * 0.14
    st(f"#fy{k}", {"opacity": 1, "x": 48, "y": 145 + k * 166, "scale": 1}, tk)
    to(f"#fy{k}", {"x": 720, "y": 250, "scale": 0.5, "duration": 0.26, "ease": "power2.in"}, tk)
    to(f"#fy{k}", {"opacity": 0, "duration": 0.05}, tk + 0.26)
    sfx("pop.mp3", tk + 0.24, 0.18)
counter("#fcnt", 0, 3, T(80) + 0.2, 0.3)
punch("#fold", T(80) + 0.24, 1.06, 0.1)
punch("#spv", T(82) - 0.04, 1.02, 0.08)
t_l = T(83) - 0.06                                   # „Nu mai intri tu”: the login pops, is struck and falls
ft("#login", {"opacity": 0, "scale": 0.8, "y": 20}, {"opacity": 1, "scale": 1, "y": 0, "duration": 0.22, "ease": "back.out(1.8)"}, t_l)
sfx("pop.mp3", t_l, 0.24)
js.append(f'tl.fromTo("#stk5",{{scaleX:0,rotation:-12}},{{scaleX:1,rotation:-12,duration:0.14,ease:"power3.out"}},{T(85) - 0.06:.3f});')
sfx("first-click.wav", T(85) - 0.06, 0.32); sfx("thud.wav", T(85) + 0.06, 0.3)
to("#login", {"y": 500, "rotation": 14, "opacity": 0, "duration": 0.34, "ease": "power2.in"}, T(86) + 0.06)
to("#stk5", {"y": 500, "opacity": 0, "duration": 0.34, "ease": "power2.in"}, T(86) + 0.06)
fade_out("#spv", e - 0.14)

# ---------------------------------------------------------------- B6 split: the map again, kind 2 unlocks
s, e = B_MAP2
b6 = f'<div class="map map2 abs" id="map2"><div class="prog" id="pg2">1/2</div>{tiles(True)}</div>'
clip("b6", s, e, b6, 7)
ft("#map2", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "power3.out"}, s)
st("#pg2", {"innerHTML": "2/2"}, T(87) + 0.08); punch("#pg2", T(87) + 0.08, 1.2, 0.08); sfx("tick.wav", T(87) + 0.08, 0.2)
to("#t1True", {"opacity": 0.45, "scale": 0.96, "duration": 0.2}, T(88))
ft("#t2True", {"x": 0}, {"x": 8, "duration": 0.05, "yoyo": True, "repeat": 3}, T(89) - 0.04, ir=False)
tu = T(93) - 0.06                                    # „complexe”: the lock flies off, tile 2 lights
to("#lkTrue", {"scale": 1.5, "opacity": 0, "y": -60, "rotation": -20, "duration": 0.22, "ease": "power2.out"}, tu)
sfx("first-click.wav", tu, 0.3)
to("#t2True", {"opacity": 1, "boxShadow": GLOW, "duration": 0.16}, tu + 0.06)
to("#t2gTrue", {"opacity": 1, "duration": 0.14}, tu + 0.06); js.append(f'tl.set("#t2True .ic svg",{{attr:{{stroke:"#ffffff"}}}},{tu + 0.06:.3f});')
punch("#t2True", tu + 0.06, 1.06, 0.1); sfx("thud.wav", tu + 0.08, 0.3)
fade_out("#map2", e - 0.14)

# ---------------------------------------------------------------- B7 split: a rigid rule vs the agent
s, e = B_RULE
rule = (f'<div class="rulec abs" id="rule"><div class="rh"><div class="ic">{ico("gear", "#6b7385", 2.2)}</div>Regulă</div>'
        f'<div class="rk">DACĂ</div><div class="rv">vine un formular</div><div class="rar">{ico("down", "#9aa1b2", 2.4)}</div>'
        f'<div class="rk">ATUNCI</div><div class="rv">trimite oferta</div></div>')
SPK = [(80, 70, "#19E4F8"), (420, 90, "#8828DE"), (60, 330, "#3C6CF0"), (440, 300, "#19E4F8"), (250, 20, "#3C6CF0")]
spk = "".join(f'<span class="spk" id="sp{k}" style="left:{x}px;top:{y}px;background:{c};box-shadow:0 0 14px {c}"></span>' for k, (x, y, c) in enumerate(SPK))
agent = (f'<div class="agentc fsedge abs" id="agent"><div class="halo" id="halo"></div>{spk}<div class="mk" id="mk">{img("assets/logos/flowstone.png")}</div>'
         f'<b class="fsg">Agent AI</b><div class="on"><i></i>înțelege și răspunde</div>'
         f'<div class="ics">' + "".join(f'<span id="ai{k}">{ico(n, "#ffffff", 2.4)}</span>' for k, n in enumerate(["chat", "spark", "check"])) + '</div></div>')
clip("b7", s, e, rule + agent, 8)
ft("#rule", {"opacity": 0, "x": -60}, {"opacity": 1, "x": 0, "duration": 0.26, "ease": "power3.out"}, s)
ft("#agent", {"opacity": 0, "x": 60}, {"opacity": 0.5, "x": 0, "duration": 0.26, "ease": "power3.out"}, s + 0.04)
sfx("whoosh-snap.mp3", s, 0.2)
ta = T(97) - 0.06                                    # „agent AI”: it switches on
to("#agent", {"opacity": 1, "duration": 0.12}, ta)
ft("#halo", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "power2.out"}, ta)
ft("#mk", {"scale": 1}, {"scale": 1.14, "duration": 0.1, "yoyo": True, "repeat": 1}, ta, ir=False)
for k in range(5):
    ft(f"#sp{k}", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1.3, "duration": 0.2, "ease": "power2.out"}, ta + k * 0.04)
    to(f"#sp{k}", {"opacity": 0, "y": -40, "duration": 0.5}, ta + 0.3 + k * 0.04)
for k in range(3): pop(f"#ai{k}", ta + 0.16 + k * 0.1, 0.24, 0.5)
sfx("thud.wav", ta, 0.32); sfx("pop.mp3", ta + 0.16, 0.2)
tr = T(99) - 0.04                                    # „nu doar o regulă”: the rule greys out
to("#rule", {"opacity": 0.32, "scale": 0.9, "duration": 0.24, "ease": "power2.out"}, tr)
punch("#agent", tr + 0.3, 1.03, 0.1)
fade_out("#rule", e - 0.14); fade_out("#agent", e - 0.14)

# ---------------------------------------------------------------- B8 split: the agent answers a client
CQ, CA = "Bună! Mai aveți loc mâine dimineață?", "Da! Avem liber la 10:00 sau 11:30. Vă programez la 10:00?"
def chat(cid, extra="", show=False):
    o = ' style="opacity:1"' if show else ""
    return (f'<div class="wcard chat" id="{cid}">{DEMO}<div class="chd"><div class="cav">{img("assets/logos/flowstone.png")}</div>'
            f'<b>Agent AI</b><span class="on">● online</span></div><div class="cb">'
            f'<div class="mb c" id="{cid}q"{o}>{E_(CQ)}</div><div class="typ" id="{cid}t"><i></i><i></i><i></i></div>'
            f'<div class="mb a" id="{cid}a"{o}>{E_(CA)}<div class="tk" id="{cid}k">✓</div></div></div>{extra}</div>')
s, e = B_CHAT
clip("b8", s, e, chat("ch"), 9)
drop_in("#ch", s + 0.02); sfx("whoosh-snap.mp3", s + 0.02, 0.2)
ft("#chq", {"opacity": 0, "y": 30, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.6)"}, T(103))
sfx("pop.mp3", T(103), 0.24)
ft("#cht", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, T(105) - 0.04)
for k in range(3):
    ft(f"#cht i:nth-child({k + 1})", {"y": 0}, {"y": -8, "duration": 0.13, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, T(105) + k * 0.07, ir=False)
t_a = T(107) - 0.08                                  # „mesajele”: the answer
st("#cht", {"display": "none"}, t_a)
ft("#cha", {"opacity": 0, "y": 30, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.5)"}, t_a)
sfx("pop.mp3", t_a, 0.3)
punch("#cha", T(108), 1.03, 0.1)
fade_out("#ch", e - 0.14)

# ---------------------------------------------------------------- B9 split: a person checks the answer
s, e = B_VER
vbar = ('<div class="vbar" id="vbar"><div class="va">TU</div><div class="vt">Verifici răspunsul<small>înainte să plece la client</small></div>'
        '<div class="vbtn ed">Editează</div><div class="vbtn ap" id="apb">Aprobă<div class="t2" id="apb2">Aprobat ✓</div></div></div>'
        + CURSOR.format(id="cur9"))
clip("b9", s, e, chat("cv", vbar, show=True), 10)
ft("#cv", {"opacity": 0, "scale": 0.95}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "power3.out"}, s)
ft("#vbar", {"opacity": 0, "y": 160}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "back.out(1.4)"}, T(118) + 0.04)
sfx("whoosh-snap.mp3", T(118) + 0.04, 0.22)
ft("#cur9", {"opacity": 0, "x": 520, "y": 380}, {"opacity": 1, "duration": 0.1}, T(120) - 0.1)
to("#cur9", {"x": 760, "y": 560, "duration": 0.36, "ease": "power2.inOut"}, T(120) - 0.04)
t_c = T(121) + 0.18                                  # „verifică”: click on Aprobă
punch("#cur9", t_c, 0.85, 0.06); punch("#apb", t_c, 0.9, 0.06); sfx("first-click.wav", t_c, 0.34)
to("#apb2", {"opacity": 1, "duration": 0.12}, t_c + 0.08); sfx("pop.mp3", t_c + 0.08, 0.22)
to("#cur9", {"opacity": 0, "x": 840, "y": 640, "duration": 0.3}, t_c + 0.4)
t_k = T(125) - 0.06                                  # „ca la carte”: the answer gets its check
pop("#cvk", t_k, 0.3, 0.3); sfx("thud.wav", t_k, 0.28)
to("#cva", {"boxShadow": "0 0 0 5px #1fb866,0 16px 40px rgba(31,184,102,0.25)", "duration": 0.14}, t_k)
punch("#cva", t_k + 0.04, 1.04, 0.1)
fade_out("#cv", e - 0.14)

# ---------------------------------------------------------------- B10 split CTA: comment your task → FlowStone replies
s, e = B_CTA
skel = '<div class="igc"><div class="iga"></div><div><div class="skl" style="width:300px"></div><div class="skl s" style="width:420px"></div></div></div>'
b10 = ('<div class="ig abs" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>' + skel +
       '<div class="igc grow" id="mine"><div class="iga">tu</div><div><div class="igu">tu <span>acum</span></div><div class="igx">facturile din SPV</div></div></div>'
       '<div class="igc grow rep" id="rep"><div class="iga">' + img("assets/logos/flowstone.png") + '</div><div><div class="igu">flowstoneagy <span>acum</span></div>'
       '<div class="typ3" id="ty10"><i></i><i></i><i></i></div>'
       '<div class="igx" id="r1" style="opacity:0"><b class="fsg">Se poate automatiza ✓</b></div>'
       '<div class="igx" id="r2" style="opacity:0;font-size:28px;color:#444">Îți spun și cât timp economisești.</div></div></div>'
       '<div class="iginput"><div class="iga">tu</div><div class="igfield" id="igf"><span class="igph" id="igph">Adaugă un comentariu…</span>'
       '<span class="igtyped" id="igtyped"></span></div><div class="igpost" id="igpost">Postează</div></div></div>')
clip("b10", s, e, b10, 11)
ft("#ig", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s)
to("#igf", {"borderColor": "#3C6CF0", "duration": 0.12}, T(146))
punch("#ig", T(148) - 0.02, 1.03, 0.1)
t_ty = T(149) - 0.02; TXT = "facturile din SPV"
st("#igph", {"display": "none"}, t_ty)
typewrite("#igtyped", TXT, t_ty, T(152) + 0.2 - t_ty)
for k in range(9): sfx("caption-mouse-down.wav", t_ty + k * (T(152) + 0.2 - t_ty) / 9, 0.1)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, T(152) + 0.24)
t_post = T(155) - 0.02                               # „enervează”: posted
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.4)
st("#igtyped", {"display": "none"}, t_post + 0.08); st("#igph", {"display": "inline"}, t_post + 0.08)
to("#igf", {"borderColor": "#dbdbdb", "duration": 0.1}, t_post + 0.08)
ft("#mine", {"opacity": 0, "height": 0, "paddingTop": 0, "paddingBottom": 0},
   {"opacity": 1, "height": 140, "paddingTop": 16, "paddingBottom": 16, "duration": 0.26, "ease": "back.out(1.6)"}, t_post + 0.08)
sfx("pop.mp3", t_post + 0.1, 0.3)
t_r = T(157) - 0.04                                  # „îți voi spune”: FlowStone is typing
ft("#rep", {"opacity": 0, "height": 0, "paddingTop": 0, "paddingBottom": 0},
   {"opacity": 1, "height": 170, "paddingTop": 16, "paddingBottom": 16, "duration": 0.26, "ease": "back.out(1.5)"}, t_r)
ft("#ty10", {"opacity": 0}, {"opacity": 1, "duration": 0.1}, t_r + 0.1)
for k in range(3):
    ft(f"#ty10 i:nth-child({k + 1})", {"y": 0}, {"y": -8, "duration": 0.14, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, t_r + 0.12 + k * 0.07, ir=False)
sfx("pop.mp3", t_r, 0.22)
t_r1 = T(163) - 0.08                                 # „automatiza”: the answer
st("#ty10", {"display": "none"}, t_r1)
ft("#r1", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "back.out(1.6)"}, t_r1)
sfx("thud.wav", t_r1, 0.28)
to("#rep", {"height": 226, "duration": 0.2}, T(167) - 0.08)
ft("#r2", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.22, "ease": "power3.out"}, T(167) - 0.06)
sfx("pop.mp3", T(167) - 0.06, 0.22)
punch("#rep", T(171) - 0.02, 1.03, 0.1)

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
