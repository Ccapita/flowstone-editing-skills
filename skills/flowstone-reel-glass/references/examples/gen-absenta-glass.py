#!/usr/bin/env python3
"""„Mesajul de absență din WhatsApp Business” (FlowStone, glass, CTA BOT). Two HyperFrames compositions from one script:

cards/index.html  navy plate: split beat (y 280-800) and full beats (phone / chat / CTA in y 250-1190, caption lane ~1300)
wall/index.html   transparent: what sits on the wall BEHIND Codrin in face mode (compose.py puts the person matte on top)
Writes ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html, subprocess
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

WS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))["words"]
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {0: "Ai", 1: "4", 6: "aseară", 13: "niciunul?", 14: "Omul", 19: "văzut", 21: "nu,", 29: "altcineva.", 30: "Dar", 38: "gratuit",
          41: "40", 43: "secunde.", 44: "Intri", 46: "WhatsApp", 49: "Setări,", 53: "Instrumente", 56: "Apeși", 58: "Mesaj",
          60: "absență", 63: "pornești,", 64: "iar", 67: "alege", 68: "În", 69: "afara", 70: "programului", 71: "și", 73: "scrie",
          77: "personalizat.", 78: "Eu,", 82: "scris:", 83: "„Salutare,", 96: "9.”", 97: "Iar", 98: "gata,", 99: "omul",
          106: "degeaba.", 107: "Doar", 112: "cât", 113: "costă", 117: "detalii", 123: "respectiv.", 124: "Asistentul",
          131: "răspunde", 133: "loc,", 134: "întreabă", 136: "nevoie", 140: "chiar", 142: "programează.", 143: "Acum,", 145: "câte",
          147: "necitite", 151: "acum?", 152: "Dacă", 157: "sistem", 161: "scrie", 162: "BOT", 164: "comentarii", 167: "te",
          169: "contacta."}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

EDL = json.load(open("../edit/edl.json"))
JOINS = [r["cut_start"] for r in EDL["ranges"][1:]]
def snap(t, tol=0.12):                # put a mode switch on a jump cut when one is close (hides the cut)
    j = min(JOINS, key=lambda x: abs(x - t)); return j if abs(j - t) <= tol else t
_m = [0.0, snap(T(30) - 0.04), snap(T(44) - 0.06), T(97) - 0.06, T(124) - 0.07, snap(T(143) - 0.06), snap(T(152) - 0.06), TOTAL]
MODES = [(k, round(x, 3), round(y, 3)) for k, x, y in zip(["face", "split", "full", "face", "full", "face", "full"], _m, _m[1:])]
json.dump(MODES, open("../edit/modes.json", "w"))

# ------------------------------------------------------------------ timeline helpers (two documents: main + wall)
class Doc:
    def __init__(s): s.clips, s.js, s.seen = [], [], set()
MAIN, WALL = Doc(), Doc()
D = MAIN
cues = []
def J(o): return json.dumps(o, ensure_ascii=False)
def ft(sel, a, b, t, ir=None):
    """fromTo; every tween after an element's first one gets immediateRender:false (or its FROM state shows from frame 0)."""
    if ir is None and sel in D.seen: ir = False
    D.seen.add(sel)
    if ir is not None: b = {**b, "immediateRender": ir}
    D.js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def to(sel, v, t): D.seen.add(sel); D.js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def st(sel, v, t): D.js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
def clip(cid, s, e, inner, track, cls=""):
    D.clips.append(f'<div class="beat clip {cls}" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">{inner}</div>')
POP_A = {"opacity": 0, "scale": 0.5, "y": 30}
POP_B = {"opacity": 1, "scale": 1, "y": 0, "duration": 0.32, "ease": "back.out(2)"}
def pop(sel, t, s=True, vol=0.26, origin=None):
    a = {**POP_A, "transformOrigin": origin} if origin else POP_A
    ft(sel, a, POP_B, t)
    if s: sfx("pop.mp3", t, vol)
def punch(sel, t, s=1.12, d=0.14):
    ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1, "ease": "power2.out"}, t, ir=False)
def fade(sel, t, d=0.16, o=0): to(sel, {"opacity": o, "duration": d, "ease": "power2.in"}, t)
def esc(s): return html.escape(s)
TILE = '<img src="assets/logos/flowstone.png" class="fstile"/>'
TICKS = ('<svg class="tk" viewBox="0 0 34 20"><path d="M1.5 11.5l5.5 5.5L18.5 4" fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
         '<path d="M12.5 15.2l1.8 1.8L25.8 4" fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
WAB_ICON = ('<svg viewBox="0 0 100 100" class="wabi"><rect width="100" height="100" rx="23" fill="url(#wag)"/>'
            '<path d="M50 20a30 30 0 0 0-25.8 45.2L20 80l15.2-4A30 30 0 1 0 50 20z" fill="#fff"/>'
            '<text x="50" y="62" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="34" fill="#1fa855">B</text></svg>')

# ------------------------------------------------------------------ stopwatch (counts 00:00 -> 00:34 between „secunde” and „gata”)
T_GO, T_STOP, SECS = T(43), T(98), 34
R, C = 150, 2 * 3.14159265 * 150
def stopwatch(pid):
    ang = 40 / 60 * 2 * 3.14159265            # the 40 s goal mark on the ring
    import math
    mx, my = 170 + R * math.sin(ang), 170 - R * math.cos(ang)
    return (f'<div class="sw" id="{pid}"><svg viewBox="0 0 340 340"><circle cx="170" cy="170" r="{R}" class="swbg"/>'
            f'<circle cx="170" cy="170" r="{R}" class="swfg" id="{pid}fg" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90 170 170)"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="13" class="swmk" id="{pid}mk"/></svg>'
            f'<div class="swk"></div><div class="swd" id="{pid}d">00:00</div><span class="swr" id="{pid}r"></span></div>')
def stopwatch_run(pid):
    D.js.append(f"(function(){{const o={{n:0}};const el=document.querySelector('#{pid}d');"
                f"tl.to(o,{{n:{SECS},duration:{T_STOP - T_GO:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{const v=Math.min({SECS},Math.floor(o.n));"
                f"el.textContent='00:'+(v<10?'0':'')+v;}}}},{T_GO:.3f});}})();")
    ft(f"#{pid}fg", {"attr": {"stroke-dashoffset": C}}, {"attr": {"stroke-dashoffset": C * (1 - SECS / 60)}, "duration": T_STOP - T_GO, "ease": "none"}, T_GO)

# ================================================================== MAIN COMPOSITION
D = MAIN
# ------------------------------------------------------------------ 3. split: WhatsApp Business icon + stopwatch mid-left
s, e = MODES[1][1], MODES[1][2]
clip("sp", s, MODES[2][2], f'<div class="wabig" id="wabig">{WAB_ICON}</div>{stopwatch("swm")}', 4)
pop("#wabig", s + 0.04, vol=0.28)
ft("#swm", {"opacity": 0, "x": -60, "scale": 0.9}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.7)"}, s + 0.1)
sfx("whoosh-snap.mp3", s + 0.1, 0.16)
ft("#swmmk", {"attr": {"r": 13}}, {"attr": {"r": 22}, "duration": 0.18, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(41) - 0.03)
ft("#swmmk", {"opacity": 0.45}, {"opacity": 1, "duration": 0.15}, T(41) - 0.03)
sfx("pop.mp3", T(41) - 0.03, 0.2)
ft("#swmr", {"opacity": 0.9, "scale": 0.8}, {"opacity": 0, "scale": 1.5, "duration": 0.45, "ease": "power2.out"}, T_GO)
punch("#swm", T_GO, 1.06, 0.1)
sfx("thud.wav", T_GO, 0.3)
stopwatch_run("swm")
# into full: the icon leaves, the stopwatch shrinks to the left edge (mid height) and keeps running
sF = MODES[2][1]
to("#wabig", {"opacity": 0, "scale": 0.6, "x": 120, "duration": 0.16, "ease": "power2.in"}, sF - 0.1)
to("#swm", {"x": 115 - 300, "y": 960 - 540, "scale": 0.5, "duration": 0.4, "ease": "power3.inOut"}, sF)
fade("#swm", MODES[2][2] - 0.1, 0.1)

# ------------------------------------------------------------------ 4-7. the phone: WhatsApp Business, away message (full)
s, e = MODES[2][1], MODES[2][2]
PW = 790
def bar(w, c="#3a3a3c", h=22): return f'<i class="bar" style="width:{w}px;height:{h}px;background:{c}"></i>'
GLY = {"store": '<path d="M3 9.5h18L19.5 4h-15zM4.5 9.5V20h15V9.5M9.5 20v-5.5h5V20" />',
       "key": '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M18 12v3M21 12v2"/>',
       "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
       "chat": '<path d="M4 5h16v11H9l-5 4z"/>', "bell": '<path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 1.5h-15zM10 20.5h4"/>',
       "cat": '<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/>',
       "hand": '<path d="M7 12V7.5a1.5 1.5 0 0 1 3 0V11V5.5a1.5 1.5 0 0 1 3 0V11V6.5a1.5 1.5 0 0 1 3 0V14a6 6 0 0 1-12 0v-2a1.5 1.5 0 0 1 3 0"/>',
       "moon": '<path d="M19 14.5A7.5 7.5 0 1 1 9.5 5a6 6 0 0 0 9.5 9.5z"/>', "bolt": '<path d="M13 3L5 13.5h6L10 21l8-10.5h-6z"/>',
       "tag": '<path d="M3.5 12.5V4h8.5l8.5 8.5-8.5 8.5z"/><circle cx="8" cy="8.5" r="1.3"/>',
       "upd": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/>', "call": '<path d="M6 4h3l1.5 4-2 1.5a10 10 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16 16 0 0 1 4 6a2 2 0 0 1 2-2z"/>',
       "com": '<circle cx="9" cy="9" r="3"/><circle cx="16" cy="10" r="2.5"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0M14 19a4 4 0 0 1 7 0"/>',
       "gear": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>'}
def gly(k, cls="gl"): return f'<svg viewBox="0 0 24 24" class="{cls}">{GLY[k]}</svg>'
def ico(k, col): return f'<span class="ic" style="background:{col}">{gly(k)}</span>'
STATUS = '<div class="sbar"><b>22:14</b><span class="sbi"><i></i><i></i><i></i><i></i><em></em></span></div>'
NAVBACK = lambda back, title: f'<div class="nav"><span class="nb">‹ {back}</span><b>{title}</b></div>'

# S0 home screen: blurred apps, WhatsApp Business crisp
HOME_COLS, HOME_ROWS = [115, 305, 495, 685], [190, 410, 630]
apps = []
cols = ["#ff9f0a", "#0a84ff", "#ff375f", "#30d158", "#5e5ce6", "#64d2ff", "#ffd60a", "#bf5af2", "#ff453a", "#32ade6", "#ac8e68"]
k = 0
for r, y in enumerate(HOME_ROWS):
    for c, x in enumerate(HOME_COLS):
        if (r, c) == (1, 1):
            apps.append(f'<div class="app wab" id="hwab" style="left:{x - 70}px;top:{y - 70}px">{WAB_ICON}<span>WA Business</span></div>')
        else:
            apps.append(f'<div class="app blr" style="left:{x - 70}px;top:{y - 70}px"><i style="background:{cols[k % len(cols)]}"></i><span>{bar(90, "#8e8e93", 14)}</span></div>'); k += 1
dock = "".join(f'<i style="background:{c}"></i>' for c in ("#30d158", "#0a84ff", "#ff9f0a", "#ff375f"))
S0 = f'<div class="scr home" id="s0">{"".join(apps)}<div class="dock blr">{dock}</div></div>'
# S1 chats
chat_rows = ""
for k, (cl, un) in enumerate([("#5e5ce6", 2), ("#ff9f0a", 1), ("#30d158", 1), ("#64d2ff", 0), ("#ff375f", 0)]):
    y = 260 + k * 118
    badge = f'<span class="unr">{un}</span>' if un else ""
    tcol = ' style="color:#25D366"' if un else ""
    chat_rows += (f'<div class="crow" style="top:{y}px"><span class="cav2 blr" style="background:{cl}"></span>'
                  f'<div class="cl blr">{bar(240 - k * 18, "#d1d1d6", 24)}{bar(380 - k * 30, "#636366", 18)}</div>'
                  f'<div class="cr"><em{tcol}>22:{10 - k:02d}</em>{badge}</div></div>')
TABS = [("upd", "Actualizări"), ("call", "Apeluri"), ("com", "Comunități"), ("chat", "Chaturi"), ("gear", "Setări")]
def tabbar(active):
    return '<div class="tabs">' + "".join(f'<div class="tab{" on" if k == active else ""}">{gly(g, "tg")}<span>{n}</span></div>'
                                           for k, (g, n) in enumerate(TABS)) + '</div>'
S1 = (f'<div class="scr" id="s1"><div class="ttl">Chaturi</div><div class="srch">⌕ Caută</div>{chat_rows}{tabbar(3)}</div>')
# S2 settings
def group(top, rows, rid=""):
    out = f'<div class="grp" style="top:{top}px">'
    for k, (g, col, txt, rgt) in enumerate(rows):
        out += (f'<div class="row" id="{rid}{k}">{ico(g, col) if g else ""}<span class="rt">{txt}</span>'
                f'<span class="rv">{rgt}</span><span class="chev">›</span></div>')
    return out + '</div>'
S2 = (f'<div class="scr" id="s2"><div class="ttl">Setări</div>'
      f'<div class="prof"><span class="cav2 big blr" style="background:#30d158"></span><div class="blr">{bar(300, "#d1d1d6", 30)}{bar(200, "#636366", 20)}</div></div>'
      + group(340, [("store", "#25D366", "Instrumente pentru afaceri", ""), ("key", "#0a84ff", "Cont", ""), ("lock", "#30b0c7", "Confidențialitate", ""),
                    ("chat", "#34c759", "Chaturi", ""), ("bell", "#ff3b30", "Notificări", "")], "s2r") + tabbar(4) + '</div>')
S2_ROW0 = (395, 340 + 50)
# S3 business tools
S3 = (f'<div class="scr" id="s3">{NAVBACK("Setări", "Instrumente pentru afaceri")}'
      f'<div class="sec" style="top:150px">AFACEREA TA</div>'
      + group(192, [("store", "#25D366", "Profil de afaceri", ""), ("cat", "#ff9f0a", "Catalog", "")])
      + f'<div class="sec" style="top:420px">MESAJE</div>'
      + group(462, [("hand", "#0a84ff", "Mesaj de întâmpinare", ""), ("moon", "#5e5ce6", "Mesaj de absență", ""),
                    ("bolt", "#ff9f0a", "Răspunsuri rapide", ""), ("tag", "#30d158", "Etichete", "")], "s3r") + '</div>')
S3_AWAY = (395, 462 + 100 + 50)
# S4 away message
S4 = (f'<div class="scr" id="s4">{NAVBACK("Înapoi", "Mesaj de absență")}'
      f'<div class="grp" style="top:160px"><div class="row tall" id="s4sw"><span class="rt">Trimite mesaj de absență</span>'
      f'<span class="ios" id="ios"><i id="iosk"></i></span></div></div>'
      f'<div class="dim" id="s4dim"><div class="sec" style="top:310px">MESAJ</div>'
      f'<div class="grp" style="top:352px"><div class="row msgbox" id="s4msg"><span class="ph2">Scrie mesajul de absență</span></div></div>'
      f'<div class="grp" style="top:540px"><div class="row two" id="s4prog"><div><span class="rt">Programează</span>'
      f'<span class="rs" id="pv0">Întotdeauna</span><span class="rs" id="pv1" style="display:none">În afara programului de lucru</span></div><span class="chev">›</span></div>'
      f'<div class="row two"><div><span class="rt">Destinatari</span><span class="rs">Toți</span></div><span class="chev">›</span></div></div></div></div>')
S4_SW, S4_MSG, S4_PROG = (690, 160 + 55), (395, 352 + 70), (395, 540 + 62)
# S5 schedule options
OPTS = ["Întotdeauna", "Program personalizat", "În afara programului de lucru"]
S5 = (f'<div class="scr" id="s5">{NAVBACK("Înapoi", "Programează")}<div class="grp" style="top:170px">'
      + "".join(f'<div class="row opt" id="s5r{k}"><span class="rt">{o}</span><span class="ck" id="ck{k}">✓</span></div>' for k, o in enumerate(OPTS))
      + '</div></div>')
S5_OPT3 = (395, 170 + 2 * 110 + 55)
# S6 message editor + keyboard
KEYS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
kb = ('<div class="kb" id="kb">' + "".join(f'<div class="kr r{k}">' + "".join(f'<i>{c}</i>' for c in row) + '</div>' for k, row in enumerate(KEYS))
      + '<div class="kr r3"><i class="w2">123</i><i class="sp">spațiu</i><i class="w2">↵</i></div></div>')
S6 = (f'<div class="scr" id="s6"><div class="nav"><span class="nb">Anulează</span><b>Mesaj</b><span class="sv" id="save">Salvează</span></div>'
      f'<div class="ed"><span id="mtx"></span><span class="cur2">|</span></div>{kb}</div>')
S6_SAVE = (690, 98)
clip("phone", s, e,
     f'<div class="ph fsedge abs" id="ph">{S0}{S1}{S2}{S3}{S4}{S5}{S6}{STATUS}'
     f'<div class="fg" id="fg"><span class="fgr" id="fgr"></span></div></div>', 3)
ft("#ph", {"opacity": 0, "y": 80, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s + 0.06)
sfx("whoosh-snap.mp3", s, 0.18)
# finger: an iOS touch dot that glides to each target, presses, ripples
FG = 42
def fg_to(x, y, t, d=0.28): to("#fg", {"x": x - FG, "y": y - FG, "duration": d, "ease": "power2.inOut"}, t)
def tapat(x, y, t, row=None, vol=0.42):
    fg_to(x, y, t - 0.3)
    ft("#fg", {"scale": 1}, {"scale": 0.78, "duration": 0.08, "yoyo": True, "repeat": 1, "ease": "power2.out"}, t - 0.02, ir=False)
    ft("#fgr", {"opacity": 0.8, "scale": 0.6}, {"opacity": 0, "scale": 2.2, "duration": 0.4, "ease": "power2.out"}, t, ir=False)
    if row: ft(row, {"backgroundColor": "#3a3a3c"}, {"backgroundColor": "#1c1c1e", "duration": 0.35, "ease": "power1.in"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, vol)
st("#fg", {"x": 600 - FG, "y": 860 - FG}, 0)
ft("#fg", {"opacity": 0}, {"opacity": 1, "duration": 0.15}, s + 0.1)
def push(new, old, t):
    ft(new, {"x": PW}, {"x": 0, "duration": 0.32, "ease": "power3.out"}, t)
    ft(old, {"x": 0}, {"x": -240, "duration": 0.32, "ease": "power3.out"}, t)
    sfx("whoosh-snap.mp3", t, 0.1)
# „Intri pe WhatsApp Business” -> the app opens from its icon
hx, hy = HOME_COLS[1], HOME_ROWS[1]
tapat(hx, hy, T(46) + 0.02)
punch("#hwab", T(46) + 0.02, 0.88, 0.08)
ft("#s1", {"x": 0, "scale": 0.16, "opacity": 0, "transformOrigin": f"{hx}px {hy}px"},
   {"scale": 1, "opacity": 1, "duration": 0.34, "ease": "power3.out"}, T(46) + 0.1)
# „la Setări” -> settings tab
tx = 79 + 4 * 158
tapat(tx, 885, T(49))
ft("#s2", {"x": 0, "opacity": 0}, {"opacity": 1, "duration": 0.12}, T(49) + 0.04)
# „Instrumente pentru afaceri”
tapat(*S2_ROW0, T(53), "#s2r0")
push("#s3", "#s2", T(53) + 0.08)
# „Apeși pe Mesaj de absență”
tapat(*S3_AWAY, T(58), "#s3r1")
push("#s4", "#s3", T(58) + 0.08)
# „și îl pornești” -> the switch turns green, the rest of the screen wakes up
tapat(*S4_SW, T(63))
ft("#ios", {"backgroundColor": "#39393d"}, {"backgroundColor": "#25D366", "duration": 0.2}, T(63) + 0.03)
ft("#iosk", {"x": 0}, {"x": 40, "duration": 0.2, "ease": "power2.out"}, T(63) + 0.03)
ft("#s4dim", {"opacity": 0.4}, {"opacity": 1, "duration": 0.25}, T(63) + 0.08)
# „vei alege În afara programului” -> schedule list, the third option
tapat(*S4_PROG, T(67), "#s4prog")
push("#s5", "#s4", T(67) + 0.08)
tapat(*S5_OPT3, T(69), "#s5r2")
st("#ck0", {"opacity": 0}, T(69) + 0.05)
ft("#ck2", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(3)"}, T(69) + 0.05)
sfx("pop.mp3", T(69) + 0.05, 0.2)
T_BACK = T(70) + 0.5                      # back to the away screen, the schedule now reads „În afara programului de lucru”
ft("#s5", {"x": 0}, {"x": PW, "duration": 0.3, "ease": "power3.out"}, T_BACK)
ft("#s4", {"x": -240}, {"x": 0, "duration": 0.3, "ease": "power3.out"}, T_BACK)
st("#pv0", {"display": "none"}, T_BACK); st("#pv1", {"display": "block"}, T_BACK)
fg_to(S4_PROG[0] + 150, S4_PROG[1] + 40, T_BACK - 0.05, 0.25)
sfx("whoosh-snap.mp3", T_BACK, 0.1)
punch("#pv1", T_BACK + 0.3, 1.06, 0.12)
# „și vei scrie un mesaj” -> the editor with the keyboard
tapat(*S4_MSG, T(73), "#s4msg")
push("#s6", "#s4", T(73) + 0.08)
ft("#kb", {"y": 400}, {"y": 0, "duration": 0.34, "ease": "power3.out"}, T(73) + 0.12)
fg_to(560, 700, T(73) + 0.35, 0.3)
to("#fg", {"opacity": 0, "duration": 0.15}, T(73) + 0.45)
# the message types itself in sync with the voice („Salutare, … la ora 9.”)
MSG = "Salutare, mersi mult de mesaj, o să ne auzim mâine dimineață la ora 9."
kf, pos = [], 0
for i in range(83, 97):
    wtxt = WS[i]["text"].strip("„”")
    j = MSG.index(wtxt, pos); pos = j + len(wtxt)
    end_c = pos + (1 if pos < len(MSG) and MSG[pos] == " " else 0)
    t0 = T(i); t1 = min(T(i + 1) - 0.02, t0 + 0.06 * len(wtxt) + 0.08) if i < 96 else t0 + 0.16   # „9.” done before „Salvează”
    kf += [[round(t0, 3), j], [round(t1, 3), end_c]]
D.js.append(f"(function(){{const K={J(kf)};const s={J(MSG)};const el=document.querySelector('#mtx');const o={{n:0}};"
            f"tl.to(o,{{n:1,duration:{kf[-1][0] - kf[0][0] + 0.05:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{const t=tl.time();let c=0;"
            f"for(let k=0;k<K.length;k++){{if(t>=K[k][0]){{c=K[k][1];if(k+1<K.length&&t<K[k+1][0]){{const a=K[k],b=K[k+1];c=Math.round(a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]));}}}}}}"
            f"el.textContent=s.slice(0,c);}}}},{kf[0][0] - 0.01:.3f});}})();")
for a, b in zip(kf[::2], kf[1::2]):
    n = max(1, b[1] - a[1]); dt = (b[0] - a[0]) / n
    for q in range(0, n, 2): sfx("caption-mouse-down.wav", a[0] + q * dt, 0.07)
# „9.” -> Salvează
to("#fg", {"opacity": 1, "duration": 0.1}, T(96) - 0.25)
tapat(*S6_SAVE, T(96) + 0.16)
ft("#save", {"scale": 1}, {"scale": 1.15, "duration": 0.08, "yoyo": True, "repeat": 1}, T(96) + 0.16, ir=False)

# ------------------------------------------------------------------ 10. the assistant answers on the spot and books the day (full)
s, e = MODES[4][1], MODES[4][2]
def ob(bid, txt, tm, ticks="grey", top=0):        # grey + blue tick spans; the swap is a display set (GSAP 3 has no className)
    g, b = ("", ' style="display:none"') if ticks == "grey" else (' style="display:none"', "")
    return (f'<div class="wb2 out" id="{bid}" style="top:{top}px"><span>{esc(txt)}</span><em>{tm}'
            f'<span class="tks grey" id="{bid}tg"{g}>{TICKS}</span><span class="tks blue" id="{bid}tb"{b}>{TICKS}</span></em></div>')
def ib(bid, txt, tm, top=0, extra=""):
    return f'<div class="wb2 in" id="{bid}" style="top:{top}px"><span>{txt}</span><em>{tm}</em>{extra}</div>'
CH = [  # (id, top) inside the scrolling body
    ("q1", 30), ("a1", 160), ("btns", 440), ("q2", 560), ("a2", 690), ("a3", 920)]
Y = dict(CH)
days = "".join(f'<span class="day" id="d{k}"><b class="dgr" id="d{k}g"></b><span>{d}</span></span>' for k, d in enumerate(["Mi 21", "Jo 22", "Vi 23"]))
body = (ob("q1", "Cât costă?", "22:16", "grey", Y["q1"])
        + ib("a1", "Sunt asistentul virtual al firmei 👋 Depinde de serviciu. Ce te interesează?", "22:16", Y["a1"])
        + f'<div class="qbtns" id="btns" style="top:{Y["btns"]}px"><span id="b0">Programare</span><span id="b1">Ofertă</span><span id="b2">Altceva</span></div>'
        + ob("q2", "Programare", "22:16", "blue", Y["q2"])
        + ib("a2", "Ce zi îți convine?", "22:16", Y["a2"], f'<div class="days">{days}</div>')
        + ib("a3", "✓ Gata! Te-am programat joi, la 10:00.", "22:17", Y["a3"]))
clip("bot", s, e,
     f'<div class="wawin fsedge abs" id="bwin"><div class="wah"><span class="back">‹</span><span class="cav ent">{gly("store", "cg")}</span>'
     f'<div class="wahn"><b>Firma ta</b><i id="onl">online</i><i id="typ" style="display:none">scrie…</i></div></div>'
     f'<div class="wabv"><div class="wabd" id="wabd">{body}</div></div>'
     f'<div class="wain"><span class="waf">Mesaj</span></div><div class="fg" id="fg2"><span class="fgr" id="fg2r"></span></div></div>', 5)
ft("#bwin", {"opacity": 0, "y": 80, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s)
sfx("whoosh-snap.mp3", s, 0.16)
def bub(sel, t, side, vol=0.26):
    ft(sel, {"opacity": 0, "scale": 0.6, "y": 30, "transformOrigin": "100% 100%" if side == "out" else "0% 100%"},
       {"opacity": 1, "scale": 1, "y": 0, "duration": 0.26, "ease": "back.out(2)"}, t)
    sfx("pop.mp3", t, vol)
bub("#q1", s + 0.12, "out")
# „îi răspunde pe loc” -> blue ticks + the answer, no waiting
t_a = T(131) - 0.06
st("#q1tg", {"display": "none"}, t_a); st("#q1tb", {"display": "inline-block"}, t_a)
ft("#q1tb", {"scale": 1}, {"scale": 1.35, "duration": 0.1, "yoyo": True, "repeat": 1}, t_a)
bub("#a1", t_a + 0.08, "in", 0.3)
# „întreabă ce nevoie are” -> reply buttons
for k in range(3):
    ft(f"#b{k}", {"opacity": 0, "y": 20, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.22, "ease": "back.out(2)"}, T(134) + 0.05 + k * 0.08)
    sfx("pop.mp3", T(134) + 0.05 + k * 0.08, 0.14)
to("#wabd", {"y": -150, "duration": 0.35, "ease": "power2.inOut"}, T(134))
# the client taps „Programare”
F2 = 42
st("#fg2", {"x": 520 - F2, "y": 900 - F2}, 0)
ft("#fg2", {"opacity": 0}, {"opacity": 1, "duration": 0.12}, T(136) - 0.45)
to("#fg2", {"x": 185 - F2, "y": 120 + Y["btns"] + 45 - 150 - F2, "duration": 0.3, "ease": "power2.inOut"}, T(136) - 0.35)
ft("#fg2r", {"opacity": 0.8, "scale": 0.6}, {"opacity": 0, "scale": 2.2, "duration": 0.4, "ease": "power2.out"}, T(136) - 0.02, ir=False)
ft("#b0", {"backgroundColor": "rgba(37,211,102,0.0)"}, {"backgroundColor": "rgba(37,211,102,0.25)", "duration": 0.12, "yoyo": True, "repeat": 1}, T(136) - 0.02, ir=False)
sfx("caption-mouse-down.wav", T(136) - 0.02, 0.4)
bub("#q2", T(136) + 0.2, "out", 0.22)
to("#wabd", {"y": -420, "duration": 0.35, "ease": "power2.inOut"}, T(140) - 0.1)
bub("#a2", T(140) - 0.02, "in", 0.28)
# „și îl chiar și programează” -> Thursday lights up, booked
to("#fg2", {"x": 315 - F2, "y": 520 - F2, "duration": 0.28, "ease": "power2.inOut"}, T(142) - 0.32)
ft("#fg2r", {"opacity": 0.8, "scale": 0.6}, {"opacity": 0, "scale": 2.2, "duration": 0.4, "ease": "power2.out"}, T(142) - 0.02, ir=False)
sfx("caption-mouse-down.wav", T(142) - 0.02, 0.4)
ft("#d1g", {"opacity": 0}, {"opacity": 1, "duration": 0.18}, T(142))
punch("#d1", T(142), 1.1, 0.12)
to("#fg2", {"opacity": 0, "duration": 0.15}, T(142) + 0.25)
to("#wabd", {"y": -560, "duration": 0.3, "ease": "power2.inOut"}, T(142) + 0.22)
bub("#a3", T(142) + 0.3, "in", 0.2)
sfx("ding.wav", T(142) + 0.3, 0.3)

# ------------------------------------------------------------------ 12. CTA: the assistant chat (mini) -> IG comments typing BOT -> DM
s, e = MODES[6][1], TOTAL
DM = "Salut! 👋 Ca să-ți spun cum ar arăta un asistent ca acesta pentru afacerea ta, spune-mi…"
clip("cta", s, e,
     f'<div class="mchat fsedge abs" id="mchat"><div class="mch"><span class="cav ent sm">{gly("store", "cg")}</span><b>Firma ta</b><i>online</i></div>'
     f'<div class="mcb"><div class="mb out">Cât costă?</div><div class="mb in">Sunt asistentul virtual al firmei 👋</div>'
     f'<div class="mb in g">✓ Te-am programat joi, la 10:00.</div></div></div>'
     f'<div class="dmn ui" id="dmn">{TILE}<div><b>flowstoneagy</b><p>{esc(DM)}</p></div><i>acum</i></div>'
     f'<div class="igs ui" id="igs"><div class="igbar"></div><div class="igt">Comentarii</div>'
     f'<div class="igc new" id="ign"><span class="av g1 sm">T</span><div><b>tu</b><p>BOT</p></div><i>♡</i></div>'
     f'<div class="igold" id="igold"><div class="igc"><span class="av g0 sm">A</span><div><b>andrei.service</b><p>Asta îmi trebuia 🔥</p></div><i>♡</i></div>'
     f'<div class="igc"><span class="av g2 sm">M</span><div><b>maria.salon</b><p>Merge și pe Instagram?</p></div><i>♡</i></div></div>'
     f'<div class="igin"><span class="av g1 sm">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span>'
     f'<span id="igtx" class="on"></span><span class="cur" id="igcur">▍</span></div>'
     f'<b class="post" id="post">Postează</b><span class="rip" id="rp4"></span></div></div>', 6)
ft("#mchat", {"opacity": 0, "y": 60, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.6)"}, s + 0.04)
sfx("whoosh-snap.mp3", s + 0.04, 0.16)
punch("#mchat", T(157) - 0.04, 1.05, 0.14)
to("#mchat", {"y": -330, "scale": 0.72, "duration": 0.36, "ease": "power3.inOut"}, T(161) - 0.14)
ft("#igs", {"y": 1450}, {"y": 0, "duration": 0.38, "ease": "power3.out"}, T(161) - 0.12)
sfx("whoosh-snap.mp3", T(161) - 0.12, 0.22)
st("#igph", {"display": "none"}, T(162) - 0.06)
D.js.append(f"(function(){{const o={{n:0}};const el=document.querySelector('#igtx');const s='BOT';"
            f"tl.to(o,{{n:3,duration:0.3,ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{T(162) - 0.05:.3f});}})();")
for q in range(3): sfx("caption-mouse-down.wav", T(162) - 0.05 + q * 0.1, 0.12)
ft("#post", {"opacity": 0.4}, {"opacity": 1, "duration": 0.12}, T(162) + 0.26)
ft("#rp4", {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.6, "duration": 0.45, "ease": "power2.out"}, T(164) - 0.02)
sfx("caption-mouse-down.wav", T(164) - 0.02, 0.45)
ft("#ign", {"opacity": 0, "x": -50, "scale": 0.9}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(164) + 0.08)
st("#igtx", {"display": "none"}, T(164) + 0.1); st("#igph", {"display": "inline"}, T(164) + 0.1)
ft("#igold", {"y": -114}, {"y": 0, "duration": 0.3, "ease": "power3.out"}, T(164) + 0.08)
sfx("ding.wav", T(164) + 0.08, 0.32)
to("#mchat", {"opacity": 0, "y": -340, "duration": 0.16}, T(167) - 0.12)
ft("#dmn", {"opacity": 0, "y": -140}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "back.out(1.6)"}, T(167) - 0.04)
sfx("ding.wav", T(167) - 0.04, 0.35)
punch("#dmn", T(169), 1.04, 0.14)
for k in range(1, len(MODES)):        # mode-change whooshes (full <-> split slides)
    if {MODES[k - 1][0], MODES[k][0]} == {"full", "split"}: sfx("whoosh-snap.mp3", MODES[k][1], 0.14)

# ================================================================== WALL COMPOSITION (behind Codrin, face mode only)
D = WALL
# ------------------------------------------------------------------ 1. hook: giant unread badge „4” -> „DE ASEARĂ”
s, e = 0.0, MODES[0][2]
clip("w1", s, e,
     f'<div class="wbdg" id="wbdg"><span class="wn">4</span><span class="wring" id="wring"></span></div>'
     f'<div class="wtxt" id="wtxt">DE ASEARĂ</div>'
     f'<div class="wticks" id="wticks"><svg viewBox="0 0 34 20"><path d="M1.5 11.5l5.5 5.5L18.5 4"/><path d="M12.5 15.2l1.8 1.8L25.8 4"/></svg></div>', 1)
ft("#wbdg", {"scale": 0.86}, {"scale": 1, "duration": 0.25, "ease": "power2.out"}, 0.0)
ft("#wbdg", {"scale": 1}, {"scale": 1.18, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(1) - 0.03)
ft("#wring", {"opacity": 0.9, "scale": 0.9}, {"opacity": 0, "scale": 1.7, "duration": 0.5, "ease": "power2.out"}, T(1) - 0.03)
sfx("pop.mp3", T(1) - 0.03, 0.34)
ft("#wtxt", {"opacity": 0, "y": 60, "scale": 1.25}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "back.out(1.6)"}, T(6) - 0.04)
sfx("thud.wav", T(6) - 0.04, 0.34)
ft("#wbdg", {"rotation": -7}, {"rotation": 7, "duration": 0.05, "yoyo": True, "repeat": 7, "ease": "none"}, T(13), ir=False)
to("#wbdg", {"rotation": 0, "duration": 0.05}, T(13) + 0.4)
# 2. „Omul nu știe dacă l-ai văzut” -> the badge becomes two grey ticks; „altcineva” -> they slide away
to("#wbdg", {"scale": 0.3, "opacity": 0, "duration": 0.18, "ease": "power2.in"}, T(14) - 0.08)
to("#wtxt", {"opacity": 0, "y": 40, "duration": 0.18, "ease": "power2.in"}, T(14) - 0.08)
ft("#wticks", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2)"}, T(14) + 0.06)
sfx("pop.mp3", T(14) + 0.06, 0.28)
for i in (19, 21):
    ft("#wticks", {"scale": 1}, {"scale": 1.12, "duration": 0.13, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(i) - 0.03, ir=False)
to("#wticks", {"x": 1100, "rotation": 8, "duration": 0.42, "ease": "power3.in"}, T(29))
sfx("whoosh-snap.mp3", T(29), 0.2)

# ------------------------------------------------------------------ 8-9. „gata” stops the clock; the reply lands; the questions stay grey
s, e = MODES[3][1], MODES[3][2]
clip("w2", s, e,
     f'<div class="wsw" id="wsw">{stopwatch("sww")}</div>'
     f'<div class="wch">'
     f'<div class="wb3 out" id="c1"><span>Bună seara! Sunteți deschiși?</span><em>22:14<span class="tks grey">{TICKS}</span></em></div>'
     f'<div class="wb3 in" id="c2"><span>Salutare, mersi mult de mesaj, o să ne auzim mâine dimineață la ora 9.</span><em>22:14</em></div>'
     f'<div class="wb3 out" id="c3"><span>Cât costă?</span><em>22:16<span class="tks grey">{TICKS}</span></em></div>'
     f'<div class="wb3 out" id="c4"><span>Și ce include?</span><em>22:16<span class="tks grey">{TICKS}</span></em></div></div>', 1)
stopwatch_run("sww")
ft("#wsw", {"opacity": 0, "scale": 0.7}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "back.out(2)"}, s)
ft("#sww", {"scale": 1}, {"scale": 1.12, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T_STOP, ir=False)
ft("#swwr", {"opacity": 0.9, "scale": 0.8}, {"opacity": 0, "scale": 1.6, "duration": 0.5, "ease": "power2.out"}, T_STOP)
ft("#swwd", {"color": "#ffffff"}, {"color": "#5ED3E6", "duration": 0.15}, T_STOP)
sfx("ding.wav", T_STOP, 0.36)
to("#wsw", {"opacity": 0, "scale": 0.6, "y": -60, "duration": 0.22, "ease": "power2.in"}, T(99) - 0.16)
def wbub(sel, t, side, vol=0.26):
    ft(sel, {"opacity": 0, "scale": 0.6, "y": 30, "transformOrigin": "100% 100%" if side == "out" else "0% 100%"},
       {"opacity": 1, "scale": 1, "y": 0, "duration": 0.28, "ease": "back.out(2)"}, t)
    sfx("pop.mp3", t, vol)
wbub("#c1", T(99) - 0.02, "out")
wbub("#c2", T(100) + 0.1, "in", 0.3)
# „cât costă” / „detalii”: the first two step back, the new questions get only grey ticks
to("#c1", {"opacity": 0, "y": -80, "duration": 0.25, "ease": "power2.in"}, T(112) - 0.2)
to("#c2", {"opacity": 0.35, "y": -170, "scale": 0.86, "duration": 0.3, "ease": "power2.inOut"}, T(112) - 0.2)
wbub("#c3", T(112) - 0.02, "out", 0.3)
wbub("#c4", T(117) - 0.02, "out", 0.3)
for sel in ("#c3", "#c4"):
    ft(f"{sel} .tks", {"scale": 1}, {"scale": 1.4, "duration": 0.14, "yoyo": True, "repeat": 3, "ease": "power2.out"}, T(123) - 0.1, ir=False)

# ------------------------------------------------------------------ 11. „câte mesaje necitite ai tu?” -> the badge is back, with „?”
s, e = MODES[5][1], MODES[5][2]
clip("w3", s, e, '<div class="wbdg" id="wbdg2"><span class="wn">?</span><span class="wring" id="wring2"></span></div>', 1)
ft("#wbdg2", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.32, "ease": "back.out(2)"}, s + 0.04)
sfx("pop.mp3", s + 0.04, 0.3)
ft("#wbdg2", {"scale": 1}, {"scale": 1.16, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(147) - 0.04, ir=False)
ft("#wring2", {"opacity": 0.9, "scale": 0.9}, {"opacity": 0, "scale": 1.7, "duration": 0.5, "ease": "power2.out"}, T(147) - 0.04)
sfx("thud.wav", T(147) - 0.04, 0.26)

# ================================================================== background + CSS + write both pages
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
.ui,.ui *,.ph,.ph *,.wawin,.wawin *,.mchat,.mchat *,.wb3,.wb3 *{font-family:-apple-system,"SF Pro Text","Helvetica Neue",system-ui,sans-serif}
.cur{color:%A%;animation:blink 1s steps(1) infinite;font-weight:300}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:64px;height:64px;font-size:30px;flex:none}
.av.g0{background:linear-gradient(135deg,#19E4F8,#3C6CF0)}.av.g1{background:linear-gradient(135deg,#3C6CF0,#8828DE)}.av.g2{background:linear-gradient(135deg,#ff8a5c,#ff5470)}
.av.sm{width:58px;height:58px;font-size:24px}
.blr{filter:blur(7px)}
.bar{display:block;border-radius:12px}
/* stopwatch */
.sw{position:absolute;left:130px;top:370px;width:340px;height:340px}
.sw svg{position:absolute;inset:0;width:340px;height:340px}
.swbg{fill:#121a2a;stroke:rgba(255,255,255,0.10);stroke-width:18}
.swfg{fill:none;stroke:url(#fsg);stroke-width:18;stroke-linecap:round}
.swmk{fill:#5ED3E6;opacity:0.45;filter:drop-shadow(0 0 10px #5ED3E6)}
.swk{position:absolute;left:150px;top:-26px;width:40px;height:30px;border-radius:8px;background:#2a3348}
.swd{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:84px;font-weight:900;letter-spacing:-2px;font-variant-numeric:tabular-nums}
.swr{position:absolute;inset:0;border-radius:50%;border:8px solid %A%;opacity:0}
.wabig{position:absolute;left:640px;top:400px;width:280px;height:280px;filter:drop-shadow(0 30px 60px rgba(0,0,0,0.5)) drop-shadow(0 0 60px rgba(37,211,102,0.25))}
.wabig svg,.app.wab svg{width:100%;height:100%}
/* phone */
.ph{position:absolute;left:220px;top:250px;width:790px;height:940px;border-radius:56px;background:#000;overflow:hidden;box-shadow:0 40px 100px rgba(0,0,0,0.6),0 0 90px rgba(60,108,240,0.18)}
.scr{position:absolute;inset:0;background:#000;transform:translateX(790px)}
#s0{transform:none}
.sbar{position:absolute;left:0;right:0;top:0;height:56px;display:flex;align-items:center;justify-content:space-between;padding:0 44px;z-index:20;font-size:26px}
.sbi{display:flex;gap:4px;align-items:flex-end}.sbi i{width:6px;background:#fff;border-radius:2px}
.sbi i:nth-child(1){height:8px}.sbi i:nth-child(2){height:12px}.sbi i:nth-child(3){height:16px}.sbi i:nth-child(4){height:20px}
.sbi em{width:44px;height:22px;border:2px solid #fff;border-radius:7px;margin-left:12px;background:linear-gradient(90deg,#fff 70%,transparent 70%);background-clip:content-box;padding:2px}
.home{background:radial-gradient(500px 500px at 20% 10%,#2d3f7a,transparent 70%),radial-gradient(600px 600px at 90% 90%,#5a2a7a,transparent 70%),#0d1224}
.app{position:absolute;width:140px;display:flex;flex-direction:column;align-items:center;gap:12px}
.app i{display:block;width:140px;height:140px;border-radius:32px}
.app span{font-size:22px;color:#fff;white-space:nowrap}
.app.wab{width:140px}.app.wab svg{width:140px;height:140px;filter:drop-shadow(0 0 28px rgba(37,211,102,0.55))}
.dock{position:absolute;left:30px;right:30px;bottom:24px;height:170px;border-radius:44px;background:rgba(255,255,255,0.14);display:flex;align-items:center;justify-content:space-around}
.dock i{width:130px;height:130px;border-radius:30px}
.ttl{position:absolute;left:36px;top:76px;font-size:66px;font-weight:800;letter-spacing:-1px}
.srch{position:absolute;left:30px;right:30px;top:170px;height:66px;border-radius:18px;background:#1c1c1e;color:#8e8e93;font-size:30px;display:flex;align-items:center;padding:0 22px}
.crow{position:absolute;left:30px;right:30px;height:110px;display:flex;align-items:center;gap:22px}
.cav2{width:86px;height:86px;border-radius:50%;flex:none}.cav2.big{width:110px;height:110px}
.cl{display:flex;flex-direction:column;gap:14px;flex:1}
.cr{display:flex;flex-direction:column;align-items:flex-end;gap:12px}.cr em{font-style:normal;font-size:22px;color:#8e8e93}
.unr{min-width:40px;height:40px;border-radius:20px;background:#25D366;color:#000;font-size:24px;font-weight:800;display:flex;align-items:center;justify-content:center;padding:0 10px}
.tabs{position:absolute;left:0;right:0;bottom:0;height:110px;background:#121212;border-top:1px solid #2c2c2e;display:flex}
.tab{width:158px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;color:#8e8e93;font-size:19px}
.tab.on{color:#25D366}
.tg{width:36px;height:36px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}
.prof{position:absolute;left:30px;right:30px;top:170px;height:150px;border-radius:22px;background:#1c1c1e;display:flex;align-items:center;gap:24px;padding:0 24px}
.prof>div{display:flex;flex-direction:column;gap:16px}
.grp{position:absolute;left:30px;right:30px;border-radius:22px;background:#1c1c1e;overflow:hidden}
.row{position:relative;height:100px;display:flex;align-items:center;gap:22px;padding:0 26px;font-size:36px;background:#1c1c1e}
.row+.row::before{content:"";position:absolute;left:96px;right:0;top:0;height:1px;background:#38383a}
.row .rt{flex:1;white-space:nowrap}.row .rv{color:#8e8e93;font-size:30px}.chev{color:#5a5a5f;font-size:46px;margin-top:-6px}
.ic{width:52px;height:52px;border-radius:12px;display:flex;align-items:center;justify-content:center;flex:none}
.gl{width:34px;height:34px;fill:none;stroke:#fff;stroke-width:1.9;stroke-linejoin:round;stroke-linecap:round}
.nav{position:absolute;left:0;right:0;top:56px;height:84px;display:flex;align-items:center;justify-content:center;font-size:32px}
.nav b{font-size:34px}.nb{position:absolute;left:24px;color:#25D366;font-size:34px}
.sv{position:absolute;right:30px;color:#25D366;font-weight:700;font-size:34px}
.sec{position:absolute;left:58px;font-size:24px;color:#8e8e93;letter-spacing:1px}
.row.tall{height:110px}
.ios{position:relative;width:96px;height:56px;border-radius:28px;background:#39393d;flex:none}
.ios i{position:absolute;left:4px;top:4px;width:48px;height:48px;border-radius:50%;background:#fff;box-shadow:0 3px 8px rgba(0,0,0,0.3)}
.dim{position:absolute;inset:0;opacity:0.4}
.msgbox{height:140px;align-items:flex-start;padding-top:26px}.ph2{color:#636366;font-size:34px}
.row.two{height:124px}.row.two>div{flex:1;display:flex;flex-direction:column;gap:8px}.rs{display:block;color:#8e8e93;font-size:30px}
#pv1{color:#25D366}
.row.opt{height:110px}.ck{color:#25D366;font-size:42px;font-weight:800}#ck1,#ck2{opacity:0}
.ed{position:absolute;left:30px;right:30px;top:160px;height:400px;border-radius:22px;background:#1c1c1e;padding:28px 30px;font-size:44px;line-height:1.32;color:#fff}
.cur2{color:#25D366;animation:blink 1s steps(1) infinite;font-weight:300;margin-left:2px}
.kb{position:absolute;left:0;right:0;bottom:0;height:380px;background:#1f1f21;padding:18px 8px 0;display:flex;flex-direction:column;gap:16px}
.kr{display:flex;justify-content:center;gap:9px}.kr i{width:68px;height:72px;border-radius:12px;background:#5c5c60;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:32px}
.kr.r3 i.w2{width:120px;background:#3a3a3c;font-size:24px}.kr.r3 i.sp{width:430px;font-size:26px}
.fg{position:absolute;left:0;top:0;width:84px;height:84px;border-radius:50%;background:rgba(255,255,255,0.32);border:3px solid rgba(255,255,255,0.75);box-shadow:0 6px 20px rgba(0,0,0,0.35);z-index:30;opacity:0}
.fgr{position:absolute;inset:-3px;border-radius:50%;border:4px solid #fff;opacity:0}
/* assistant chat */
.wawin{position:absolute;left:70px;right:70px;top:250px;height:940px;border-radius:44px;background:#0b141a;overflow:hidden;box-shadow:0 40px 100px rgba(0,0,0,0.55),0 0 90px rgba(60,108,240,0.18)}
.wah{position:relative;height:120px;background:#1f2c33;display:flex;align-items:center;gap:20px;padding:0 30px;z-index:3}
.wah .back{font-size:66px;color:#e9edef;font-weight:300;margin-top:-10px}
.cav{width:80px;height:80px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none}
.cav.ent{background:linear-gradient(135deg,#19E4F8,#3C6CF0 52%,#8828DE)}.cav.ent.sm{width:60px;height:60px}
.cg{width:44px;height:44px;fill:none;stroke:#fff;stroke-width:1.9;stroke-linejoin:round}
.cav.sm .cg{width:34px;height:34px}
.wahn b{display:block;font-size:38px;color:#e9edef}.wahn i{font-style:normal;font-size:26px;color:#8696a0}
.wabv{position:absolute;left:0;right:0;top:120px;bottom:120px;overflow:hidden}
.wabd{position:absolute;left:0;right:0;top:0;height:1400px}
.wb2{position:absolute;max-width:76%;border-radius:30px;padding:18px 26px 44px;font-size:44px;line-height:1.26;color:#e9edef}
.wb2.out{right:28px;background:#005c4b;border-top-right-radius:8px}.wb2.in{left:28px;background:#1f2c33;border-top-left-radius:8px}
.wb2 em,.wb3 em{position:absolute;right:22px;bottom:9px;font-style:normal;font-size:22px;color:rgba(233,237,239,0.6);display:flex;align-items:center;gap:6px}
.tks{display:inline-block;width:34px;height:20px}.tk{width:34px;height:20px}
.tks.grey .tk path{stroke:#8696a0}.tks.blue .tk path{stroke:#53bdeb}
.qbtns{position:absolute;left:28px;display:flex;gap:14px}
.qbtns span{border:2px solid #25D366;color:#25D366;border-radius:40px;padding:14px 28px;font-size:36px;font-weight:600;background:rgba(37,211,102,0)}
.days{display:flex;gap:14px;margin-top:18px}
.day{position:relative;border-radius:26px;padding:14px 26px;font-size:36px;font-weight:700;background:#2a3942;color:#e9edef;overflow:hidden}
.day span{position:relative}.dgr{position:absolute;inset:0;background:%GRAD%;opacity:0}
.wain{position:absolute;left:24px;right:24px;bottom:22px;height:86px;border-radius:43px;background:#1f2c33;display:flex;align-items:center;padding:0 34px}
.waf{font-size:32px;color:#8696a0}
/* CTA */
.mchat{position:absolute;left:150px;right:150px;top:560px;border-radius:36px;background:#0b141a;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,0.5)}
.mch{height:96px;background:#1f2c33;display:flex;align-items:center;gap:16px;padding:0 24px}.mch b{font-size:32px}.mch i{font-style:normal;font-size:22px;color:#8696a0}
.mcb{padding:22px;display:flex;flex-direction:column;gap:14px}
.mb{max-width:86%;border-radius:22px;padding:14px 20px;font-size:30px;line-height:1.25}
.mb.out{align-self:flex-end;background:#005c4b}.mb.in{align-self:flex-start;background:#1f2c33}.mb.g{box-shadow:0 0 0 3px #3C6CF0,0 0 30px rgba(60,108,240,0.5)}
.dmn{position:absolute;left:70px;right:70px;top:300px;min-height:190px;border-radius:36px;background:rgba(38,38,38,0.97);display:flex;align-items:center;gap:24px;padding:24px 30px;opacity:0;box-shadow:0 30px 70px rgba(0,0,0,0.5),0 0 60px rgba(60,108,240,0.25)}
.dmn .fstile{width:96px;height:96px;flex:none}
.dmn b{font-size:32px;color:#fff}.dmn p{font-size:31px;color:#e8e8e8;line-height:1.3;margin-top:6px}
.dmn>i{align-self:flex-start;font-style:normal;font-size:24px;color:#a8a8a8;white-space:nowrap}
.igs{position:absolute;left:70px;right:70px;top:540px;height:600px;border-radius:44px 44px 0 0;background:#262626;padding:16px 36px;overflow:hidden;transform:translateY(1450px)}
.igbar{width:90px;height:8px;border-radius:4px;background:#5a5a5a;margin:0 auto 14px}
.igt{text-align:center;font-size:34px;font-weight:800;padding-bottom:18px;border-bottom:1px solid #3a3a3a;margin-bottom:22px}
.igc{display:flex;align-items:center;gap:18px;margin-bottom:18px;height:96px;overflow:hidden}
.igc b{font-size:26px;color:#f5f5f5}.igc p{font-size:34px;color:#f5f5f5;margin-top:2px}.igc>i{margin-left:auto;font-style:normal;font-size:32px;color:#a8a8a8}
.igc.new p{font-weight:900;font-size:40px;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent;font-family:"Montserrat",sans-serif}
.igin{position:absolute;left:24px;right:24px;bottom:34px;display:flex;align-items:center;gap:16px}
.igf{flex:1;border:2px solid #4a4a4a;border-radius:40px;padding:18px 26px;font-size:32px}
.igf .ph{color:#8e8e8e}.igf .on{color:#fff;font-weight:900}
.post{font-size:30px;color:#0095f6;opacity:0.4}.igin .rip{right:-20px;top:-30px}
/* wall (face mode, behind Codrin) */
.wbdg{position:absolute;left:370px;top:250px;width:340px;height:340px;border-radius:50%;background:#25D366;display:flex;align-items:center;justify-content:center;box-shadow:0 26px 50px rgba(20,40,30,0.30),inset 0 -10px 0 rgba(0,0,0,0.08)}
.wn{font-size:250px;font-weight:900;color:#fff;line-height:1;margin-top:-6px;letter-spacing:-6px}
.wring{position:absolute;inset:-16px;border-radius:50%;border:12px solid #25D366;opacity:0}
.wtxt{position:absolute;left:0;right:0;top:600px;text-align:center;font-size:148px;font-weight:900;letter-spacing:-4px;color:#0B0F17;line-height:1;text-shadow:0 14px 30px rgba(0,0,0,0.18)}
.wticks{position:absolute;left:310px;top:280px;width:460px;height:270px;opacity:0;filter:drop-shadow(0 18px 26px rgba(0,0,0,0.25))}
.wticks svg{width:100%;height:100%}.wticks path{fill:none;stroke:#7d8a93;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.wsw{position:absolute;left:370px;top:250px;width:340px;height:340px}
.wsw .sw{left:0;top:0}
.wch{position:absolute;left:0;right:0;top:0}
.wb3{position:absolute;max-width:820px;border-radius:30px;padding:20px 28px 46px;font-size:42px;line-height:1.26;color:#e9edef;opacity:0;box-shadow:0 22px 40px rgba(0,0,0,0.28)}
.wb3.out{right:60px;background:#005c4b;border-top-right-radius:8px}.wb3.in{left:60px;background:#1f2c33;border-top-left-radius:8px}
#c1{top:250px}#c2{top:380px}#c3{top:450px}#c4{top:570px}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD}.items():
    CSS = CSS.replace(k, v)
GSAP = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>'
WAGRAD = ('<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="wag" x1="0" y1="0" x2="0" y2="1">'
          '<stop offset="0" stop-color="#5df58a"/><stop offset="1" stop-color="#1fb855"/></linearGradient></defs></svg>')
def page(doc, extra_css, bglayer, bgjs):
    body = "".join(doc.clips)
    return f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>{GSAP}
<style>{CSS}
{FS_CSS}
{extra_css}
.swd,.wn,.wtxt,.igc.new p{{font-family:"Montserrat",sans-serif !important}}
</style></head><body>{SVG_DEFS}{WAGRAD}
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920" data-fps="30">
  {bglayer}
  {body}
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(bgjs)}
{chr(10).join(doc.js)}
window.__timelines["main"]=tl;</script></body></html>'''
open("index.html", "w").write(page(MAIN, "html,body{background:#0B0F17 !important}",
     f'<div id="bgz" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="0"><div id="grid"></div><div id="glow"></div>{streaks}{parts}</div>', bg))
os.makedirs("../wall/assets", exist_ok=True)
for sub in ("fonts", "logos"):
    if not os.path.exists(f"../wall/assets/{sub}"): os.symlink(os.path.abspath(f"assets/{sub}"), f"../wall/assets/{sub}")
open("../wall/index.html", "w").write(page(WALL, "html,body,#root{background:transparent !important}", "", []))
json.dump(sorted(cues, key=lambda c: c["t"]), open("../edit/sfx_cues.json", "w"), indent=0)
print(f"main {len(MAIN.clips)} clips, wall {len(WALL.clips)} clips, {len(cues)} sfx cues, total {TOTAL}")
print("modes", MODES)
