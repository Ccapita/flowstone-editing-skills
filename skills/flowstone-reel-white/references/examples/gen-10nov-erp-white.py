#!/usr/bin/env python3
"""„Un singur sistem pentru firma ta (ERP)” (10 nov, white popout). HyperFrames cards for the split / full beats, 1080x1920.
Split: cards in y 300-880 above the video frame (compose.py). Full: cards in y 300-1300, captions below.
Face beats: video full screen, wall text drawn by ../lucru/wall.py. Every screen is a demo (DEMO tag).
Every cut point of the take (edit/rs/bounds.json) is a transition: shrink / grow / whip / drop / zoom-through.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json.   Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, "/Volumes/SSD-Mac/ReelEditor/.claude/skills/flowstone-reel-white/scripts")
from fs_theme_white import FS_CSS, SVG_DEFS

WS = json.load(open(sys.argv[1]))["words"]
EXPECT = {9: "5", 10: "aplicații,", 11: "clienți", 13: "Excel,", 14: "facturile", 19: "discuțiile", 21: "WhatsApp,", 23: "service,",
          25: "clinică", 28: "magazin,", 29: "totul", 32: "la", 34: "Dar", 35: "stai", 42: "una", 45: "ERP", 46: "personalizat",
          49: "firma", 51: "Se", 57: "facturare,", 58: "SPV,", 59: "bancă,", 60: "WhatsApp", 62: "multe", 64: "aplicații", 68: "folosești.",
          72: "arăt", 75: "unul", 78: "agenția", 84: "scrie", 86: "proprietate", 88: "mână", 90: "4", 92: "diferite.", 94: "completează",
          96: "singură", 97: "fișă,", 99: "anunțurile", 103: "automat.", 107: "faza?", 109: "vizionare,", 110: "nu", 112: "notează",
          114: "nimic.", 115: "Discuția", 116: "ajunge", 119: "dosarul", 121: "Filmează", 123: "iar", 124: "AI-ul", 125: "editează",
          126: "absolut", 127: "tot", 128: "direct", 130: "sistem.", 134: "deschide", 135: "o", 136: "singură", 139: "vede", 140: "absolut",
          154: "Scrie-mi", 156: "comentarii", 158: "spun", 161: "poate", 163: "de", 166: "începe."}
for i, t in EXPECT.items():
    assert WS[i]["text"].lower() == t.lower(), f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
B = json.load(open("../edit/rs/bounds.json"))            # the cut points = his stops
TOTAL = round(B[-1], 3)
HOOK_END = 3.10                                           # after „aplicații,”, before „clienți”
BROLL = (B[11], T(123) - 0.02)                            # „Filmează apartamentul,” full-screen B-roll
MODES = [("face", 0.0, HOOK_END), ("split", HOOK_END, B[2]), ("face", B[2], B[3]), ("split", B[3], B[5]), ("full", B[5], B[6]),
         ("split", B[6], B[7]), ("full", B[7], B[8]), ("face", B[8], B[9]), ("split", B[9], B[11]), ("broll", *BROLL),
         ("split", BROLL[1], B[12]), ("full", B[12], B[13]), ("face", B[13], B[14]), ("split", B[14], TOTAL)]
json.dump({"modes": MODES, "hook_end": HOOK_END, "total": TOTAL, "bounds": B}, open("../edit/modes.json", "w"))

clips, js, cues = [], [], []
def J(o): return json.dumps(o, ensure_ascii=False)
def to(sel, v, t): js.append(f"tl.to({J(sel)},{J(v)},{t:.3f});")
def ft(sel, a, b, t, ir=None):
    if ir is not None: b = {**b, "immediateRender": ir}
    js.append(f"tl.fromTo({J(sel)},{J(a)},{J(b)},{t:.3f});")
def st(sel, v, t): js.append(f"tl.set({J(sel)},{J(v)},{t:.3f});")
def sfx(name, t, vol): cues.append({"file": name, "t": round(t, 3), "vol": vol})
TRACK = [1]
def clip(cid, s, e, inner):
    TRACK[0] += 1
    clips.append(f'<div class="beat clip" id="{cid}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{TRACK[0]}">{inner}</div>')
def typewrite(sel, text, t, dur):
    js.append("(function(){const o={n:0};const el=document.querySelector(%s);const s=%s;"
              "tl.to(o,{n:s.length,duration:%.3f,ease:\"none\",onUpdate:()=>{el.textContent=s.slice(0,Math.round(o.n))}},%.3f);})();"
              % (J(sel), J(text), dur, t))
def settext(sel, text, t):
    js.append("tl.call(()=>{document.querySelector(%s).textContent=%s},null,%.3f);" % (J(sel), J(text), t))
def pop(sel, t, dur=0.3, frm=0.6, ease="back.out(2)"):
    ft(sel, {"opacity": 0, "scale": frm}, {"opacity": 1, "scale": 1, "duration": dur, "ease": ease}, t)
def punch(sel, t, s=1.08, d=0.1): ft(sel, {"scale": 1}, {"scale": s, "duration": d, "yoyo": True, "repeat": 1}, t, ir=False)
def fade_out(sel, t, dur=0.14): to(sel, {"opacity": 0, "duration": dur, "ease": "power2.in"}, t)
def drop_in(sel, t, dy=-60, d=0.3):
    ft(sel, {"opacity": 0, "y": dy, "scale": 0.95}, {"opacity": 1, "y": 0, "scale": 1, "duration": d, "ease": "power3.out"}, t)
def whip_in(sel, t):                                      # the card arrives from the right with motion blur
    ft(sel, {"x": 1150, "filter": "blur(16px)"}, {"x": 0, "filter": "blur(0px)", "duration": 0.24, "ease": "power3.out"}, t)
def whip_out(sel, t):
    to(sel, {"x": -1150, "filter": "blur(16px)", "duration": 0.16, "ease": "power2.in"}, t)
def img(src, cls="", style=""): return f'<img src="{src}" class="{cls}" style="{style}"/>'
E_ = html.escape

def ico(name, col="#0B0F17", w=2.2):
    P = {"wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L3.5 17.3a1.8 1.8 0 0 0 2.6 2.6l5.8-5.8a4 4 0 0 0 5.2-5.4l-2.5 2.5-2.4-.4-.4-2.4z"/>',
         "cross": '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
         "bag": '<path d="M5 8h14l-1.2 12.5H6.2z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>',
         "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
         "bank": '<path d="M3 9.5 12 4l9 5.5z"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8"/><path d="M3 20.5h18"/>',
         "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.3 7.5 9.5 4.3-1.2 7.5-4.9 7.5-9.5V6z"/><path d="m8.8 12.2 2.3 2.3 4.4-4.6"/>',
         "house": '<path d="M3.5 11 12 4l8.5 7"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5.5h4V20"/>',
         "users": '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 20a6.2 6.2 0 0 1 12.4 0"/><circle cx="17" cy="9" r="2.6"/><path d="M16 14.2a5 5 0 0 1 5.2 5.8"/>',
         "cal": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.6"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
         "mega": '<path d="M3.5 10v4l11 5V5z"/><path d="M14.5 8.5a4 4 0 0 1 0 7"/><path d="M6 14.5 7.5 20h3l-1.4-5"/>',
         "video": '<rect x="3" y="6" width="13" height="12" rx="2.4"/><path d="m16 10.5 5-3v9l-5-3z"/>',
         "spark": '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7z"/><path d="M19 15c.3 1.7 1.2 2.6 3 3-1.8.4-2.7 1.3-3 3-.3-1.7-1.2-2.6-3-3 1.8-.4 2.7-1.3 3-3z"/>',
         "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
         "build": '<path d="M4 20.5V5.5L12 3v17.5M12 8h8v12.5"/><path d="M7 8h2M7 11.5h2M7 15h2M15 11.5h2M15 15h2"/><path d="M2.5 20.5h19"/>',
         "arrow": '<path d="M4 12h15"/><path d="m13 6 6 6-6 6"/>',
         "pen": '<path d="M16.5 3.5 20.5 7.5 8 20H4v-4z"/><path d="m14 6 4 4"/>'}
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')
WA_SVG = open("assets/logos/whatsapp.svg").read() if os.path.exists("assets/logos/whatsapp.svg") else ""
def appic(kind, extra=""):
    inner = {"xl": '<span class="t">X</span>', "fc": ico("doc", "#fff", 2.4), "wa": ico("chat", "#fff", 2.4), "bk": ico("bank", "#fff", 2.2),
             "spv": '<span class="t">SPV</span>'}[kind]
    return f'<div class="appic {kind}" {extra}>{inner}</div>'
APPS = [("xl", "Clienți.xlsx"), ("fc", "Facturi"), ("wa", "WhatsApp"), ("bk", "Bancă"), ("spv", "SPV")]
DEMO = '<div class="demo">DEMO</div>'
def mini(kind, k, style=""):
    return (f'<div class="mw" id="{k}" style="{style}"><div class="mb">{appic(kind)}</div><div class="sk" style="width:70%"></div>'
            f'<div class="sk" style="width:48%"></div></div>')

# ================================================================ hook / face SFX (wall text in compose)
sfx("thud.wav", 0.0, 0.42)                                # „? LEI” slams in on frame 1
sfx("fs-whoosh.wav", 0.02, 0.18)
sfx("pop.mp3", T(4) - 0.03, 0.22)                         # „bani” punch
for k in range(5): sfx("pop.mp3", T(8) - 0.02 + k * 0.15, 0.24 + 0.02 * k)   # 5 windows slam on „deschizi”
sfx("thud.wav", T(9) - 0.04, 0.50)                        # „5”
sfx("thud.wav", T(10) - 0.03, 0.34)                       # „APLICAȚII”
sfx("whoosh-snap.mp3", HOOK_END - 0.10, 0.30)             # the windows fly into the card
sfx("thud.wav", T(39) - 0.04, 0.30)                       # „5” back on the wall
sfx("pop.mp3", T(42) - 0.04, 0.30)                        # „→ 1”
sfx("fs-whoosh.wav", B[3] - 0.06, 0.26)                   # the 1 flies into the card
sfx("thud.wav", T(107) - 0.03, 0.40)                      # „faza?” punch
sfx("fs-vibra.wav", T(107) - 0.01, 0.22)

# ================================================================ chip „5 aplicații” (5 → 3 → 2 → 1), from the first split to the end
chip = ('<div class="chip5" id="chip"><div class="n" id="chn"><span class="ng" id="chg"></span>'
        + "".join(f'<span class="dgt" id="cd{n}" style="opacity:{1 if n == 5 else 0}">{n}</span>' for n in (5, 3, 2, 1))
        + '</div><span id="cw1">aplicații</span><span id="cw2" style="display:none">aplicație</span></div>')
clip("bchip", HOOK_END, TOTAL, chip)
pop("#chip", HOOK_END + 0.12, 0.26, 0.6)
CHIP = [5]
def chip_to(n, t, word="aplicații"):
    punch("#chip", t, 1.16, 0.09)
    st(f"#cd{CHIP[0]}", {"opacity": 0}, t + 0.06); st(f"#cd{n}", {"opacity": 1}, t + 0.06); CHIP[0] = n
    if n == 1:
        st("#chg", {"opacity": 1}, t + 0.06); st("#cw1", {"display": "none"}, t + 0.06); st("#cw2", {"display": "inline"}, t + 0.06)
    sfx("tick.wav", t, 0.3)
def lit(sel, t, **props): to(sel, {**props, "duration": 0.12}, t)
ON_BOX = "0 0 0 2px #3C6CF0"

# ================================================================ B_APPS split (3.10–6.03): the dock of 5 apps, each one opens on its word
s, e = HOOK_END, B[1]
dock = "".join(f'<div class="dk" id="dk{k}">{appic(kind)}<div class="bdg">{n}</div></div>' for k, ((kind, _), n) in enumerate(zip(APPS, [4, 9, 23, 2, 1])))
xl_rows = [("Popescu SRL", "r", "neîncasat"), ("Dental Plus", "g", "încasat"), ("Auto Max", "r", "neîncasat"), ("Ionescu & Co", "b", "în lucru")]
xl = ('<div class="xlt"><div class="h">Client</div><div class="h">Telefon</div><div class="h">Status</div>' +
      "".join(f'<div>{E_(n)}</div><div style="color:#9aa1b2">07•• ••• •••</div><div><span class="pill {c}">{s_}</span></div>' for n, c, s_ in xl_rows) + '</div>')
fc = "".join(f'<div class="frow"><div class="ic">{ico("doc", "#3C6CF0", 2.2)}</div>{n}<span class="pill {c}">{s_}</span></div>'
             for n, c, s_ in [("Factura FS-0142", "r", "restantă"), ("Factura FS-0141", "b", "trimisă"), ("Factura FS-0140", "g", "plătită"), ("Factura FS-0139", "r", "restantă")])
wa = ('<div class="wa-body"><div class="bub o">Ați primit factura?</div><div class="bub i">Revin mâine cu plata 🙏</div>'
      '<div class="bub o">Și oferta nouă?</div><div class="bub i">Mi-o trimiteți pe mail?</div></div>')
def win(wid, kind, name, body, style):
    return (f'<div class="win" id="{wid}" style="{style}"><div class="wbar"><i></i><i></i><i></i>{appic(kind)}<b>{E_(name)}</b></div>{body}</div>')
b_apps = (f'<div class="wrap" id="wapps"><div class="dock" id="dock">{dock}</div>'
          + win("wxl", "xl", "Clienți.xlsx", xl, "left:70px;top:470px;width:640px;height:330px;transform:rotate(-2.5deg)")
          + win("wfc", "fc", "Facturi", fc, "left:360px;top:500px;width:620px;height:330px;transform:rotate(2deg)")
          + win("wwa", "wa", "WhatsApp", wa, "left:180px;top:545px;width:560px;height:330px;transform:rotate(-1deg)")
          + DEMO.replace('class="demo"', 'class="demo" style="top:262px;right:76px"') + '</div>')
clip("bapps", s, e + 0.02, b_apps)
st("#dock", {"opacity": 1}, s)
for k in range(5): pop(f"#dk{k}", s + 0.06 + k * 0.035, 0.24, 0.3)  # the flown windows land as dock icons
for wid, dk, tk in (("#wxl", "#dk0", T(13) - 0.05), ("#wfc", "#dk1", T(14) - 0.03), ("#wwa", "#dk2", T(21) - 0.05)):
    punch(dk, tk - 0.06, 1.18, 0.08)
    ft(wid, {"opacity": 0, "y": -150, "scale": 0.5}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.28, "ease": "back.out(1.5)"}, tk)
    sfx("pop.mp3", tk, 0.28)
ft("#wxl", {"x": 0}, {"x": -16, "duration": 0.2, "ease": "power2.out"}, T(14) - 0.03, ir=False)
whip_out("#wapps", e - 0.15); sfx("whoosh-snap.mp3", e - 0.12, 0.26)

# ================================================================ B_TRADES split (6.03–9.57): service, clinică, magazin → the same mess
s, e = B[1], B[2]
TR = [("wrench", "Service", 70, T(23) - 0.06), ("cross", "Clinică", 400, T(25) - 0.06), ("bag", "Magazin", 730, T(28) - 0.06)]
tr = ""
for k, (ic_, nm, x, _) in enumerate(TR):
    tr += f'<div class="trade" id="tr{k}" style="left:{x}px"><div class="ti">{ico(ic_, "#fff", 2.1)}</div><b>{nm}</b></div>'
    stk = "".join(mini(kind, f"m{k}{j}", f"left:{30 + j * 12}px;top:{j * 15}px;z-index:{j}") for j, (kind, _) in enumerate(APPS))
    tr += f'<div class="stack" style="left:{x}px">{stk}</div>'
tr += '<div class="eq" id="eq0" style="left:350px">=</div><div class="eq" id="eq1" style="left:680px">=</div>'
clip("btrades", s - 0.02, e + 0.3, f'<div class="wrap" id="wtr">{tr}</div>')
whip_in("#wtr", s - 0.02)
for k, (_, _, _, tk) in enumerate(TR):
    st(f"#tr{k}", {"opacity": 0.28, "scale": 0.9}, s - 0.02)
    ft(f"#tr{k}", {"opacity": 0.28, "scale": 0.9}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2.2)"}, tk, ir=False)
    sfx("pop.mp3", tk, 0.26)
t_tot = T(29) - 0.04                                       # „totul”: the same five windows drop under each trade
for k in range(3):
    for j in range(5):
        drop_in(f"#m{k}{j}", t_tot + j * 0.07 + k * 0.02, -90, 0.24)
for j in range(5): sfx("tick.wav", t_tot + j * 0.07, 0.14)
t_fel = T(32) - 0.04                                       # „la fel”: = between the columns, all three stacks shake together
pop("#eq0", t_fel, 0.24, 1.6, "power3.out"); pop("#eq1", t_fel + 0.04, 0.24, 1.6, "power3.out")
for k in range(3):
    ft(f"#tr{k}", {"rotation": 0}, {"rotation": 3, "duration": 0.06, "yoyo": True, "repeat": 3}, t_fel, ir=False)
sfx("thud.wav", t_fel, 0.3)

# ================================================================ B_ERP split (12.17–14.63): five windows merge into one screen „Firma ta”
s, e = B[3], B[4]
FLY = [(80, 330, -6), (560, 320, 5), (330, 470, -2), (90, 640, 4), (620, 640, -4)]
fl = "".join(f'<div class="fly" id="fl{k}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">'
             + win(f"fw{k}", kind, name, '<div style="padding:16px"><div class="skl" style="width:70%;height:14px;background:#e8ebf2;border-radius:7px"></div>'
                   '<div class="skl" style="width:45%;height:14px;background:#e8ebf2;border-radius:7px;margin-top:12px"></div></div>',
                   "left:0;top:0;width:250px;height:160px;opacity:1") + '</div>' for k, ((kind, name), (x, y, r)) in enumerate(zip(APPS, FLY)))
mods = "".join(f'<div class="mod" id="md{k}">{appic(kind)}{n}</div>' for k, ((kind, _), n) in enumerate(zip(APPS, ["Clienți", "Facturi", "Mesaje", "Bancă", "SPV"])))
one = (f'<div class="one fsedge" id="one"><div class="ob"><div class="appic" style="width:52px;height:52px;border-radius:14px;background:var(--g)">{ico("build", "#fff", 2)}</div>'
       f'<span class="ttl fsg" id="ottl">Firma ta</span></div><div class="side">{mods}</div><div class="main">'
       + "".join('<div class="kp"><div class="sk" style="width:60%"></div><div class="bar"></div><div class="sk" style="width:40%"></div></div>' for _ in range(4))
       + '</div></div>')
clip("berp", s, e + 0.02, f'<div class="wrap" id="werp">{fl}{one}</div>')
for k in range(5): pop(f"#fl{k}", s + 0.02 + k * 0.04, 0.22, 0.5)
t_m = T(45) - 0.02                                         # „ERP”: the five windows fly to the centre and shrink
for k, (x, y, r) in enumerate(FLY):
    to(f"#fl{k}", {"x": 415 - x, "y": 510 - y, "scale": 0.3, "rotation": 0, "opacity": 0, "duration": 0.36, "ease": "power3.in"}, t_m + k * 0.03)
sfx("fs-whoosh.wav", t_m, 0.26)
t_o = T(46) - 0.04                                         # „personalizat”: the one screen
ft("#one", {"opacity": 0, "scale": 0.55}, {"opacity": 1, "scale": 1, "duration": 0.34, "ease": "back.out(1.6)"}, t_o)
sfx("thud.wav", t_o, 0.36)
for k in range(5):
    ft(f"#md{k}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.2, "ease": "power3.out"}, t_o + 0.18 + k * 0.06)
t_f = T(49) - 0.04                                         # „firma ta”
ft("#ottl", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.24, "ease": "back.out(1.8)"}, t_f); sfx("pop.mp3", t_f, 0.28)
for k in range(5): lit(f"#md{k}", t_f + 0.1 + k * 0.07, backgroundColor="#eef2fd", color="#0B0F17", boxShadow=ON_BOX)
whip_out("#werp", e - 0.15); sfx("whoosh-snap.mp3", e - 0.12, 0.26)

# ================================================================ B_HUB split (14.63–20.20): „Firma ta” links to what you already use
s, e = B[4], B[5]
CX, CY = 540, 590
NODES = [("fc", "Facturare", 215, 400, T(57) - 0.05), ("spv", "SPV", 865, 400, T(58) - 0.05),
         ("bk", "Bancă", 215, 780, T(59) - 0.05), ("wa", "WhatsApp", 865, 780, T(60) - 0.05)]
SATS = [(540, 335), (110, 590), (970, 590), (540, 850), (380, 330), (700, 850)]
lines = "".join(f'<line id="ln{k}" x1="{CX}" y1="{CY}" x2="{x}" y2="{y}" stroke="url(#fsg)" stroke-width="6" stroke-linecap="round" stroke-dasharray="460" stroke-dashoffset="460"/>'
                for k, (_, _, x, y, _) in enumerate(NODES))
lines += "".join(f'<line id="sl{k}" x1="{CX}" y1="{CY}" x2="{x}" y2="{y}" stroke="#3C6CF0" stroke-opacity=".35" stroke-width="3" stroke-dasharray="460" stroke-dashoffset="460"/>'
                 for k, (x, y) in enumerate(SATS))
dots = "".join(f'<circle id="pd{k}" cx="{CX}" cy="{CY}" r="11" fill="#19E4F8" opacity="0"/>' for k in range(4))
hub = (f'<div class="hub"><svg class="lines" viewBox="0 0 1080 1000">{lines}{dots}</svg>'
       + "".join(f'<div class="sat" id="sat{k}" style="left:{x}px;top:{y}px"></div>' for k, (x, y) in enumerate(SATS))
       + "".join(f'<div class="node" id="nd{k}" style="left:{x}px;top:{y}px">{appic(kind)}{nm}</div>' for k, (kind, nm, x, y, _) in enumerate(NODES))
       + f'<div class="node c fsedge" id="ndc" style="left:{CX}px;top:{CY}px"><div class="appic" style="width:110px;height:110px;border-radius:30px;background:var(--g)">{ico("build", "#fff", 1.9)}</div>'
       '<span class="fsg">Firma ta</span></div></div>')
clip("bhub", s - 0.02, e + 0.05, f'<div class="wrap" id="whub">{hub}</div>')
whip_in("#whub", s - 0.02)
st("#ndc", {"opacity": 1}, s - 0.02)
ft("#ndc", {"scale": 1}, {"scale": 1.06, "duration": 0.5, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, s + 0.25, ir=False)
for k, (_, _, x, y, tk) in enumerate(NODES):
    to(f"#ln{k}", {"strokeDashoffset": 0, "duration": 0.26, "ease": "power2.out"}, tk)
    pop(f"#nd{k}", tk + 0.12, 0.28, 0.5)
    lit(f"#nd{k}", tk + 0.3, boxShadow="0 18px 44px rgba(60,108,240,0.25),0 0 0 4px #3C6CF0")
    ft(f"#pd{k}", {"attr": {"cx": CX, "cy": CY}, "opacity": 1}, {"attr": {"cx": x, "cy": y}, "duration": 0.34, "ease": "power1.inOut"}, tk)
    to(f"#pd{k}", {"opacity": 0, "duration": 0.08}, tk + 0.34)
    sfx("first-click.wav", tk + 0.12, 0.3)
t_s = T(62) - 0.04                                         # „multe alte aplicații”: small satellites link too
for k in range(len(SATS)):
    to(f"#sl{k}", {"strokeDashoffset": 0, "duration": 0.22, "ease": "power2.out"}, t_s + k * 0.07)
    pop(f"#sat{k}", t_s + 0.1 + k * 0.07, 0.22, 0.3)
for k in range(3): sfx("tick.wav", t_s + k * 0.14, 0.14)
chip_to(3, T(64) + 0.1)
fade_out("#whub", e - 0.30, 0.2)

# ================================================================ B_AGENCY full (20.20–23.27): the agency's system
s, e = B[5], B[6]
NAV = [("house", "Proprietăți"), ("users", "Clienți"), ("cal", "Vizionări"), ("mega", "Anunțuri"), ("video", "Video AI")]
nav = "".join(f'<div class="nv" id="nv{k}"><div class="d"><div class="dg" id="nvg{k}"></div>{ico(ic_, "#fff", 2.2)}</div>{nm}</div>' for k, (ic_, nm) in enumerate(NAV))
NV_ON = dict(backgroundColor="#ffffff", color="#0B0F17", boxShadow="0 8px 22px rgba(11,15,23,0.08),0 0 0 2px #3C6CF0")
NV_OFF = dict(backgroundColor="rgba(255,255,255,0)", color="#6b7385", boxShadow="0 0 0 0px rgba(60,108,240,0)")
def nv(k, t, on):
    lit(f"#nv{k}", t, **(NV_ON if on else NV_OFF)); lit(f"#nvg{k}", t, opacity=1 if on else 0)
PROPS = [("Apartament 2 camere", "Zona Centru", "g", "publicat", "linear-gradient(135deg,#dfe9ff,#efe3ff)"),
         ("Garsonieră modernă", "Zona Nord", "b", "vizionare joi", "linear-gradient(135deg,#d9f6ff,#e1e9ff)"),
         ("Casă cu curte", "Zona Sud", "g", "publicat", "linear-gradient(135deg,#e7e1ff,#dff6ff)"),
         ("Apartament 3 camere", "Zona Vest", "r", "de completat", "linear-gradient(135deg,#ffe7ee,#eee5ff)")]
props = "".join(f'<div class="prop" id="pr{k}"><div class="ph" style="background:{bg}">{ico("house", "#3C6CF0", 1.6)}</div>'
                f'<div class="pt2">{E_(t1)}</div><div class="pz">{E_(z)}</div><span class="pill {c}">{s_}</span></div>' for k, (t1, z, c, s_, bg) in enumerate(PROPS))
sysw = (f'<div class="sys" id="agency"><div class="sb"><div class="lg">{ico("house", "#fff", 2.2)}</div><b>Agenție imobiliară</b>'
        f'<div class="dtag">DEMO · date de test</div></div><div class="nav">{nav}</div><div class="pg"><div class="props">{props}</div></div></div>')
clip("bagency", s - 0.20, e + 0.05, sysw)
ft("#agency", {"opacity": 0, "y": 260, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.36, "ease": "power3.out"}, s - 0.20)
sfx("fs-whoosh.wav", s - 0.22, 0.32)
nv(0, s - 0.2, True)
for k in range(1, len(NAV)):                               # „arăt”: the modules light in turn
    nv(k, T(72) - 0.05 + k * 0.13, True); nv(k - 1, T(72) - 0.05 + k * 0.13, False)
nv(len(NAV) - 1, T(75) - 0.08, False); nv(0, T(75) - 0.08, True)
for k in range(4): drop_in(f"#pr{k}", s + 0.05 + k * 0.08, 50, 0.3)
for k in range(4): sfx("pop.mp3", s + 0.05 + k * 0.08, 0.16)
punch("#pr0", T(75) - 0.04, 1.06, 0.1); lit("#pr0", T(75) - 0.04, boxShadow="0 16px 40px rgba(60,108,240,0.22),0 0 0 3px #3C6CF0")
punch("#agency", T(78) - 0.03, 1.025, 0.12)
to("#agency", {"y": -340, "scale": 0.5, "opacity": 0, "duration": 0.26, "ease": "power3.in"}, e - 0.14)

# ================================================================ B_X4 split (23.27–27.90): the same listing typed by hand on 4 sites
s, e = B[6], B[7]
SITES = [("portal-1.ro", "#e8572a"), ("portal-2.ro", "#1f8a70"), ("portal-3.ro", "#3C6CF0"), ("portal-4.ro", "#7b3fd6")]
POS = [(70, 300), (555, 300), (70, 600), (555, 600)]
LIST = "Apartament 2 camere, Centru"
sites = "".join(f'<div class="site" id="st{k}" style="left:{x}px;top:{y}px"><div class="sh" style="background:{c}"><i></i><i></i><i></i>{u}</div>'
                f'<div class="sbd"><div class="lb">TITLU ANUNȚ</div><div class="fld"><span id="tx{k}"></span><span class="caret" id="cr{k}"></span></div>'
                f'<div class="lb" style="margin-top:12px">DESCRIERE</div><div class="fld sm" id="ds{k}"></div></div></div>'
                for k, ((u, c), (x, y)) in enumerate(zip(SITES, POS)))
x4 = (f'<div class="wrap" id="wx4">{sites}<div class="x4" id="x4">×4</div>'
      f'<div class="pen" id="pen" style="left:420px;top:420px">{ico("pen", "#0B0F17", 1.8)}</div></div>')
clip("bx4", s - 0.05, e + 0.02, x4)
for k in range(4): pop(f"#st{k}", s + 0.10 + k * 0.06, 0.28, 0.6)
for k in range(4): sfx("pop.mp3", s + 0.10 + k * 0.06, 0.16)
t_w = T(84) - 0.02; t_w2 = T(88) + 0.25                   # „scrie aceeași proprietate de mână”: typed in all four
for k in range(4): typewrite(f"#tx{k}", LIST, t_w + k * 0.11, t_w2 - t_w)
for k in range(12): sfx("caption-mouse-down.wav", t_w + k * (t_w2 - t_w) / 12, 0.08)
ft("#pen", {"opacity": 0, "rotation": -20}, {"opacity": 1, "rotation": 0, "duration": 0.2}, t_w)
ft("#pen", {"x": 0, "y": 0}, {"x": 120, "y": 26, "duration": 0.22, "yoyo": True, "repeat": 7, "ease": "sine.inOut"}, t_w + 0.1, ir=False)
t4 = T(90) - 0.04                                          # „4”: the red ×4 badge
to("#pen", {"opacity": 0, "duration": 0.1}, t4 - 0.05)
ft("#x4", {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.2, "ease": "power3.out"}, t4)
sfx("thud.wav", t4, 0.45)
for k in range(4):
    ft(f"#st{k}", {"x": 0}, {"x": 8 if k % 2 else -8, "duration": 0.05, "yoyo": True, "repeat": 5}, T(92) - 0.03 + k * 0.03, ir=False)
fade_out("#wx4", e - 0.28, 0.18)

# ================================================================ B_FISA full (27.90–32.33): one sheet → four listings written by themselves
s, e = B[7], B[8]
FIELDS = [("TIP", "Apartament"), ("CAMERE", "2"), ("ZONĂ", "Centru"), ("EXTRA", "Balcon, parcare")]
fis = "".join(f'<div class="ff"><div class="lb">{lb}</div><div class="fld" id="fd{k}"><span id="fv{k}"></span></div></div>' for k, (lb, _) in enumerate(FIELDS))
ADS = [("portal-1.ro", "#e8572a", "Apartament luminos cu 2 camere în Centru, cu balcon și loc de parcare."),
       ("portal-2.ro", "#1f8a70", "2 camere în zona Centru. Balcon, parcare, gata de mutat."),
       ("portal-3.ro", "#3C6CF0", "Locuință modernă în Centru: 2 camere, balcon și parcare inclusă."),
       ("portal-4.ro", "#7b3fd6", "De vânzare: apartament cu 2 camere, Centru, balcon + parcare.")]
ads = "".join(f'<div class="ad" id="ad{k}"><div class="sh" style="background:{c}">{u}</div><div class="tx" id="at{k}"></div>'
              f'<span class="pill g okp" id="ok{k}">✓ publicat</span></div>' for k, (u, c, _) in enumerate(ADS))
fisa = (f'<div class="fisa" id="fisa"><div class="fh"><div class="lg">{ico("doc", "#fff", 2.2)}</div>Fișă proprietate<div class="dtag">DEMO</div></div>'
        f'<div class="fgrid">{fis}</div></div><div class="ads">{ads}</div>')
clip("bfisa", s - 0.20, e + 0.06, f'<div class="wrap" id="wfisa">{fisa}</div>')
ft("#fisa", {"opacity": 0, "y": 240, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.34, "ease": "power3.out"}, s - 0.20)
sfx("fs-whoosh.wav", s - 0.22, 0.30)
t_c, t_c2 = T(94) - 0.02, T(97) + 0.30                     # „completează o singură fișă”: the fields fill one after another
step = (t_c2 - t_c) / len(FIELDS)
for k, (_, v) in enumerate(FIELDS):
    FON = dict(borderColor="#3C6CF0", boxShadow="0 0 0 4px rgba(60,108,240,0.12)"); FOFF = dict(borderColor="#e3e7ef", boxShadow="0 0 0 0px rgba(60,108,240,0)")
    lit(f"#fd{k}", t_c + k * step, **FON)
    typewrite(f"#fv{k}", v, t_c + k * step, step * 0.8)
    if k: lit(f"#fd{k - 1}", t_c + k * step, **FOFF)
    sfx("caption-mouse-down.wav", t_c + k * step, 0.12)
lit(f"#fd{len(FIELDS) - 1}", t_c2, **FOFF)
punch("#fisa", T(96) - 0.03, 1.03, 0.1)
t_a = T(99) - 0.05; t_a2 = T(103) - 0.05                   # „anunțurile se scriu singure”: four different texts at once
for k in range(4): drop_in(f"#ad{k}", t_a + k * 0.06, 60, 0.26)
for k, (_, _, tx) in enumerate(ADS): typewrite(f"#at{k}", tx, t_a + 0.15 + k * 0.05, t_a2 - t_a - 0.15)
for k in range(10): sfx("caption-mouse-down.wav", t_a + 0.15 + k * 0.11, 0.07)
for k in range(4): pop(f"#ok{k}", t_a2 + k * 0.06, 0.24, 0.4)   # „automat”: published
sfx("pop.mp3", t_a2, 0.28); sfx("tick.wav", t_a2 + 0.12, 0.2)
chip_to(2, t_a2 + 0.2)

# ================================================================ B_NOTE split (33.90–36.50): after the viewing he writes nothing
s, e = B[9], B[10]
bars = "".join(f'<b id="wb{k}"></b>' for k in range(14))
note = (f'<div class="phone" id="phone"><div class="scr"><div class="rec"><i></i>Înregistrare</div><div class="tmr" id="tmr">00:00</div>'
        f'<div class="wave">{bars}</div><div style="margin-top:40px;font-size:22px;font-weight:700;color:#8a91a3">Vizionare · Centru</div></div></div>'
        '<div class="note" id="note">' + "".join('<div class="ln"></div>' for _ in range(6))
        + "".join(f'<div class="sc" style="top:{78 + k * 55}px;width:{w}px"></div>' for k, w in enumerate([210, 260, 150]))
        + f'<div class="pn">{ico("pen", "#0B0F17", 1.4)}</div><div class="strike" id="nstk" style="left:-20px;top:200px;width:440px;transform:rotate(-14deg) scaleX(0)"></div></div>')
clip("bnote", s, e + 0.02, f'<div class="wrap" id="wnote">{note}</div>')
pop("#phone", s + 0.04, 0.3, 0.7); sfx("pop.mp3", s + 0.04, 0.22)
pop("#note", s + 0.12, 0.3, 0.7)
js.append("(function(){const o={n:0};const el=document.querySelector('#tmr');tl.to(o,{n:14,duration:%.3f,ease:'none',onUpdate:()=>{const v=Math.round(o.n);"
          "el.textContent='00:'+(v<10?'0':'')+v}},%.3f);})();" % (e - s, s + 0.1))
for k in range(14):
    ft(f"#wb{k}", {"scaleY": 0.2}, {"scaleY": 0.35 + 0.6 * ((k * 37) % 10) / 10, "duration": 0.18 + (k % 4) * 0.04, "yoyo": True,
                                    "repeat": int((e - s) / 0.2), "ease": "sine.inOut"}, T(109) - 0.05 + k * 0.01)
t_n = T(110) - 0.03                                        # „nu mai notează”: the notebook is struck in red
to("#nstk", {"scaleX": 1, "duration": 0.2, "ease": "power3.out"}, t_n); sfx("fs-glitch.wav", t_n, 0.2)
to("#note", {"opacity": 0.7, "duration": 0.25}, T(112))
to("#note", {"y": 420, "rotation": 14, "opacity": 0, "duration": 0.34, "ease": "power3.in"}, T(114) - 0.04)   # „nimic”
sfx("fs-whoosh.wav", T(114) - 0.04, 0.2)
to("#phone", {"x": 210, "duration": 0.3, "ease": "power3.inOut"}, T(114) + 0.02)
whip_out("#wnote", e - 0.15); sfx("whoosh-snap.mp3", e - 0.12, 0.26)

# ================================================================ B_DOSAR split (36.50–39.50): the talk lands in the client's file
s, e = B[10], B[11]
wb2 = "".join(f'<b id="vb{k}"></b>' for k in range(18))
LINES = ["„Caută 2 camere, etaj mic”", "„Vrea parcare inclusă”", "„Revine joi cu răspunsul”"]
tl_ = "".join(f'<div class="tline" id="tl{k}" style="top:{470 + k * 92}px">{E_(t)}</div>' for k, t in enumerate(LINES))
fold = ('<svg class="fold" viewBox="0 0 740 400"><path d="M20 60a24 24 0 0 1 24-24h170l34 36h448a24 24 0 0 1 24 24v260a24 24 0 0 1-24 24H44a24 24 0 0 1-24-24z" fill="url(#fsg)"/></svg>')
ents = "".join(f'<div class="de" id="de{k}"><div class="ck">✓</div>{E_(t)}</div>' for k, t in enumerate(["Vizionare · notițe", "Preferințe client", "Următorul pas: joi"]))
CHAT54 = ico("chat", "#3C6CF0", 2.2).replace("<svg", '<svg style="width:54px;height:54px"')
SPARK30 = ico("spark", "#fff", 2).replace("<svg", '<svg style="width:30px;height:30px"')
dos = (f'<div class="wpill" id="wp">{CHAT54}<div class="wave">{wb2}</div>Discuția de la vizionare</div>'
       f'{tl_}<div class="dosar" id="dos">{fold}<div class="dl"><div class="dt">Dosar client · Andrei M.</div>{ents}</div></div>')
DEMO_D = DEMO.replace('class="demo"', 'class="demo" style="top:322px;right:96px"')
clip("bdosar", s - 0.02, e, f'<div class="wrap" id="wdos">{dos}{DEMO_D}</div>')
whip_in("#wdos", s - 0.02)
st("#wp", {"opacity": 1}, s - 0.02)
for k in range(18):
    ft(f"#vb{k}", {"scaleY": 0.2}, {"scaleY": 0.3 + 0.65 * ((k * 53) % 10) / 10, "duration": 0.16 + (k % 3) * 0.05, "yoyo": True, "repeat": 6, "ease": "sine.inOut"}, s + k * 0.01)
t_d = T(115) - 0.02                                        # „Discuția”: the audio becomes text
for k in range(3):
    ft(f"#tl{k}", {"opacity": 0, "y": -60, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.26, "ease": "power3.out"}, t_d + 0.1 + k * 0.12)
    sfx("pop.mp3", t_d + 0.1 + k * 0.12, 0.18)
t_j = T(116) + 0.15                                        # „ajunge singură”: the lines fall into the file
pop("#dos", t_j, 0.3, 0.7)
for k in range(3):
    to(f"#tl{k}", {"y": 330 - k * 92, "scale": 0.4, "opacity": 0, "duration": 0.32, "ease": "power3.in"}, t_j + 0.12 + k * 0.1)
sfx("fs-whoosh.wav", t_j + 0.12, 0.22)
t_ds = T(119) - 0.04                                       # „dosarul”
punch("#dos", t_ds, 1.05, 0.1)
for k in range(3):
    ft(f"#de{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.22, "ease": "back.out(1.6)"}, t_ds + 0.06 + k * 0.12)
    sfx("tick.wav", t_ds + 0.06 + k * 0.12, 0.2)

# ================================================================ B_AIEDIT split (40.88–43.93): the raw clip goes in, the reel comes out
s, e = BROLL[1], B[12]
STEPS = ["Tăiere", "Subtitrare", "Branding"]
steps = "".join(f'<div class="st" id="es{k}"><div class="ck" id="esk{k}">✓</div>{n}</div>' for k, n in enumerate(STEPS))
ai = (f'<div class="clipraw" id="raw">{img("assets/broll.jpg")}<div class="lbl">clip brut</div></div>'
      f'<div class="arr" id="ar0" style="left:345px">{ico("arrow", "#3C6CF0", 2.6)}</div>'
      f'<div class="engine" id="eng"><div class="sp" id="esp">{ico("spark", "#fff", 2)}</div>{steps}</div>'
      f'<div class="arr" id="ar1" style="left:684px">{ico("arrow", "#3C6CF0", 2.6)}</div>'
      f'<div class="reel" id="reel">{img("assets/broll.jpg")}<div class="sub">APARTAMENT<b>NOU</b></div><div class="ok">✓</div></div>'
      f'<div class="aitag" id="aitag">{SPARK30}editare video cu AI</div>')
clip("baied", s - 0.02, e + 0.02, f'<div class="wrap" id="wai">{ai}</div>')
ft("#raw", {"opacity": 0, "y": -200, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power3.out"}, s - 0.02)
ft("#raw", {"rotation": 0}, {"rotation": 1.5, "duration": 0.08, "yoyo": True, "repeat": 9}, s + 0.3, ir=False)
t_ai = T(124) - 0.04                                       # „AI-ul”
pop("#eng", t_ai, 0.3, 0.6); pop("#ar0", t_ai + 0.08, 0.2, 0.4); sfx("pop.mp3", t_ai, 0.26)
ft("#esp", {"rotation": 0}, {"rotation": 360, "duration": 1.6, "ease": "power1.inOut"}, t_ai + 0.1, ir=False)
for k, tk in enumerate([T(125) + 0.1, T(127) - 0.02, T(128) + 0.05]):   # „editează … absolut tot … direct”
    lit(f"#es{k}", tk, color="#0B0F17"); lit(f"#esk{k}", tk, backgroundColor="#1fb866")
    punch(f"#es{k}", tk, 1.06, 0.08); sfx("tick.wav", tk, 0.22)
t_r = T(130) - 0.06                                        # „sistem”: the finished reel
pop("#ar1", t_r - 0.06, 0.2, 0.4)
ft("#reel", {"opacity": 0, "x": -120, "scale": 0.7}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.6)"}, t_r)
sfx("thud.wav", t_r, 0.32)
pop("#aitag", T(124) + 0.2, 0.26, 0.7)

# ================================================================ B_ONE full (43.93–48.57): one app, everything in it
s, e = B[12], B[13]
M9 = [("house", "Proprietăți"), ("users", "Clienți"), ("cal", "Vizionări"), ("mega", "Anunțuri"), ("doc", "Facturi"), ("chat", "Mesaje"),
      ("video", "Video AI"), ("bank", "Bancă"), ("shield", "SPV")]
m9 = "".join(f'<div class="m9" id="m9{k}"><div class="d"><div class="dg" id="m9g{k}"></div>{ico(ic_, "#fff", 2)}</div>{nm}<div class="ok" id="m9k{k}">✓</div></div>' for k, (ic_, nm) in enumerate(M9))
onep = (f'<div class="one1 fsg" id="one1">1 APLICAȚIE</div>'
        f'<div class="sys" id="onesys" style="top:470px;height:840px"><div class="sb"><div class="lg">{ico("build", "#fff", 2)}</div><b>Firma ta</b>'
        f'<div class="dtag">DEMO</div></div><div style="position:absolute;left:24px;right:24px;top:120px" class="mods9">{m9}</div></div>')
clip("bone", s - 0.22, e + 0.06, f'<div class="wrap" id="wone">{onep}</div>')
ft("#onesys", {"opacity": 0, "y": 260, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.36, "ease": "power3.out"}, s - 0.22)
sfx("fs-whoosh.wav", s - 0.24, 0.32)
t_l = T(134) - 0.04                                        # „deschide”: the modules light one after another
for k in range(9):
    lit(f"#m9{k}", t_l + k * 0.1, backgroundColor="#ffffff", color="#0B0F17", boxShadow="0 12px 30px rgba(60,108,240,0.16),0 0 0 3px #3C6CF0")
    lit(f"#m9g{k}", t_l + k * 0.1, opacity=1); sfx("tick.wav", t_l + k * 0.1, 0.1)
t_1 = T(135) - 0.04                                        # „o singură aplicație”: the loop closes, 5 → 1
ft("#one1", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1, "duration": 0.18, "ease": "power3.out"}, t_1)
sfx("thud.wav", t_1, 0.5)
chip_to(1, t_1 + 0.05, "aplicație")
to("#chip", {"opacity": 0, "duration": 0.16}, t_1 + 0.22)
t_v = T(139) - 0.04                                        # „vede absolut tot”
punch("#onesys", t_v, 1.025, 0.12)
for k in range(9): pop(f"#m9k{k}", T(140) + k * 0.045, 0.2, 0.3)
sfx("pop.mp3", T(140), 0.26); sfx("tick.wav", T(140) + 0.2, 0.18)

# ================================================================ B_CTA split (51.00–54.53): comment → FlowStone answers „Se poate”
s, e = B[14], TOTAL
skel = ('<div class="igc" id="skel" style="height:112px;overflow:hidden"><div class="iga"></div><div><div class="skl" style="width:300px"></div>'
        '<div class="skl s" style="width:420px"></div></div></div>')
cta = ('<div class="ig abs" id="ig"><div class="ighandle"></div><div class="igt">Comentarii</div>' + skel +
       '<div class="igc grow" id="mine"><div class="iga">tu</div><div><div class="igu">tu <span>acum</span></div><div class="igx">facturile și clienții</div></div></div>'
       '<div class="igc grow rep" id="rep"><div class="iga">' + img("assets/logos/flowstone.png") + '</div><div><div class="igu">flowstoneagy <span>acum</span></div>'
       '<div class="typ3" id="ty"><i></i><i></i><i></i></div>'
       '<div class="igx" id="r1" style="opacity:0"><b class="fsg">Se poate ✓</b></div>'
       '<div class="igx" id="r2" style="opacity:0">Îți scriu de unde începem.</div></div></div>'
       '<div class="iginput"><div class="iga">tu</div><div class="igfield" id="igf"><span class="igph" id="igph">Adaugă un comentariu…</span>'
       '<span class="igtyped" id="igtyped"></span></div><div class="igpost" id="igpost">Postează</div></div>'
       + DEMO.replace('class="demo"', 'class="demo" style="top:24px;right:34px"') + '</div>')
clip("bcta", s - 0.02, e, cta)
ft("#ig", {"opacity": 0, "y": 140}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s)
to("#igf", {"borderColor": "#3C6CF0", "duration": 0.12}, T(154))
t_ty = T(156) - 0.02; TXT = "facturile și clienții"; t_te = T(158) - 0.06
st("#igph", {"display": "none"}, t_ty)
typewrite("#igtyped", TXT, t_ty, t_te - t_ty)
for k in range(8): sfx("caption-mouse-down.wav", t_ty + k * (t_te - t_ty) / 8, 0.1)
to("#igpost", {"color": "#0095f6", "duration": 0.1}, t_te - 0.05)
t_post = t_te + 0.02                                       # „spun”: posted
punch("#igpost", t_post, 0.86, 0.07); sfx("first-click.wav", t_post, 0.4)
st("#igtyped", {"display": "none"}, t_post + 0.08); st("#igph", {"display": "inline"}, t_post + 0.08)
to("#igf", {"borderColor": "#dbdbdb", "duration": 0.1}, t_post + 0.08)
ft("#mine", {"opacity": 0, "height": 0, "paddingTop": 0, "paddingBottom": 0},
   {"opacity": 1, "height": 140, "paddingTop": 16, "paddingBottom": 16, "duration": 0.24, "ease": "back.out(1.6)"}, t_post + 0.06)
sfx("pop.mp3", t_post + 0.08, 0.28)
to("#skel", {"height": 0, "paddingTop": 0, "paddingBottom": 0, "opacity": 0, "duration": 0.24, "ease": "power2.inOut"}, t_post + 0.06)   # the old comment scrolls away: room for the reply
ft("#rep", {"opacity": 0, "height": 0, "paddingTop": 0, "paddingBottom": 0},
   {"opacity": 1, "height": 150, "paddingTop": 16, "paddingBottom": 16, "duration": 0.24, "ease": "back.out(1.5)"}, t_post + 0.18)
ft("#ty", {"opacity": 0}, {"opacity": 1, "duration": 0.08}, t_post + 0.24)
t_r1 = T(161) - 0.10                                       # „se poate”
st("#ty", {"display": "none"}, t_r1)
ft("#r1", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.22, "ease": "back.out(1.7)"}, t_r1)
sfx("thud.wav", t_r1, 0.3)
to("#rep", {"height": 214, "duration": 0.2}, T(163) - 0.08)
ft("#r2", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.22, "ease": "power3.out"}, T(163) - 0.06)
sfx("pop.mp3", T(163) - 0.06, 0.22)
punch("#rep", T(166) - 0.02, 1.03, 0.1)

# ================================================================ mode-change whooshes (every one of his stops)
for a, b in zip(MODES, MODES[1:]):
    if b[1] > HOOK_END + 0.05 and not (a[0] == "split" and b[0] == "full") and not (a[0] == "full" and b[0] == "split"):
        sfx("whoosh-snap.mp3", b[1] - 0.03, 0.18)

# ================================================================ background (white plate, decorative layer)
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 90) % 1820}px;'
                f'width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{260 + k * 520}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:140,y:220,scale:1.15,duration:6,yoyo:true,repeat:9,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:10},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{140 + (k % 4) * 60},duration:{dur},ease:"none",repeat:{int(60 / dur) + 1}}},0);')
    bg.append(f'tl.fromTo("#pt{k}",{{opacity:0.08}},{{opacity:0.45,duration:{dur / 2},yoyo:true,repeat:{int(120 / dur) + 1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5 + k * 2},ease:"none",repeat:12}},{k * 1.5});')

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
