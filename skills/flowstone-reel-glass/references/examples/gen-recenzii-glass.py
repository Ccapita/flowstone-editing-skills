#!/usr/bin/env python3
"""„40 de proiecte, 3 recenzii” (FlowStone, glass, CTA RECENZII). HyperFrames cards on the full 1080x1920 navy plate.

Modes (compose.py puts the video on top): Face = video full screen (hook, drawn in compose) · Split = cards in
y 300-790, video below the seam (y 910) · Full = cards fill y 300-1160, caption lane y ~1250 stays clear.
The agent map (13.30-29.88) sits at y 296-372, so cards under it start at y ~400. Live review counter (compose) at y 192-258.
Writes index.html + ../edit/modes.json + ../edit/sfx_cues.json. Usage: python gen.py ../edit/words.json
"""
import json, sys, os, html
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/words.json"))
WS = d["words"]
import subprocess
TOTAL = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "../edit/cutF.mp4"],
                                   capture_output=True, text=True).stdout), 3)
EXPECT = {3: "40", 8: "Google", 11: "3", 14: "vina", 16: "absolut", 19: "Clienții", 22: "mulțumiți,", 29: "niciodată",
          33: "review,", 34: "așa", 36: "mi-am", 39: "agent", 42: "roagă", 46: "Când", 47: "termin", 50: "fiecare",
          54: "WhatsApp", 56: "mesaj", 58: "link-ul", 60: "spre", 61: "recenzie.", 62: "La", 64: "recenzie", 65: "nouă",
          68: "personal", 70: "aceeași", 71: "zi,", 72: "dar", 73: "dacă", 76: "negativă", 79: "stea,", 80: "nu",
          82: "singur.", 83: "Mi-o", 84: "trimite", 85: "mie", 86: "întâi", 87: "ca", 89: "discut", 92: "clientul",
          95: "întâmplat.", 96: "Astăzi", 98: "pornit", 100: "afacerea", 102: "iar", 104: "30", 106: "zile", 112: "câte",
          113: "recenzii", 117: "strâng.", 118: "Dacă", 123: "afacerea", 127: "agent,", 128: "scrie", 129: "recenzii",
          131: "comentarii", 132: "și", 141: "lasă", 145: "like", 148: "follow."}
for i, t in EXPECT.items():
    assert WS[i]["text"] == t, f"anchor {i}: expected {t!r} got {WS[i]['text']!r}"
def T(i): return round(WS[i]["start"], 3)
def E(i): return round(WS[i]["end"], 3)

MODES = [("face", 0.0, 6.30), ("split", 6.30, 13.30), ("full", 13.30, 18.55), ("split", 18.55, 25.95),
         ("full", 25.95, 29.88), ("split", 29.88, 36.85), ("full", 36.85, 42.23), ("split", 42.23, TOTAL)]
json.dump(MODES, open("../edit/modes.json", "w"))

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
def typewrite(sel, text, t, dur):
    js.append(f"(function(){{const o={{n:0}};const el=document.querySelector({J(sel)});const s={J(text)};"
              f"tl.to(o,{{n:s.length,duration:{dur:.3f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n));}}}},{t:.3f});}})();")
POP_A = {"opacity": 0, "scale": 0.5, "y": 30}
POP_B = {"opacity": 1, "scale": 1, "y": 0, "duration": 0.32, "ease": "back.out(2)"}
def pop(sel, t, s=True):
    ft(sel, POP_A, POP_B, t)
    if s: sfx("pop.mp3", t, 0.28)
def enter(cid, t):  # beat entrance
    ft(f"#{cid}", {"opacity": 0, "y": 30, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.22, "ease": "power3.out"}, t)
def leave(cid, t):
    to(f"#{cid}", {"opacity": 0, "duration": 0.16, "ease": "power2.in"}, t - 0.16)
def tap(sel_ripple, t):
    ft(sel_ripple, {"opacity": 0.9, "scale": 0.2}, {"opacity": 0, "scale": 1.6, "duration": 0.45, "ease": "power2.out"}, t, ir=False)
    sfx("caption-mouse-down.wav", t, 0.5)
def esc(s): return html.escape(s)
STARS = lambda n, cls="": "".join(f'<svg class="st {cls}" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>' for _ in range(n))
TILE = '<img src="assets/logos/flowstone.png" class="fstile"/>'

# ------------------------------------------------------------------ 1. thanks bubbles + empty stars (split)
s, e = MODES[1][1], T(34)
msgs = [("A", "Mersi, arată super! 🙌"), ("I", "Exact ce voiam, mulțumesc!"), ("M", "Clienții deja ne laudă site-ul 😄")]
rows = "".join(f'<div class="tb" id="tb{k}"><span class="av g{k} mid">{a}</span><span class="bub">{esc(m)}</span></div>' for k, (a, m) in enumerate(msgs))
clip("thanks", s, e, f'<div class="tcol">{rows}</div><div class="estars" id="es">{STARS(5, "empty")}</div>', 2)
for k, t in enumerate((T(19) + 0.05, T(22), T(22) + 0.32)):
    ft(f"#tb{k}", {"opacity": 0, "x": -60}, {"opacity": 1, "x": 0, "duration": 0.28, "ease": "back.out(1.7)"}, t); sfx("pop.mp3", t, 0.22)
ft("#es", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.25, "ease": "power3.out"}, T(29))
js.append(f'tl.to("#es",{{keyframes:{{x:[0,-14,12,-8,5,0]}},duration:0.42,immediateRender:false}},{T(33):.3f});')
sfx("thud.wav", T(29), 0.35)
leave("thanks", e)

# ------------------------------------------------------------------ 2. agent tile + ring, sends to clients (split)
s, e = T(34), MODES[1][2]
av = [(150, 360, "A"), (930, 360, "I"), (930, 640, "M")]
avh = "".join(f'<div class="cav" id="ca{k}" style="left:{x - 50}px;top:{y - 50}px"><span class="av g{k} big">{c}</span><span class="ok" id="cok{k}">✓</span></div>' for k, (x, y, c) in enumerate(av))
fly = "".join(f'<img src="assets/icons/WhatsApp.png" class="fly" id="fl{k}"/>' for k in range(3))
clip("agent", s, e, f'<svg class="full" viewBox="0 0 1080 1920"><circle id="ring" cx="540" cy="540" r="170" class="ring"/></svg>'
                    f'<img src="assets/icons/robot.png" class="robo0" id="robo0"/><img src="assets/icons/sparkles.png" class="spk" id="spk"/>'
                    f'<div class="agt" id="agt">{TILE}<img src="assets/icons/robot.png" class="robo" id="robo"/></div>{avh}{fly}', 3)
enter("agent", s)
ft("#ring", {"strokeDashoffset": 1070}, {"strokeDashoffset": 0, "duration": T(39) - T(36), "ease": "power2.inOut"}, T(36))
js.append(f'tl.to("#ring",{{rotation:360,svgOrigin:"540 540",duration:3,ease:"none",immediateRender:false}},{T(39):.3f});')
ft("#agt", {"opacity": 0, "scale": 0.3, "rotation": -15}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.42, "ease": "back.out(2.2)"}, T(39) - 0.05)
sfx("thud.wav", T(39) - 0.05, 0.45); sfx("whoosh-snap.mp3", T(36), 0.22)
ft("#robo0", {"opacity": 0, "scale": 0.3, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.36, "ease": "back.out(2.2)"}, T(36))
sfx("pop.mp3", T(36), 0.28)
ft("#spk", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2)"}, T(37))
js.append(f'tl.to("#robo0",{{y:-14,duration:0.4,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{T(36) + 0.36:.3f});')
to("#robo0", {"opacity": 0, "scale": 0.5, "x": 120, "y": 110, "duration": 0.22, "ease": "power2.in"}, T(39) - 0.12)
to("#spk", {"opacity": 0, "duration": 0.2}, T(39) - 0.1)
pop("#robo", T(39) + 0.12)
for k, (x, y, c) in enumerate(av):
    t = T(42) - 0.1 + k * 0.16
    ft(f"#ca{k}", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.26, "ease": "back.out(2)"}, T(39) + 0.35 + k * 0.08)
    ft(f"#fl{k}", {"opacity": 1, "x": 0, "y": 0, "scale": 0.4}, {"opacity": 1, "x": x - 540, "y": y - 540, "scale": 1, "duration": 0.42, "ease": "power2.inOut"}, t, ir=False)
    to(f"#fl{k}", {"opacity": 0, "duration": 0.1}, t + 0.42)
    ft(f"#cok{k}", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t + 0.4)
    sfx("whoosh-snap.mp3", t, 0.16); sfx("pop.mp3", t + 0.4, 0.2)
leave("agent", e)

# ------------------------------------------------------------------ agent map (13.30-29.88, both modes)
MAP_S, MAP_E = MODES[2][1], MODES[4][2]
nodes = [("assets/icons/check_mark_button.png", "Livrat"), ("assets/icons/WhatsApp.png", "WhatsApp"),
         ("assets/logos/google.svg", "Recenzie"), ("assets/icons/robot.png", "Răspuns"), ("assets/icons/telephone_receiver.png", "Codrin")]
NX = [150, 345, 540, 735, 930]
lines = "".join(f'<line x1="{NX[k] + 40}" y1="334" x2="{NX[k + 1] - 40}" y2="334" class="mline" id="ml{k}"/>' for k in range(4))
nh = "".join(f'<div class="mn" id="mn{k}" style="left:{x - 38}px"><img src="{src}"/></div>' for k, (x, (src, lab)) in enumerate(zip(NX, nodes)))
clip("amap", MAP_S, MAP_E, f'<svg class="full" viewBox="0 0 1080 1920">{lines}</svg>{nh}', 20, "nobg")
ft("#amap", {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, MAP_S)
def node_on(k, t, red=False):
    glow = "0 0 0 3px #ff5470,0 0 34px rgba(255,84,112,0.8)" if red else "0 0 0 3px #3C6CF0,0 0 34px rgba(25,228,248,0.75)"
    ft(f"#mn{k}", {"opacity": 0.35, "scale": 1, "boxShadow": "0 0 0 0 rgba(0,0,0,0)"}, {"opacity": 1, "scale": 1.2, "boxShadow": glow, "duration": 0.25, "ease": "back.out(2.5)"}, t)
    if k > 0:
        ft(f"#ml{k - 1}", {"strokeDashoffset": 120}, {"strokeDashoffset": 0, "duration": 0.25, "ease": "power2.out"}, t - 0.12)
        if red: st(f"#ml{k - 1}", {"stroke": "#ff5470"}, t - 0.12)
def node_done(k, t): to(f"#mn{k}", {"scale": 1, "boxShadow": "0 0 0 2px rgba(94,211,230,0.55)", "duration": 0.2}, t)
node_on(0, T(47)); node_done(0, T(54) - 0.05)
node_on(1, T(54)); node_done(1, T(61) - 0.05)
node_on(2, T(61)); node_done(2, T(68) - 0.05)
node_on(3, T(68)); node_done(3, T(72))
ft("#mn2", {"scale": 1}, {"scale": 1.2, "duration": 0.18, "yoyo": True, "repeat": 1}, T(76))
node_on(4, T(82), red=True)
to("#amap", {"opacity": 0, "duration": 0.18}, MAP_E - 0.18)

# ------------------------------------------------------------------ 3. project delivered (full)
s, e = MODES[2][1], T(50)
site = ('<div class="wbar"><i></i><i></i><i></i><span class="url">clinicadent.ro</span></div>'
        '<div class="site"><div class="shero"><b>Zâmbete sănătoase</b><span></span><span class="s2"></span><em>Programează-te</em></div>'
        '<div class="scards"><i></i><i></i><i></i></div></div>')
clip("proj", s, e, f'<div class="bwin fsedge abs" id="bw">{site}<div class="stat" id="stw">În lucru</div>'
                   f'<div class="stat ok" id="sto">Livrat ✓</div></div>', 4)
ft("#bw", {"opacity": 0, "y": 80, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "power3.out"}, s + 0.02)
to("#stw", {"opacity": 0, "scale": 0.6, "duration": 0.12}, T(47))
ft("#sto", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2.6)"}, T(47) + 0.06)
sfx("caption-mouse-down.wav", T(47), 0.5); sfx("pop.mp3", T(47) + 0.06, 0.3)
to("#bw", {"opacity": 0, "y": -120, "scale": 0.8, "duration": 0.2, "ease": "power2.in"}, e - 0.2)

# ------------------------------------------------------------------ 4. WhatsApp message with the review link (full)
s, e = T(50) - 0.1, MODES[2][2]
wa_msg = "Salut, Andrei! 👋 Mulțumim că ai lucrat cu noi. Ne-ar ajuta mult o recenzie:"
phone_wa = (f'<div class="phw"><div class="phone" id="ph1"><div class="scr wa">'
            f'<div class="wahead"><span class="back">‹</span><img src="assets/logos/flowstone.png" class="wav"/><div><b>FlowStone</b><i>Cont business</i></div></div>'
            f'<div class="wabody"><div class="wdate">Astăzi</div>'
            f'<div class="wbub in" id="wb"><span>{esc(wa_msg)}</span>'
            f'<a class="wlink" id="wl">g.page/r/flowstone/review</a>'
            f'<div class="wprev" id="wp"><img src="assets/logos/google.svg"/><div><b>FlowStone</b><i>Lasă o recenzie pe Google</i></div></div>'
            f'<em class="wt">14:21</em><span class="rip" id="rp1"></span></div></div>'
            f'<div class="gsheet" id="gs"><div class="gh"><img src="assets/logos/google.svg"/><b>FlowStone</b></div>'
            f'<div class="gst">{STARS(5, "gy")}</div><div class="gbox">Spune-le altora cum a fost…</div></div>'
            f'</div></div></div>')
clip("wa", s, e, phone_wa, 5)
ft("#ph1", {"opacity": 0, "y": 420}, {"opacity": 1, "y": 0, "duration": 0.38, "ease": "power3.out"}, s)
sfx("whoosh-snap.mp3", s, 0.3)
ft("#wb", {"opacity": 0, "y": 40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(56) - 0.05)
sfx("pop.mp3", T(56) - 0.05, 0.32)
ft("#wl", {"opacity": 0}, {"opacity": 1, "duration": 0.15}, T(58))
ft("#wp", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.25, "ease": "power3.out"}, T(58) + 0.1)
ft("#wl", {"backgroundColor": "rgba(83,189,235,0)"}, {"backgroundColor": "rgba(83,189,235,0.28)", "duration": 0.2, "yoyo": True, "repeat": 1}, T(59))
tap("#rp1", T(60))
ft("#gs", {"y": 620}, {"y": 0, "duration": 0.32, "ease": "power3.out"}, T(61) - 0.04)
sfx("whoosh-snap.mp3", T(61) - 0.04, 0.22)
for k in range(5):
    ft(f"#gs .st:nth-child({k + 1})", {"fill": "rgba(0,0,0,0)", "scale": 1}, {"fill": "#fbbc04", "scale": 1.25, "duration": 0.08, "yoyo": True, "repeat": 1}, T(61) + 0.22 + k * 0.05)
    st(f"#gs .st:nth-child({k + 1})", {"fill": "#fbbc04"}, T(61) + 0.38 + k * 0.05)
sfx("pop.mp3", T(61) + 0.3, 0.2)

# ------------------------------------------------------------------ 5. 5-star review + personal reply (split)
s, e = MODES[3][1], T(72)
rv5 = ("", "Gata în 2 săptămâni", ", arată super!")
reply5 = "Mulțumim, Andrei! Ne bucurăm că 2 săptămâni au fost de ajuns. Spor cu site-ul nou! 🙌"
clip("rev5", s, e,
     f'<div class="rcard fsedge abs" id="r5"><div class="rhead"><span class="av g0 mid">A</span><div class="rmeta"><b>Andrei Popa</b>'
     f'<div class="rst">{STARS(5, "gy on")}<i>acum 2 ore</i><span class="nou" id="nou">Nou</span></div></div><img src="assets/logos/google.svg" class="rg"/></div>'
     f'<p class="rtx">{esc(rv5[0])}<mark id="mk5">{esc(rv5[1])}</mark>{esc(rv5[2])}</p></div>'
     f'<div class="reply fsedge abs" id="rp5"><div class="rph"><img src="assets/icons/robot.png"/><b>Răspunsul proprietarului</b>'
     f'<span class="ago" id="ago">acum 3 min</span></div><p class="rptx"><span id="rt5"></span><span class="cur">▋</span></p></div>', 6)
ft("#r5", {"opacity": 0, "x": 160}, {"opacity": 1, "x": 0, "duration": 0.32, "ease": "power3.out"}, s + 0.06)
sfx("whoosh-snap.mp3", s + 0.06, 0.2)
pop("#nou", T(65))
ft("#mk5", {"backgroundSize": "0% 100%"}, {"backgroundSize": "100% 100%", "duration": 0.45, "ease": "power2.out"}, T(66))
ft("#rp5", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.26, "ease": "power3.out"}, T(68) - 0.15)
typewrite("#rt5", reply5, T(68), T(71) - T(68))
for k in range(5): sfx("caption-mouse-down.wav", T(68) + k * (T(71) - T(68)) / 5, 0.16)
pop("#ago", T(71))
leave("rev5", e)

# ------------------------------------------------------------------ 6. 1-star review, reply waits for approval (split)
s, e = T(72), MODES[3][2]
clip("rev1", s, e,
     f'<div class="rcard fsedge abs bad" id="r1"><div class="rhead"><span class="av g2 mid">M</span><div class="rmeta"><b>Mihai P.</b>'
     f'<div class="rst" id="r1s">{STARS(1, "red")}{STARS(4, "empty sm")}<i>acum 5 min</i></div></div><img src="assets/logos/google.svg" class="rg"/></div>'
     f'<p class="rtx">Nu mi-a răspuns nimeni la telefon.</p></div>'
     f'<div class="reply fsedge abs" id="rp1b"><div class="rph"><img src="assets/icons/robot.png"/><b>Răspunsul proprietarului</b></div>'
     f'<p class="rptx dim"><span class="cur">▋</span></p><div class="wait" id="wait">🔒 Așteaptă aprobarea</div></div>', 7)
ft("#r1", {"opacity": 0, "x": 160}, {"opacity": 1, "x": 0, "duration": 0.32, "ease": "power3.out"}, T(73))
sfx("whoosh-snap.mp3", T(73), 0.22)
ft("#r1s .st.red", {"fill": "rgba(0,0,0,0)", "scale": 0.5}, {"fill": "#ff5470", "scale": 1, "duration": 0.3, "ease": "back.out(3)"}, T(79))
js.append(f'tl.to("#r1",{{keyframes:{{x:[0,-16,14,-9,5,0]}},duration:0.4,immediateRender:false}},{T(79) + 0.05:.3f});')
sfx("thud.wav", T(79), 0.5)
ft("#rp1b", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.24, "ease": "power3.out"}, T(80))
ft("#wait", {"opacity": 0, "scale": 1.5}, {"opacity": 1, "scale": 1, "duration": 0.3, "ease": "back.out(2.4)"}, T(82))
sfx("thud.wav", T(82), 0.3)
leave("rev1", e)

# ------------------------------------------------------------------ 7. phone: notification -> chat with buttons -> call (full)
s, e = MODES[4][1], MODES[4][2]
note = "Recenzie de 1★ de la Mihai P.: „Nu mi-a răspuns nimeni la telefon.” Nu răspund până nu vorbești cu el."
phone2 = (f'<div class="phw"><div class="phone" id="ph2"><div class="scr lock">'
          f'<div class="lk"><div class="ldate">vineri, 10 octombrie</div><div class="ltime">14:32</div></div>'
          f'<div class="notif" id="nt"><div class="nh"><img src="assets/icons/WhatsApp.png"/><b>Agent recenzii</b><i>acum</i></div>'
          f'<p>⚠️ {esc(note)}</p><span class="rip" id="rp2"></span></div>'
          f'<div class="scr wa chat" id="ch"><div class="wahead"><span class="back">‹</span><img src="assets/icons/robot.png" class="wav rb"/><div><b>Agent recenzii</b><i>online</i></div></div>'
          f'<div class="wabody"><div class="wbub in"><span>⚠️ {esc(note)}</span><em class="wt">14:32</em></div>'
          f'<div class="wbtn" id="bt0">📞 Sun clientul<span class="rip" id="rp3"></span></div><div class="wbtn" id="bt1">✓ Aprob răspunsul</div></div></div>'
          f'<div class="scr call" id="cl"><div class="cav2"><span class="ring r1" id="cr1"></span><span class="ring r2" id="cr2"></span><span class="av g2 huge">M</span></div>'
          f'<div class="cname">Mihai P.</div><div class="cstate"><span id="cs1">se apelează…</span><span id="cs2">00:01</span></div>'
          f'<div class="cbtns"><i>🔇</i><i>🔊</i><i class="end">✆</i></div></div>'
          f'</div></div></div>')
clip("phone", s, e, phone2, 8)
ft("#ph2", {"opacity": 0, "y": 420}, {"opacity": 1, "y": 0, "duration": 0.36, "ease": "power3.out"}, s)
sfx("whoosh-snap.mp3", s, 0.28)
ft("#nt", {"opacity": 0, "y": -160}, {"opacity": 1, "y": 0, "duration": 0.34, "ease": "back.out(1.6)"}, T(84) - 0.05)
sfx("ding.wav", T(84) - 0.05, 0.55)
ft("#nt", {"scale": 1}, {"scale": 1.04, "duration": 0.12, "yoyo": True, "repeat": 1}, T(85))
tap("#rp2", T(86) + 0.05)
ft("#ch", {"opacity": 0, "scale": 0.94}, {"opacity": 1, "scale": 1, "duration": 0.24, "ease": "power3.out"}, T(86) + 0.2)
ft("#bt0", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.2}, T(87) - 0.05)
ft("#bt1", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.2}, T(87) + 0.05)
tap("#rp3", T(89))
ft("#bt0", {"backgroundColor": "rgba(37,211,102,0)"}, {"backgroundColor": "rgba(37,211,102,0.3)", "duration": 0.14, "yoyo": True, "repeat": 1}, T(89))
ft("#cl", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, T(89) + 0.35)
sfx("whoosh-snap.mp3", T(89) + 0.35, 0.2); sfx("ring.wav", T(89) + 0.55, 0.32)
for k, sel in enumerate(("#cr1", "#cr2")):
    js.append(f'tl.fromTo("{sel}",{{scale:1,opacity:0.6}},{{scale:1.7,opacity:0,duration:1.0,repeat:2,ease:"power1.out",immediateRender:false}},{T(89) + 0.4 + k * 0.5:.3f});')
st("#cs1", {"display": "none"}, T(95)); st("#cs2", {"display": "inline"}, T(95))
sfx("pop.mp3", T(95), 0.25)

# ------------------------------------------------------------------ 8. n8n workflow switched on (split)
s, e = MODES[5][1], T(102)
wn = [("assets/icons/check_mark_button.png", "Proiect livrat"), ("assets/icons/WhatsApp.png", "WhatsApp"),
      ("assets/logos/google.svg", "Recenzie nouă"), ("assets/logos/claude.svg", "Claude"), ("assets/icons/telephone_receiver.png", "Aprobare")]
WX = [110, 310, 510, 710, 910]
wl = "".join(f'<path d="M {WX[k] + 62} 560 L {WX[k + 1] - 62} 560" class="nl" id="nl{k}"/>' for k in range(4))
wnh = "".join(f'<div class="wn" id="wn{k}" style="left:{x - 102}px"><div class="wnb"><img src="{src}"/><span class="wck" id="wc{k}">✓</span></div><i>{esc(lab)}</i></div>'
              for k, (x, (src, lab)) in enumerate(zip(WX, wn)))
clip("n8n", s, e,
     f'<div class="n8 fsedge abs" id="n8"><div class="n8h"><img src="assets/logos/n8n.svg" class="n8l"/><b>Agent recenzii</b><span class="sep">·</span>{TILE.replace("fstile", "n8t")}'
     f'<b>FlowStone</b><div class="tg" id="tg"><span class="tl" id="tgl">Inactive</span><span class="tl on" id="tga">Active</span><span class="sw" id="sw"><i id="kn"></i></span></div></div>'
     f'<svg class="full" viewBox="0 0 1080 1920">{wl}</svg>{wnh}</div>', 9)
ft("#n8", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.3, "ease": "power3.out"}, s + 0.04)
to("#kn", {"x": 46, "duration": 0.22, "ease": "power2.inOut"}, T(98))
to("#sw", {"backgroundColor": "#2ab27b", "duration": 0.22}, T(98))
st("#tgl", {"display": "none"}, T(98) + 0.1); st("#tga", {"display": "inline"}, T(98) + 0.1)
sfx("caption-mouse-down.wav", T(98), 0.55)
for k in range(5):
    t = T(98) + 0.25 + k * 0.22
    ft(f"#wn{k} .wnb", {"boxShadow": "0 0 0 2px rgba(255,255,255,0.12)"}, {"boxShadow": "0 0 0 3px #2ab27b,0 0 30px rgba(42,178,123,0.6)", "duration": 0.18}, t)
    ft(f"#wc{k}", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.2, "ease": "back.out(3)"}, t + 0.05)
    if k < 4: ft(f"#nl{k}", {"stroke": "#555b66"}, {"stroke": "#2ab27b", "duration": 0.18}, t + 0.1)
    sfx("pop.mp3", t, 0.14)
leave("n8n", e)

# ------------------------------------------------------------------ 9. 30 days on the calendar, 3 -> ? (split)
s, e = T(102), MODES[5][2]
clip("days", s, e,
     f'<div class="cal" id="cal"><div class="calh" id="calm">OCT</div><div class="cald" id="cald">10</div></div>'
     f'<div class="cnt" id="cnt"><div class="cpill"><span class="gw"><img src="assets/logos/google.svg"/></span><b>★ 5,0</b></div>'
     f'<div class="cbig"><span class="c3" id="c3">3</span><span class="carr" id="carr">→</span><span class="cq fsg" id="cq">?</span></div></div>', 10)
ft("#cal", {"opacity": 0, "scale": 0.6, "rotation": -8}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.32, "ease": "back.out(2)"}, s + 0.05)
dates = [("OCT", str(x)) for x in range(11, 32)] + [("NOV", str(x)) for x in range(1, 10)]
fl_s, fl_d = T(104), T(106) + 0.3 - T(104)
js.append("(function(){const D=" + J(dates) + ";const o={n:0};const m=document.getElementById('calm'),dd=document.getElementById('cald');"
          f"tl.to(o,{{n:D.length,duration:{fl_d:.3f},ease:'power1.in',immediateRender:false,onUpdate:()=>{{const k=Math.min(D.length,Math.round(o.n));"
          "if(k>0){m.textContent=D[k-1][0];dd.textContent=D[k-1][1];}else{m.textContent='OCT';dd.textContent='10';}}},"
          f"{fl_s:.3f});}})();")
for k in range(8): sfx("caption-mouse-down.wav", fl_s + k * fl_d / 8, 0.14)
ft("#cal", {"scale": 1}, {"scale": 1.1, "duration": 0.14, "yoyo": True, "repeat": 1}, fl_s + fl_d)
ft("#cnt .cpill", {"opacity": 0, "x": 120}, {"opacity": 1, "x": 0, "duration": 0.3, "ease": "power3.out"}, T(108))
sfx("whoosh-snap.mp3", T(108), 0.2)
ft("#cnt .c3", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1, "duration": 0.32, "ease": "back.out(2.4)"}, T(112))
sfx("pop.mp3", T(112), 0.25)
ft("#carr", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": 0.22}, T(113) + 0.3)
ft("#cq", {"opacity": 0, "scale": 0.3, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": 0.36, "ease": "back.out(2.6)"}, T(117))
sfx("pop.mp3", T(117), 0.3)
leave("days", e)

# ------------------------------------------------------------------ 10. CTA: agent + IG comments typing RECENZII (full)
s, e = MODES[6][1], MODES[6][2]
clip("cta", s, e,
     f'<div class="agt2" id="agt2">{TILE}<img src="assets/icons/robot.png" class="robo"/></div>'
     f'<div class="igs" id="igs"><div class="igbar"></div><div class="igt">Comentarii</div>'
     f'<div class="igc new" id="ign"><span class="av g1 sm">T</span><div><b>tu</b><p>RECENZII</p></div><i>♡</i></div>'
     f'<div class="igold" id="igold"><div class="igc"><span class="av g0 sm">A</span><div><b>andrei.dev</b><p>Super idee 🔥</p></div><i>♡</i></div>'
     f'<div class="igc"><span class="av g2 sm">I</span><div><b>ioana.studio</b><p>Cât durează să-l pui?</p></div><i>♡</i></div></div>'
     f'<div class="igin"><span class="av g1 sm">T</span><div class="igf"><span id="igph" class="ph">Adaugă un comentariu…</span><span id="igtx" class="on"></span><span class="cur" id="igcur">▋</span></div>'
     f'<b class="post" id="post">Postează</b><span class="rip" id="rp4"></span></div></div>', 11)
ft("#agt2", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1, "duration": 0.4, "ease": "back.out(2.2)"}, T(118))
sfx("thud.wav", T(118), 0.35)
ft("#igs", {"y": 700}, {"y": 0, "duration": 0.4, "ease": "power3.out"}, T(118) + 0.3)
sfx("whoosh-snap.mp3", T(118) + 0.3, 0.22)
ft("#agt2", {"scale": 1}, {"scale": 1.14, "duration": 0.16, "yoyo": True, "repeat": 1}, T(127))
st("#igph", {"display": "none"}, T(129) - 0.01)
typewrite("#igtx", "RECENZII", T(129), 0.45)
for k in range(4): sfx("caption-mouse-down.wav", T(129) + k * 0.11, 0.25)
ft("#post", {"opacity": 0.4}, {"opacity": 1, "duration": 0.12}, T(129) + 0.45)
tap("#rp4", T(131))
ft("#ign", {"opacity": 0, "x": -50, "scale": 0.9}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.3, "ease": "back.out(1.8)"}, T(131) + 0.1)
st("#igtx", {"display": "none"}, T(131) + 0.12); st("#igph", {"display": "inline"}, T(131) + 0.12)
ft("#igold", {"y": -114}, {"y": 0, "duration": 0.3, "ease": "power3.out"}, T(131) + 0.1)
sfx("ding.wav", T(131) + 0.1, 0.35)

# ------------------------------------------------------------------ 11. like + follow (split)
s, e = MODES[7][1], TOTAL
clip("follow", s, e,
     f'<div class="igp fsedge abs" id="igp"><div class="igav"><span class="igring"></span>{TILE}</div>'
     f'<div class="ign"><b>FlowStone Agency</b><i>@flowstoneagy</i></div>'
     f'<div class="igrow"><div class="heart" id="hr"><svg viewBox="0 0 24 24"><path id="hp" d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.1 4.3 2.6.7-1.5 2.2-2.6 4.3-2.6 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg>'
     f'<span class="burst" id="hb"></span></div>'
     f'<div class="fbtn" id="fb"><span id="fb1">Urmărește</span><span id="fb2">Urmărești ✓</span></div></div><span class="rip" id="rp5b"></span></div>', 12)
ft("#igp", {"opacity": 0, "y": 60, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.32, "ease": "back.out(1.6)"}, s + 0.05)
sfx("whoosh-snap.mp3", s + 0.05, 0.2)
ft("#hp", {"fill": "rgba(255,48,64,0)", "stroke": "#ffffff"}, {"fill": "#ff3040", "stroke": "#ff3040", "duration": 0.12}, T(145))
ft("#hr", {"scale": 1}, {"scale": 1.35, "duration": 0.14, "yoyo": True, "repeat": 1, "ease": "power2.out"}, T(145))
ft("#hb", {"opacity": 1, "scale": 0.3}, {"opacity": 0, "scale": 1.8, "duration": 0.45, "ease": "power2.out"}, T(145), ir=False)
sfx("caption-mouse-down.wav", T(145), 0.5); sfx("pop.mp3", T(145) + 0.02, 0.3)
st("#fb1", {"display": "none"}, T(148)); st("#fb2", {"display": "inline"}, T(148))
to("#fb", {"backgroundColor": "#363636", "duration": 0.15}, T(148))
ft("#fb", {"scale": 1}, {"scale": 0.92, "duration": 0.08, "yoyo": True, "repeat": 1}, T(148))
sfx("caption-mouse-down.wav", T(148), 0.5); sfx("pop.mp3", T(148) + 0.04, 0.25)

# ------------------------------------------------------------------ background layer
NP = 22
parts = "".join(f'<span class="pt" id="pt{k}" style="left:{(k * 131 + 40) % 1040}px;top:{(k * 173 + 60) % 1800}px;width:{5 + (k % 3) * 3}px;height:{5 + (k % 3) * 3}px;opacity:{0.12 + 0.2 * ((k * 7) % 5) / 5:.2f}"></span>' for k in range(NP))
streaks = "".join(f'<span class="stk" id="stk{k}" style="top:{160 + k * 420}px"></span>' for k in range(4))
bg = ['tl.to("#glow",{x:120,y:60,scale:1.15,duration:6,yoyo:true,repeat:7,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:8},0);']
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
.full{position:absolute;left:0;top:0;width:1080px;height:1920px}
.ui,.ui *{font-family:-apple-system,"SF Pro Text","Helvetica Neue",system-ui,sans-serif}
.cur{color:%A%;animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
.rip{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,0.55);opacity:0;pointer-events:none}
.av{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:800;color:#fff;width:64px;height:64px;font-size:30px;flex:none}
.av.g0{background:linear-gradient(135deg,#19E4F8,#3C6CF0)}.av.g1{background:linear-gradient(135deg,#3C6CF0,#8828DE)}.av.g2{background:linear-gradient(135deg,#ff8a5c,#ff5470)}
.av.big{width:100px;height:100px;font-size:44px}.av.mid{width:76px;height:76px;font-size:34px}.av.sm{width:58px;height:58px;font-size:26px}.av.huge{width:220px;height:220px;font-size:100px}
.st{width:44px;height:44px;fill:none;stroke:#fbbc04;stroke-width:1.6;stroke-linejoin:round}
.st.empty{stroke:#5d6880}.st.on{fill:#fbbc04}.st.red{stroke:#ff5470}.st.sm{width:40px;height:40px}
/* thanks */
.tcol{position:absolute;left:60px;top:330px;display:flex;flex-direction:column;gap:24px}
.tb{display:flex;align-items:center;gap:18px}
.bub{background:#1f2c33;border-radius:8px 28px 28px 28px;padding:20px 30px;font-size:42px;font-weight:600;color:#e9edef;box-shadow:0 8px 30px rgba(0,0,0,0.35)}
.estars{position:absolute;left:0;right:0;top:680px;display:flex;justify-content:center;gap:22px}
.estars .st{width:100px;height:100px;stroke-width:1.4}
/* agent */
.ring{fill:none;stroke:url(#fsg);stroke-width:8;stroke-linecap:round;stroke-dasharray:1070;stroke-dashoffset:1070;filter:drop-shadow(0 0 14px rgba(60,108,240,0.8))}
.agt{position:absolute;left:430px;top:430px;width:220px;height:220px}
.agt .fstile,.agt2 .fstile{width:220px;height:220px}
.robo0{position:absolute;left:430px;top:430px;width:220px;height:220px;filter:drop-shadow(0 16px 40px rgba(0,0,0,0.5))}
.spk{position:absolute;left:640px;top:380px;width:110px;height:110px}
.robo{position:absolute;right:-46px;bottom:-40px;width:120px;height:120px;filter:drop-shadow(0 10px 20px rgba(0,0,0,0.5))}
.cav{position:absolute;width:100px;height:100px}
.cav .ok{position:absolute;right:-12px;bottom:-8px;width:44px;height:44px;border-radius:50%;background:#25D366;color:#fff;font-weight:900;font-size:26px;display:flex;align-items:center;justify-content:center;border:3px solid #0B0F17}
.fly{position:absolute;left:510px;top:510px;width:60px;height:60px;opacity:0}
/* agent map */
.nobg{pointer-events:none}
.mline{stroke:url(#fsg);stroke-width:5;stroke-linecap:round;stroke-dasharray:120;stroke-dashoffset:120}
.mn{position:absolute;top:296px;width:76px;height:76px;border-radius:24px;background:#151b28;display:flex;align-items:center;justify-content:center;opacity:0.35;box-shadow:0 0 0 2px rgba(255,255,255,0.12)}
.mn img{width:46px;height:46px;object-fit:contain}
/* browser window */
.bwin{position:absolute;left:130px;top:480px;width:820px;height:560px;border-radius:28px;background:#121826;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,0.5)}
.wbar{height:58px;background:#1b2234;display:flex;align-items:center;gap:12px;padding:0 22px}
.wbar i{width:16px;height:16px;border-radius:50%;background:#ff5f57}.wbar i:nth-child(2){background:#febc2e}.wbar i:nth-child(3){background:#28c840}
.url{margin-left:18px;flex:1;background:#0e1320;border-radius:12px;padding:8px 18px;font-size:24px;color:#aeb8cc;font-weight:600}
.site{padding:30px}
.shero{height:260px;border-radius:20px;background:linear-gradient(135deg,#e8f6ff,#cfe7ff);padding:34px;display:flex;flex-direction:column;gap:16px}
.shero b{font-size:44px;color:#0f2a44;font-weight:900}.shero span{height:16px;width:70%;border-radius:8px;background:#9db8d4}.shero .s2{width:50%}
.shero em{margin-top:auto;align-self:flex-start;font-style:normal;background:#1b6ef3;color:#fff;font-weight:800;font-size:24px;border-radius:14px;padding:12px 22px}
.scards{display:flex;gap:18px;margin-top:22px}.scards i{flex:1;height:120px;border-radius:16px;background:#1d2538}
.stat{position:absolute;right:26px;top:76px;border-radius:40px;padding:12px 26px;font-size:30px;font-weight:900;background:#2a3245;color:#aeb8cc}
.stat.ok{background:%GRAD%;color:#fff;opacity:0;box-shadow:0 0 40px rgba(60,108,240,0.6)}
/* phone */
.phw{position:absolute;left:255px;top:392px;width:570px;height:760px;transform:scale(1.2);transform-origin:50% 0}
.phone{position:absolute;left:0;top:0;width:570px;height:760px;border-radius:64px;background:#05070b;padding:14px;box-shadow:0 0 0 3px #2a2f3a,0 40px 90px rgba(0,0,0,0.55),0 0 80px rgba(60,108,240,0.18)}
.scr{position:absolute;inset:14px;border-radius:52px;overflow:hidden}
.wa{background:#0b141a}
.wahead{height:110px;background:#1f2c33;display:flex;align-items:center;gap:16px;padding:26px 22px 0}
.wahead .back{font-size:54px;color:#e9edef;font-weight:300;margin-top:-8px}
.wav{width:58px;height:58px;border-radius:16px}.wav.rb{border-radius:50%;background:#26343d;padding:6px}
.wahead b{display:block;font-size:28px;color:#e9edef}.wahead i{font-style:normal;font-size:20px;color:#8696a0}
.wabody{padding:20px 20px;display:flex;flex-direction:column;gap:12px}
.wdate{align-self:center;background:#182229;color:#8696a0;font-size:20px;border-radius:10px;padding:6px 14px}
.wbub{position:relative;max-width:92%;background:#1f2c33;border-radius:6px 22px 22px 22px;padding:16px 18px 30px;font-size:26px;line-height:1.35;color:#e9edef;overflow:hidden}
.wlink{display:block;margin-top:8px;color:#53bdeb;text-decoration:underline;border-radius:6px;opacity:0}
.wprev{margin-top:12px;display:flex;gap:14px;align-items:center;background:#182229;border-radius:12px;padding:12px;opacity:0}
.wprev img{width:52px;height:52px;background:#fff;border-radius:12px;padding:6px}.wprev b{display:block;font-size:24px}.wprev i{font-style:normal;font-size:20px;color:#8696a0}
.wt{position:absolute;right:14px;bottom:8px;font-style:normal;font-size:18px;color:#8696a0}
.wbub .rip{left:90px;top:150px}
.gsheet{position:absolute;left:0;right:0;bottom:0;height:330px;background:#303134;border-radius:34px 34px 0 0;padding:28px;display:flex;flex-direction:column;gap:22px;transform:translateY(620px)}
.gh{display:flex;align-items:center;gap:14px}.gh img{width:48px;height:48px;background:#fff;border-radius:50%;padding:6px}.gh b{font-size:30px;color:#e8eaed}
.gst{display:flex;justify-content:center;gap:12px}.gst .st{width:70px;height:70px;stroke:#9aa0a6}
.gbox{border:2px solid #5f6368;border-radius:14px;padding:18px;font-size:22px;color:#9aa0a6}
/* review cards */
.rcard{position:absolute;left:60px;right:60px;top:398px;border-radius:28px;background:%CARD%;padding:24px 30px;box-shadow:0 0 50px rgba(60,108,240,0.18)}
.rhead{display:flex;align-items:center;gap:18px}
.rmeta b{font-size:36px;font-weight:800}.rst{display:flex;align-items:center;gap:4px;margin-top:4px}.rst .st{width:40px;height:40px}
.rst i{font-style:normal;color:#8b93a3;font-size:22px;margin-left:12px;font-weight:600}
.nou{margin-left:12px;background:#1a73e8;color:#fff;font-size:20px;font-weight:800;border-radius:8px;padding:3px 10px}
.rg{margin-left:auto;width:52px;height:52px;background:#fff;border-radius:50%;padding:7px}
.rtx{margin-top:16px;font-size:42px;font-weight:600;line-height:1.35;color:#eef2f8}
mark{color:#fff;background:linear-gradient(90deg,rgba(25,228,248,0.45),rgba(136,40,222,0.45)) no-repeat;background-size:0% 100%;border-radius:8px;padding:0 4px}
.rcard.bad{box-shadow:0 0 50px rgba(255,84,112,0.25)}
.reply{position:absolute;left:110px;right:60px;top:606px;border-radius:24px;background:rgba(17,23,36,0.92);padding:18px 26px;min-height:150px}
.rph{display:flex;align-items:center;gap:12px}.rph img{width:40px;height:40px}.rph b{font-size:24px;color:#aeb8cc;font-weight:800}
.ago{margin-left:auto;background:%GRAD%;border-radius:20px;padding:4px 14px;font-size:22px;font-weight:800}
.rptx{margin-top:8px;font-size:29px;font-weight:600;line-height:1.35;color:#eef2f8;white-space:pre-wrap}
.rptx.dim{color:#5d6880}
.wait{position:absolute;right:24px;bottom:18px;border:2px solid #ff5470;color:#ff8a9c;border-radius:30px;padding:8px 20px;font-size:26px;font-weight:800;background:rgba(255,84,112,0.12)}
/* lock screen / chat / call */
.lock{background:radial-gradient(500px 400px at 20% 10%,rgba(25,228,248,0.35),transparent 70%),radial-gradient(500px 500px at 90% 90%,rgba(136,40,222,0.5),transparent 70%),#0d1222}
.lk{text-align:center;padding-top:70px}.ldate{font-size:26px;font-weight:600;color:#dfe6f5}.ltime{font-size:120px;font-weight:300;letter-spacing:-3px;line-height:1.05}
.notif{position:absolute;left:16px;right:16px;top:300px;background:rgba(40,46,62,0.88);border-radius:30px;padding:20px 22px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,0.4)}
.nh{display:flex;align-items:center;gap:12px}.nh img{width:40px;height:40px;border-radius:10px}.nh b{font-size:24px}.nh i{margin-left:auto;font-style:normal;color:#aab3c5;font-size:20px}
.notif p{margin-top:10px;font-size:24px;line-height:1.35;color:#eef2f8}.notif .rip{left:200px;top:60px}
.chat{opacity:0}
.wbtn{position:relative;max-width:92%;background:#1f2c33;border-radius:16px;padding:18px;text-align:center;font-size:26px;font-weight:700;color:#53bdeb;overflow:hidden}
.wbtn .rip{left:180px;top:-30px}
.call{opacity:0;background:linear-gradient(180deg,#1b2338,#0b0f17);display:flex;flex-direction:column;align-items:center;padding-top:90px;gap:20px}
.cav2{position:relative;width:220px;height:220px}.cav2 .ring{position:absolute;inset:0;border-radius:50%;border:3px solid #5ED3E6;opacity:0}
.cname{font-size:48px;font-weight:700;margin-top:20px}.cstate{font-size:28px;color:#aab3c5}#cs2{display:none}
.cbtns{position:absolute;bottom:60px;left:0;right:0;display:flex;justify-content:center;gap:40px}
.cbtns i{font-style:normal;width:96px;height:96px;border-radius:50%;background:rgba(255,255,255,0.12);display:flex;align-items:center;justify-content:center;font-size:40px}
.cbtns i.end{background:#ff3b30;transform:rotate(135deg)}
/* n8n */
.n8{position:absolute;left:40px;right:40px;top:310px;height:470px;border-radius:26px;background:#232428;background-image:radial-gradient(rgba(255,255,255,0.09) 1.5px,transparent 1.5px);background-size:26px 26px;overflow:hidden}
.n8h{position:absolute;left:0;right:0;top:0;height:86px;background:#2e2f34;display:flex;align-items:center;gap:14px;padding:0 24px;font-size:28px}
.n8l{width:56px;height:30px;object-fit:contain}.n8t{width:42px;height:42px;border-radius:10px}.sep{color:#7d818a}
.tg{margin-left:auto;display:flex;align-items:center;gap:12px}.tl{font-size:24px;font-weight:700;color:#9a9ea7}.tl.on{display:none;color:#2ab27b}
.sw{position:relative;width:92px;height:46px;border-radius:23px;background:#555b66}.sw i{position:absolute;left:4px;top:4px;width:38px;height:38px;border-radius:50%;background:#fff}
.n8 .full{left:-40px;top:-310px}
.nl{stroke:#555b66;stroke-width:4;fill:none}
.wn{position:absolute;top:186px;width:124px;display:flex;flex-direction:column;align-items:center;gap:12px}
.wnb{position:relative;width:124px;height:124px;border-radius:22px;background:#313338;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px rgba(255,255,255,0.12)}
.wnb img{width:62px;height:62px;object-fit:contain}
.wck{position:absolute;right:-12px;top:-12px;width:40px;height:40px;border-radius:50%;background:#2ab27b;font-size:24px;font-weight:900;display:flex;align-items:center;justify-content:center;opacity:0}
.wn i{font-style:normal;font-size:21px;font-weight:700;color:#c9ccd2;text-align:center;white-space:nowrap}
/* days */
.cal{position:absolute;left:110px;top:350px;width:330px;height:360px;border-radius:44px;background:#f4f6fb;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,0.5),0 0 60px rgba(60,108,240,0.25)}
.calh{height:96px;background:#ff3b30;color:#fff;font-size:52px;font-weight:900;display:flex;align-items:center;justify-content:center;letter-spacing:4px}
.cald{height:264px;color:#141a28;font-size:190px;font-weight:800;display:flex;align-items:center;justify-content:center;letter-spacing:-6px}
.cnt{position:absolute;left:500px;top:370px;width:520px;display:flex;flex-direction:column;align-items:center;gap:26px}
.cpill{display:flex;align-items:center;gap:16px;background:%CARD%;border-radius:50px;padding:12px 30px 12px 12px;box-shadow:0 0 0 2px rgba(94,211,230,0.35)}
.gw{width:70px;height:70px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center}.gw img{width:46px;height:46px}
.cpill b{font-size:44px;font-weight:900;color:#fbbc04}
.cbig{display:flex;align-items:center;gap:24px;font-weight:900;line-height:1}
.c3{font-size:200px;letter-spacing:-6px}.carr{font-size:110px;color:#8b93a3}.cq{font-size:220px}
/* cta */
.agt2{position:absolute;left:430px;top:330px;width:220px;height:220px}
.igs{position:absolute;left:80px;right:80px;top:620px;height:560px;border-radius:40px 40px 0 0;background:#262626;padding:16px 34px;overflow:hidden}
.igbar{width:90px;height:8px;border-radius:4px;background:#5a5a5a;margin:0 auto 14px}
.igt{text-align:center;font-size:32px;font-weight:800;padding-bottom:18px;border-bottom:1px solid #3a3a3a;margin-bottom:20px}
.igc{display:flex;align-items:center;gap:18px;margin-bottom:18px;height:96px;overflow:hidden}
.igc b{font-size:24px;color:#f5f5f5}.igc p{font-size:30px;color:#f5f5f5;margin-top:2px}.igc>i{margin-left:auto;font-style:normal;font-size:30px;color:#a8a8a8}
.igc.new p{font-weight:900;background:%GRAD%;-webkit-background-clip:text;background-clip:text;color:transparent}
.igin{position:absolute;left:24px;right:24px;bottom:30px;display:flex;align-items:center;gap:16px}
.igf{flex:1;border:2px solid #4a4a4a;border-radius:40px;padding:16px 24px;font-size:28px}
.igf .ph{color:#8e8e8e}.igf .on{color:#fff;font-weight:900}
.post{font-size:28px;color:#0095f6;opacity:0.4}.igin .rip{right:-20px;top:-30px}
/* follow */
.igp{position:absolute;left:100px;right:100px;top:330px;height:440px;border-radius:36px;background:%CARD%;display:flex;flex-direction:column;align-items:center;padding-top:34px;box-shadow:0 0 60px rgba(60,108,240,0.22)}
.igav{position:relative;width:150px;height:150px}
.igring{position:absolute;inset:-10px;border-radius:50%;background:conic-gradient(#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5,#feda75)}
.igav .fstile{position:absolute;inset:0;width:150px;height:150px;border-radius:50%;border:5px solid #111724}
.ign{margin-top:22px;text-align:center}.ign b{display:block;font-size:38px}.ign i{font-style:normal;color:#aab3c5;font-size:28px}
.igrow{margin-top:26px;display:flex;align-items:center;gap:40px}
.heart{position:relative;width:96px;height:96px}.heart svg{width:96px;height:96px}
#hp{fill:rgba(255,48,64,0);stroke:#fff;stroke-width:1.6}
.burst{position:absolute;inset:-30px;border-radius:50%;border:6px solid #ff3040;opacity:0}
.fbtn{width:360px;height:88px;border-radius:20px;background:#0095f6;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:800}
#fb2{display:none}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD, "%CARD%": CARD}.items():
    CSS = CSS.replace(k, v)
UI = {"wa", "rev5", "rev1", "phone", "n8n", "cta", "follow", "proj"}
body = "".join(c.replace('class="beat clip', 'class="beat clip ui', 1) if any(f'id="{u}"' in c for u in UI) else c for c in clips)
HTML = f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
{FS_CSS}
html,body{{background:#0B0F17 !important}}
#bgz{{background:radial-gradient(640px 520px at 8% 12%,rgba(25,228,248,0.18),transparent 70%),radial-gradient(700px 600px at 96% 70%,rgba(136,40,222,0.20),transparent 70%),#0B0F17}}
</style></head><body>{SVG_DEFS}
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920" data-fps="25">
  <div id="bgz" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="0"><div id="grid"></div><div id="glow"></div>{streaks}{parts}</div>
  {body}
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(bg)}
{chr(10).join(js)}
window.__timelines["main"]=tl;</script></body></html>'''
open("index.html", "w").write(HTML)
json.dump(sorted(cues, key=lambda c: c["t"]), open("../edit/sfx_cues.json", "w"), indent=0)
print(f"{len(clips)} clips, {len(cues)} sfx cues, total {TOTAL}")
