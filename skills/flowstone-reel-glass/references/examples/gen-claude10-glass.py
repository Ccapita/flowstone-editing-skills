#!/usr/bin/env python3
# FlowStone glass reel "Îl folosești la 10%" (3 Oct 2026). Navy plate + logo gradient (fs_theme).
# Beats = teleprompter rows of scripturi.md section 2 (row 9 "bonus" was not spoken):
#  0 hook Claude + meter to 10% | 1 blocks 1-2-3 -> Claude | 2 Gmail+Calendar -> Claude | 3 chat question -> 3 rows
#  4 folder "Firma mea" + files | 5 offer draft [client]/[preț] | 6 schedule 07:00 + weekdays | 7 clock + report
#    (B-roll Higgsfield over "cât tu încă dormi", composed in compose.sh) | 8 CTA CLAUDE + guide | 9 Claude+CRM+facturi -> FlowStone
# Usage (from cards/): python gen.py ../edit/tF/transcripts/cutF_fix.json
import json, html, sys, os
sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
from fs_theme import *

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../edit/tF/transcripts/cutF_fix.json"))
WS = [w for w in d["words"] if w.get("type") == "word"]
TOTAL = 38.60                                   # cutF.mp4 duration

# ---- index guard: every anchor verified before building the timeline ----
EXPECT = {2: "Claude", 8: "întrebări,", 14: "zece", 18: "potențialul", 20: "Uite", 21: "trei", 26: "asistentul",
          29: "unu,", 30: "conectează", 31: "merul", 33: "calendarul,", 34: "apoi", 39: "măine", 43: "client",
          47: "răspunde;", 48: "doi,", 51: "proiect", 53: "ofertele", 59: "prețuri;", 60: "încere", 62: "înscrie",
          64: "prețurile", 68: "tonul", 70: "iar", 72: "programază", 74: "sârcină", 75: "automată.", 76: "La",
          77: "șapte", 80: "pregătești", 82: "raportul", 84: "cât", 91: "Comentează", 92: "Claude", 95: "Guidul",
          100: "copiat", 101: "iar", 104: "Claude", 107: "siarémul", 109: "facturile", 111: "așteptăm", 114: "privat."}
for k, v in EXPECT.items():
    assert WS[k]["text"] == v, f"anchor {k}: expected {v!r}, got {WS[k]['text']!r}"
def T(i): return round(WS[i]["start"], 2)
def esc(s): return html.escape(s)

BROLL = (T(84), T(91))                          # "cât tu încă dormi sau bei cafea" -> covered by B-roll in compose
starts = [0.0, T(20), T(29), T(34), T(48), T(60), T(70), T(76), T(91), T(101)]
ends = starts[1:] + [TOTAL]
KIND = ["hook", "three", "connect", "chat", "folder", "offer", "sched", "report", "cta", "final"]

def tile(src, cls="", idd="", inner_px=130):
    return f'<div class="tile {cls}" id="{idd}"><img src="{src}" style="width:{inner_px}px;height:{inner_px}px"/></div>'

def nb(i, n): return f'<div class="nb" id="nb{i}">{n}</div>'

def inner(i, t):
    if t == "hook":
        cells = "".join(f'<span class="mc" id="mc{k}"></span>' for k in range(10))
        return (f'<img src="assets/logos/claude.svg" class="hklogo" id="hl{i}"/>'
                f'<div class="mtrack fsedge abs"><div class="mfill" id="mf{i}"></div><div class="mcells">{cells}</div></div>'
                f'<div class="mpct" id="mpw{i}"><span id="mp{i}">0</span>%</div>')
    if t == "three":
        icons = ["📧", "📁", "⏰"]
        blk = "".join(f'<div class="blk fsedge" id="b{i}k{j}"><b class="fsg">{j+1}</b><span class="bic">{icons[j]}</span></div>' for j in range(3))
        lines = "".join(f'<path id="b{i}l{j}" d="M {x} 330 C {x} 260, 540 300, 540 236" class="gline"/>' for j, x in enumerate((240, 540, 840)))
        return (f'<svg class="full" viewBox="0 0 1080 864">{lines}</svg>'
                f'<div class="b1c" id="b{i}c">{tile("assets/logos/claude.svg", "dark", "", 104)}</div>'
                f'<div class="b1row">{blk}</div>')
    if t == "connect":
        return (nb(i, 1) +
                f'<svg class="full" viewBox="0 0 1080 864"><path id="c{i}l0" d="M 320 330 C 320 420, 540 380, 540 470" class="gline"/>'
                f'<path id="c{i}l1" d="M 760 330 C 760 420, 540 380, 540 470" class="gline"/></svg>'
                f'<div class="slot" id="c{i}s0" style="left:220px"></div><div class="slot" id="c{i}s1" style="left:660px"></div>'
                f'<div class="pos" style="left:220px;top:130px">{tile("assets/logos/gmail.svg", "white", f"c{i}g", 120)}</div>'
                f'<div class="pos" style="left:660px;top:130px">{tile("assets/logos/google-calendar.svg", "white", f"c{i}k", 130)}</div>'
                f'<div class="pos" style="left:425px;top:480px">{tile("assets/logos/claude.svg", "dark big", f"c{i}c", 140)}</div>')
    if t == "chat":
        rows = [("📅", "10:00", "Ofertă site · Andrei"), ("📅", "16:30", "Call · Ioana"), ("✉️", "", "3 clienți fără răspuns")]
        r = "".join(f'<div class="crow" id="h{i}r{j}"><span class="cic">{a}</span>{f"<span class=ctime>{b}</span>" if b else ""}'
                    f'<span class="ctx">{esc(c)}</span><span class="cck" id="h{i}k{j}">✓</span></div>' for j, (a, b, c) in enumerate(rows))
        return (f'<div class="win fsedge abs chatw" id="h{i}w"><div class="whead"><img src="assets/logos/claude.svg"/>Claude</div>'
                f'<div class="ubub"><span id="h{i}q"></span><span class="cur">▋</span></div>'
                f'<div class="ans"><img src="assets/logos/claude.svg" class="ansl" id="h{i}a"/><div class="rows">{r}</div></div></div>')
    if t == "folder":
        files = [("PDF", "Ofertă_Popescu", "#e5484d", 318, -7), ("PDF", "Ofertă_Ionescu", "#e5484d", 465, 3), ("XLS", "Prețuri_2026", "#1f9d55", 612, 8)]
        f = "".join(f'<div class="file" id="f{i}d{j}" style="left:{x}px"><span class="ftag" style="background:{c}">{tg}</span>'
                    f'<span class="fl"></span><span class="fl s"></span><span class="fl"></span><span class="fname">{esc(n)}</span></div>'
                    for j, (tg, n, c, x, r) in enumerate(files))
        return (nb(i, 2) + f'<div class="fwrap" id="f{i}w"><div class="fback"></div>{f}'
                f'<div class="ffront fsedge abs" id="f{i}fr"><img src="assets/logos/claude.svg"/><span>Firma mea</span></div></div>')
    if t == "offer":
        return (f'<div class="win fsedge abs offer" id="o{i}w"><div class="whead"><img src="assets/logos/claude.svg"/>Claude</div>'
                f'<div class="doc"><p id="o{i}p0">Bună, <span class="ph" id="o{i}h0">[client]</span>!</p>'
                f'<p id="o{i}p1">Îți trimit oferta pentru site-ul de prezentare: <span class="ph" id="o{i}h1">[preț] lei</span>, totul inclus.</p>'
                f'<p id="o{i}p2"><span id="o{i}sig">Mulțumesc, Codrin</span></p></div></div>')
    if t == "sched":
        hrs = "".join(f'<div class="hr"><span class="hh">{h}</span><span class="hl"></span></div>' for h in ("06:00", "07:00", "08:00"))
        days = "".join(f'<span class="day" id="s{i}d{k}">{c}</span>' for k, c in enumerate("LMMJVSD"))
        return (nb(i, 3) + f'<div class="sched fsedge abs" id="s{i}c">{hrs}'
                f'<div class="task" id="s{i}t"><img src="assets/logos/claude.svg"/>Raportul zilei<span class="rep" id="s{i}r">↻</span></div></div>'
                f'<div class="days">{days}</div>')
    if t == "report":
        ticks = "".join(f'<line x1="150" y1="22" x2="150" y2="{40 if k % 3 == 0 else 34}" transform="rotate({k*30} 150 150)" class="tk{"" if k % 3 else " big"}"/>' for k in range(12))
        rows = [("📅", "3 întâlniri azi"), ("✉️", "5 mailuri noi"), ("🧾", "2 oferte de trimis")]
        r = "".join(f'<div class="rrow" id="r{i}r{j}"><span class="cic">{a}</span><span class="ctx">{esc(b)}</span></div>' for j, (a, b) in enumerate(rows))
        return (f'<div class="clockw" id="r{i}k"><svg viewBox="0 0 300 300" class="clock"><circle cx="150" cy="150" r="140" class="face"/>{ticks}'
                f'<line id="r{i}hh" x1="150" y1="150" x2="150" y2="78" class="hand h"/><line id="r{i}mh" x1="150" y1="150" x2="150" y2="40" class="hand m"/>'
                f'<circle cx="150" cy="150" r="10" fill="#fff"/></svg><div class="dtime fsg" id="r{i}t">07:00</div></div>'
                f'<div class="rdoc fsedge abs" id="r{i}d"><div class="rtitle">📊 Raportul zilei</div>{r}</div>')
    if t == "cta":
        rows = "".join(f'<div class="prow" id="g{i}r{j}"><span class="pbar" style="width:{w}%"></span><span class="pcp"><i>⧉</i><i class="ok" id="g{i}c{j}">✓</i></span></div>'
                       for j, w in enumerate((78, 62, 70)))
        return (f'<div class="ctabox fsedge abs" id="t{i}b"><div class="cbub" id="t{i}u">💬</div><div class="kw" id="t{i}k">CLAUDE</div></div>'
                f'<div class="guide fsedge abs" id="g{i}w"><div class="gtitle">📘 Ghid Claude</div>{rows}</div>')
    if t == "final":
        return (f'<div id="z{i}g" class="full">'
                f'<svg class="full" viewBox="0 0 1080 864"><path id="z{i}l0" d="M 470 330 C 380 380, 300 420, 260 470" class="gline"/>'
                f'<path id="z{i}l1" d="M 610 330 C 700 380, 780 420, 820 470" class="gline"/></svg>'
                f'<div class="pos" style="left:430px;top:110px">{tile("assets/logos/claude.svg", "dark big", f"z{i}c", 140)}</div>'
                f'<div class="pos" style="left:150px;top:470px"><div class="tile dark emo fsedge" id="z{i}m"><span>👥</span><i>CRM</i></div></div>'
                f'<div class="pos" style="left:710px;top:470px"><div class="tile dark emo fsedge" id="z{i}f"><span>🧾</span><i>Facturi</i></div></div></div>'
                f'<div class="fshero"><div class="fstw"><img src="assets/logos/flowstone.png" class="fstile" id="z{i}t"/>'
                f'<span class="dm" id="z{i}d">💬</span></div><div class="fsname" id="z{i}n">FlowStone</div></div>')
    return ""

def tw(sel, frm, to, at):
    return f'tl.fromTo("{sel}",{frm},{to},{at:.2f});'
POP = '{opacity:0,scale:0.5,y:30}', '{opacity:1,scale:1,y:0,duration:0.32,ease:"back.out(2)"}'
def draw(sel, at, dur=0.4): return f'tl.fromTo("{sel}",{{strokeDashoffset:700}},{{strokeDashoffset:0,duration:{dur},ease:"power2.out"}},{at:.2f});'
def typer(sel, text, at, dur):
    v = json.dumps(text)
    return (f'tl.to({{n:0}},{{n:{len(text)},duration:{dur},ease:"none",onUpdate:function(){{'
            f'document.querySelector("{sel}").textContent={v}.slice(0,Math.round(this.targets()[0].n));}}}},{at:.2f});')

clips, tws = [], []
for i, (t, s, e) in enumerate(zip(KIND, starts, ends)):
    clips.append(f'<div class="beat b-{t}" id="beat{i}" data-start="{s}" data-duration="{e-s:.2f}" data-track-index="{i+2}">{inner(i, t)}</div>')
    js = [] if i == 0 else [tw(f"#beat{i}", "{opacity:0,y:30,scale:0.97}", '{opacity:1,y:0,scale:1,duration:0.2,ease:"power3.out"}', s)]
    if t == "hook":
        js += [f'tl.to("#hl{i}",{{y:-12,duration:1.1,yoyo:true,repeat:5,ease:"sine.inOut"}},0.2);',
               f'tl.fromTo("#hl{i}",{{scale:1}},{{scale:1.14,duration:0.14,yoyo:true,repeat:1,ease:"power2.out"}},{T(2):.2f});',
               f'tl.fromTo("#mf{i}",{{width:"0%"}},{{width:"10%",duration:{T(14)-T(8):.2f},ease:"power1.inOut"}},{T(8):.2f});',
               f'tl.to({{v:0}},{{v:10,duration:{T(14)-T(8):.2f},ease:"power1.inOut",onUpdate:function(){{document.getElementById("mp{i}").textContent=Math.round(this.targets()[0].v);}}}},{T(8):.2f});',
               tw(f"#mpw{i}", "{scale:1}", '{scale:1.3,duration:0.14,yoyo:true,repeat:1,ease:"power2.out"}', T(14)),
               tw(f"#mf{i}", '{boxShadow:"0 0 18px rgba(60,108,240,0.6)"}', '{boxShadow:"0 0 46px rgba(25,228,248,1)",duration:0.2,yoyo:true,repeat:1}', T(14))]
        for k in range(1, 10):
            js.append(tw(f"#mc{k}", '{backgroundColor:"rgba(94,211,230,0)"}', '{backgroundColor:"rgba(94,211,230,0.22)",duration:0.16,yoyo:true,repeat:1}', T(18) + (k - 1) * 0.07))
    if t == "three":
        for j, at in enumerate((T(20) + 0.18, T(22), T(23))):
            js.append(tw(f"#b{i}k{j}", *POP, at))
        js += [draw(f"#b{i}l{j}", T(26) - 0.1 + j * 0.06) for j in range(3)]
        js += [tw(f"#b{i}c", '{opacity:0,scale:0.4}', '{opacity:1,scale:1,duration:0.36,ease:"back.out(2.2)"}', T(26)),
               f'tl.to(".b-three .blk",{{y:-10,duration:0.2,yoyo:true,repeat:1,stagger:0.06}},{T(26)+0.2:.2f});']
    if t == "connect":
        js += [tw(f"#nb{i}", '{opacity:0,scale:0.4,rotate:-20}', '{opacity:1,scale:1,rotate:0,duration:0.3,ease:"back.out(2.2)"}', s + 0.05),
               tw(f"#c{i}c", '{opacity:0,scale:0.6}', '{opacity:1,scale:1,duration:0.32,ease:"back.out(2)"}', s + 0.15),
               tw(f"#c{i}s0", '{opacity:0}', '{opacity:1,duration:0.2}', T(30)), tw(f"#c{i}s1", '{opacity:0}', '{opacity:1,duration:0.2}', T(30) + 0.1),
               tw(f"#c{i}g", *POP, T(31)), draw(f"#c{i}l0", T(31) + 0.12),
               tw(f"#c{i}k", *POP, T(33)), draw(f"#c{i}l1", T(33) + 0.12),
               tw(f"#c{i}c", '{boxShadow:"0 0 0 rgba(217,119,87,0)"}', '{boxShadow:"0 0 70px rgba(217,119,87,0.75)",duration:0.25,yoyo:true,repeat:1}', T(33) + 0.4)]
    if t == "chat":
        q = "Ce întâlniri am mâine\nși la ce clienți n-am răspuns?"
        js += [typer(f"#h{i}q", q, s + 0.1, 1.25),
               tw(f"#h{i}a", '{opacity:0,scale:0.5}', '{opacity:1,scale:1,duration:0.25,ease:"back.out(2)"}', T(39) - 0.1)]
        for j, at in enumerate((T(39), T(39) + 0.4, T(43))):
            js.append(tw(f"#h{i}r{j}", "{opacity:0,x:-40}", '{opacity:1,x:0,duration:0.26,ease:"back.out(1.8)"}', at))
        js.append(tw(f"#h{i}k2", '{scale:1}', '{scale:1.5,duration:0.15,yoyo:true,repeat:1}', T(47)))
    if t == "folder":
        js += [tw(f"#nb{i}", '{opacity:0,scale:0.4,rotate:-20}', '{opacity:1,scale:1,rotate:0,duration:0.3,ease:"back.out(2.2)"}', s + 0.05),
               tw(f"#f{i}w", '{opacity:0,y:60,scale:0.9}', '{opacity:1,y:0,scale:1,duration:0.34,ease:"back.out(1.8)"}', s + 0.12),
               tw(f"#f{i}fr", '{boxShadow:"0 0 0 rgba(60,108,240,0)"}', '{boxShadow:"0 0 60px rgba(60,108,240,0.7)",duration:0.25,yoyo:true,repeat:1}', T(51))]
        for j, (at, rot) in enumerate(((T(53), -7), (T(53) + 0.38, 3), (T(59), 8))):
            js.append(tw(f"#f{i}d{j}", '{opacity:0,y:-420,rotation:-20}', f'{{opacity:1,y:0,rotation:{rot},duration:0.42,ease:"bounce.out"}}', at))
    if t == "offer":
        js.append(tw(f"#o{i}w", '{opacity:0,y:30}', '{opacity:1,y:0,duration:0.26,ease:"power3.out"}', s + 0.04))
        for j in range(3):
            js.append(tw(f"#o{i}p{j}", "{opacity:0,y:16}", '{opacity:1,y:0,duration:0.24,ease:"power3.out"}', s + 0.2 + j * 0.3))
        js += [tw(f"#o{i}h0", '{backgroundColor:"rgba(94,211,230,0)",color:"#ffffff"}', f'{{backgroundColor:"rgba(94,211,230,0.24)",color:"{A}",duration:0.25}}', T(62)),
               tw(f"#o{i}h1", '{backgroundColor:"rgba(94,211,230,0)",color:"#ffffff"}', f'{{backgroundColor:"rgba(94,211,230,0.24)",color:"{A}",duration:0.25}}', T(64)),
               f'tl.set("#o{i}sig",{{className:"fsg"}},{T(68):.2f});',
               tw(f"#o{i}sig", '{scale:1}', '{scale:1.12,duration:0.16,yoyo:true,repeat:1,transformOrigin:"left center"}', T(68))]
    if t == "sched":
        js += [tw(f"#nb{i}", '{opacity:0,scale:0.4,rotate:-20}', '{opacity:1,scale:1,rotate:0,duration:0.3,ease:"back.out(2.2)"}', s + 0.05),
               tw(f"#s{i}c", '{opacity:0,y:40}', '{opacity:1,y:0,duration:0.3,ease:"power3.out"}', s + 0.1),
               tw(f"#s{i}t", '{opacity:0,x:260}', '{opacity:1,x:0,duration:0.34,ease:"back.out(1.6)"}', T(72)),
               tw(f"#s{i}t", '{boxShadow:"0 0 0 rgba(60,108,240,0)"}', '{boxShadow:"0 0 60px rgba(60,108,240,0.9)",duration:0.22,yoyo:true,repeat:1}', T(74)),
               tw(f"#s{i}r", '{rotation:0}', '{rotation:360,duration:0.6,ease:"power2.inOut"}', T(75))]
        for k in range(7):
            js.append(tw(f"#s{i}d{k}", '{background:"rgba(255,255,255,0.05)",color:"#6f7890"}', f'{{background:"{GRAD}",color:"#ffffff",duration:0.16}}', T(75) + k * 0.07))
    if t == "report":
        js += [tw(f"#r{i}k", '{opacity:0,scale:0.7}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}', s + 0.04),
               f'tl.fromTo("#r{i}mh",{{rotation:0}},{{rotation:720,duration:0.7,ease:"power2.inOut",svgOrigin:"150 150"}},{T(77):.2f});',
               f'tl.fromTo("#r{i}hh",{{rotation:150}},{{rotation:210,duration:0.7,ease:"power2.inOut",svgOrigin:"150 150"}},{T(77):.2f});',
               tw(f"#r{i}t", '{opacity:0,y:20}', '{opacity:1,y:0,duration:0.25}', T(77) + 0.55),
               tw(f"#r{i}d", '{opacity:0,x:80}', '{opacity:1,x:0,duration:0.3,ease:"power3.out"}', T(80))]
        for j in range(3):
            js.append(tw(f"#r{i}r{j}", "{opacity:0,x:-30}", '{opacity:1,x:0,duration:0.24,ease:"back.out(1.8)"}', T(80) + 0.3 + j * 0.33))
    if t == "cta":
        js += [tw(f"#t{i}b", '{opacity:0,y:260}', '{opacity:1,y:230,duration:0.24}', s),
               tw(f"#t{i}b", '{y:230}', '{y:0,duration:0.34,ease:"power3.inOut"}', T(95) - 0.12),
               tw(f"#t{i}u", '{opacity:0,scale:0.3,rotate:-25}', '{opacity:1,scale:1,rotate:0,duration:0.3,ease:"back.out(2.4)"}', s + 0.05),
               tw(f"#t{i}k", '{opacity:0,scale:1.5}', '{opacity:1,scale:1,duration:0.34,ease:"back.out(2.2)"}', T(92) - 0.05),
               tw(f"#g{i}w", '{opacity:0,y:120}', '{opacity:1,y:0,duration:0.34,ease:"back.out(1.6)"}', T(95))]
        for j in range(3):
            js.append(tw(f"#g{i}r{j}", "{opacity:0,x:-30}", '{opacity:1,x:0,duration:0.22}', T(95) + 0.18 + j * 0.12))
            js.append(tw(f"#g{i}c{j}", "{opacity:0,scale:0.4}", '{opacity:1,scale:1,duration:0.22,ease:"back.out(2.6)"}', T(100) + j * 0.08))
    if t == "final":
        js += [tw(f"#z{i}c", '{opacity:0,scale:0.5}', '{opacity:1,scale:1,duration:0.32,ease:"back.out(2)"}', s + 0.04),
               tw(f"#z{i}c", '{scale:1}', '{scale:1.12,duration:0.14,yoyo:true,repeat:1}', T(104)),
               draw(f"#z{i}l0", T(107) - 0.1), tw(f"#z{i}m", *POP, T(107)),
               draw(f"#z{i}l1", T(109) - 0.1), tw(f"#z{i}f", *POP, T(109)),
               tw(f"#z{i}g", "{opacity:1,scale:1}", '{opacity:0,scale:0.85,duration:0.2,ease:"power2.in"}', T(111) - 0.12),
               tw(f"#z{i}t", '{opacity:0,scale:0.4,rotate:-12}', '{opacity:1,scale:1,rotate:0,duration:0.38,ease:"back.out(2.2)"}', T(111)),
               tw(f"#z{i}n", "{opacity:0,y:40}", '{opacity:1,y:0,duration:0.3,ease:"power3.out"}', T(111) + 0.2),
               tw(f"#z{i}d", '{opacity:0,scale:0.2}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(2.6)"}', T(114))]
    if e < TOTAL - 0.01:
        js.append(f'tl.to("#beat{i}",{{opacity:0,duration:0.16,ease:"power2.in"}},{e-0.16:.2f});')
    tws.append("\n".join(js))

NP = 22
parts_html = "".join(f'<span class="pt" id="pt{k}" style="left:{(k*131+40)%1040}px;top:{(k*97+30)%760}px;width:{5+(k%3)*3}px;height:{5+(k%3)*3}px;opacity:{0.12+0.2*((k*7)%5)/5:.2f}"></span>' for k in range(NP))
streaks_html = "".join(f'<span class="stk" id="stk{k}" style="top:{120+k*230}px"></span>' for k in range(3))
bg = ['tl.to("#glow",{x:120,y:30,scale:1.15,duration:6,yoyo:true,repeat:7,ease:"sine.inOut"},0);',
      'tl.to("#grid",{backgroundPosition:"0px 110px",duration:6,ease:"none",repeat:7},0);']
for k in range(NP):
    dur = 4 + (k % 5)
    bg.append(f'tl.to("#pt{k}",{{y:-{120+(k%4)*60},duration:{dur},ease:"none",repeat:{int(40/dur)+1}}},0);')
    bg.append(f'tl.to("#pt{k}",{{opacity:0,duration:{dur},yoyo:true,repeat:{int(40/dur)+1},ease:"sine.inOut"}},0);')
for k in range(3):
    bg.append(f'tl.fromTo("#stk{k}",{{x:-1200}},{{x:1200,duration:{5+k*2},ease:"none",repeat:7}},{k*1.5});')

CSS = """
@font-face{font-family:"Montserrat";src:url("assets/fonts/Montserrat-VariableFont_wght.ttf") format("truetype");font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"Montserrat",sans-serif;color:#fff}
#root{position:relative;width:1080px;height:1920px}
#bgz{position:absolute;top:0;left:0;width:1080px;height:864px;overflow:hidden}
#grid{position:absolute;inset:-40px;background-size:110px 110px}
#glow{position:absolute;top:120px;left:280px;width:520px;height:520px;border-radius:50%;filter:blur(22px)}
.pt{position:absolute;border-radius:50%;background:%A%;box-shadow:0 0 12px %A%}
.stk{position:absolute;left:0;width:520px;height:2px;opacity:0.3}
.beat{position:absolute;top:0;left:0;width:1080px;height:864px}
.full{position:absolute;inset:0;width:1080px;height:864px}
.pos{position:absolute}
.gline{fill:none;stroke:url(#fsg);stroke-width:7;stroke-linecap:round;stroke-dasharray:700;stroke-dashoffset:700;filter:drop-shadow(0 0 10px rgba(60,108,240,0.7))}
.tile{width:200px;height:200px;border-radius:46px;display:flex;align-items:center;justify-content:center;flex-direction:column}
.tile.white{background:#fff;box-shadow:0 0 0 2px rgba(255,255,255,0.10),0 18px 60px rgba(25,228,248,0.25)}
.tile.dark{background:#151b28;border:2px solid rgba(255,255,255,0.10);box-shadow:0 18px 60px rgba(0,0,0,0.45),0 0 50px rgba(217,119,87,0.22)}
.tile.big{width:230px;height:230px;border-radius:54px}
.tile.emo span{font-size:104px;line-height:1}.tile.emo i{font-style:normal;font-size:30px;font-weight:800;color:#c9d3e6;margin-top:6px}
.tile.emo{width:220px;height:220px;box-shadow:0 0 40px rgba(60,108,240,0.25)}
.nb{position:absolute;top:56px;left:64px;width:104px;height:104px;border-radius:28px;background:%GRAD%;font-size:62px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 0 40px rgba(60,108,240,0.55)}
.cur{color:%A%;animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
/* hook */
.hklogo{position:absolute;left:400px;top:70px;width:280px;height:280px;filter:drop-shadow(0 0 50px rgba(217,119,87,0.55))}
.mtrack{position:absolute;left:110px;top:420px;width:860px;height:84px;border-radius:42px;background:rgba(255,255,255,0.05);border:2px solid rgba(255,255,255,0.12);overflow:hidden}
.mfill{position:absolute;left:0;top:0;bottom:0;width:0;background:%GRAD%;border-radius:42px 0 0 42px;box-shadow:0 0 18px rgba(60,108,240,0.6)}
.mcells{position:absolute;inset:0;display:flex}
.mc{flex:1;border-right:2px solid rgba(255,255,255,0.10)}.mc:last-child{border-right:none}
.mpct{position:absolute;left:0;right:0;top:540px;text-align:center;font-size:170px;font-weight:900;letter-spacing:-4px;line-height:1;text-shadow:0 0 40px rgba(60,108,240,0.35)}
/* three */
.b1c{position:absolute;left:488px;top:60px}.b1c .tile{width:170px;height:170px;border-radius:40px}
.b1c{left:455px}
.b1row{position:absolute;left:110px;top:330px;width:860px;display:flex;gap:40px}
.blk{width:260px;height:330px;border-radius:34px;background:%CARD%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;box-shadow:0 0 36px rgba(60,108,240,0.18)}
.blk b{font-size:150px;font-weight:900;line-height:0.9}
.bic{font-size:104px;line-height:1}
/* connect */
.slot{position:absolute;top:130px;width:200px;height:200px;border-radius:46px;border:3px dashed rgba(94,211,230,0.45)}
/* chat + offer windows */
.win{position:absolute;left:64px;right:64px;top:50px;bottom:120px;background:%CARD%;border-radius:30px;padding:28px 34px;display:flex;flex-direction:column;gap:22px;box-shadow:0 0 50px rgba(60,108,240,0.18)}
.whead{display:flex;align-items:center;gap:16px;font-size:34px;font-weight:800;color:#e9edf5;padding-bottom:16px;border-bottom:1px solid rgba(255,255,255,0.08)}
.whead img{width:46px;height:46px}
.ubub{align-self:flex-end;max-width:84%;background:#262c3a;border-radius:24px 24px 6px 24px;padding:20px 26px;font-size:36px;font-weight:600;line-height:1.35;color:#eef2f8;min-height:86px;white-space:pre-wrap}
.ans{display:flex;gap:18px;align-items:flex-start}
.ansl{width:48px;height:48px;margin-top:14px}
.rows{flex:1;display:flex;flex-direction:column;gap:12px}
.crow,.rrow{display:flex;align-items:center;gap:16px;background:rgba(255,255,255,0.04);border:1px solid rgba(94,211,230,0.22);border-radius:16px;padding:14px 20px;font-size:32px;font-weight:700}
.cic{font-size:36px}.ctime{color:%A%;font-weight:900}.ctx{flex:1;color:#eef2f8}
.cck{color:%A%;font-weight:900;font-size:34px}
.win.offer{top:110px;bottom:auto}.win.chatw{bottom:auto;top:70px}
.doc{display:flex;flex-direction:column;gap:24px;font-size:48px;font-weight:600;line-height:1.4;color:#eef2f8}
.ph{border-radius:10px;padding:0 10px;font-weight:800}
/* folder */
.fwrap{position:absolute;inset:0}
.fback{position:absolute;left:270px;top:250px;width:540px;height:420px;border-radius:28px;background:#1a2132;border:2px solid rgba(255,255,255,0.08)}
.fback::before{content:"";position:absolute;left:24px;top:-38px;width:200px;height:60px;border-radius:20px 20px 0 0;background:#1a2132;border:2px solid rgba(255,255,255,0.08);border-bottom:none}
.file{position:absolute;top:210px;width:150px;height:196px;border-radius:14px;background:#f4f6fb;box-shadow:0 10px 30px rgba(0,0,0,0.4);padding:18px 14px;display:flex;flex-direction:column;gap:10px;}
.ftag{align-self:flex-start;color:#fff;font-size:20px;font-weight:900;border-radius:6px;padding:3px 9px}
.fl{height:9px;border-radius:5px;background:#cfd6e3}.fl.s{width:60%}
.fname{color:#2a3142;font-size:15px;font-weight:800;margin-top:auto;word-break:break-all}
.ffront{position:absolute;left:250px;top:380px;width:580px;height:310px;border-radius:30px;background:linear-gradient(180deg,#202a40,#141a28);display:flex;align-items:center;justify-content:center;gap:22px;font-size:58px;font-weight:900;box-shadow:0 -10px 40px rgba(0,0,0,0.45)}
.ffront img{width:70px;height:70px}
/* schedule */
.sched{position:absolute;left:210px;right:64px;top:56px;height:500px;background:%CARD%;border-radius:30px;padding:20px 30px;box-shadow:0 0 50px rgba(60,108,240,0.18)}
.hr{height:153px;display:flex;align-items:center;gap:24px;border-bottom:1px solid rgba(255,255,255,0.07)}.hr:last-of-type{border-bottom:none}
.hh{width:130px;color:#8f9ab0;font-size:36px;font-weight:800}.hl{flex:1}
.task{position:absolute;left:184px;right:28px;top:192px;height:116px;border-radius:22px;background:%GRAD%;display:flex;align-items:center;gap:20px;padding:0 28px;font-size:42px;font-weight:900}
.task img{width:56px;height:56px;background:#fff;border-radius:14px;padding:6px}
.rep{margin-left:auto;font-size:58px;font-weight:900;display:inline-block}
.days{position:absolute;left:210px;right:64px;top:600px;display:flex;justify-content:space-between}
.day{width:96px;height:96px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:900;background:rgba(255,255,255,0.05);color:#6f7890;border:1px solid rgba(255,255,255,0.08)}
/* report */
.clockw{position:absolute;left:64px;top:120px;width:340px;display:flex;flex-direction:column;align-items:center;gap:18px}
.clock{width:320px;height:320px}
.face{fill:#121827;stroke:url(#fsg);stroke-width:6}
.tk{stroke:#5d6880;stroke-width:5;stroke-linecap:round}.tk.big{stroke:#fff;stroke-width:8}
.hand{stroke:#fff;stroke-linecap:round}.hand.h{stroke-width:12}.hand.m{stroke-width:7;stroke:%A%}
.dtime{font-size:92px;font-weight:900;letter-spacing:-2px}
.rdoc{position:absolute;left:440px;right:64px;top:110px;height:560px;background:%CARD%;border-radius:30px;padding:30px;display:flex;flex-direction:column;gap:18px;box-shadow:0 0 50px rgba(60,108,240,0.18)}
.rtitle{font-size:40px;font-weight:900;padding-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.08)}
.rrow{font-size:34px;padding:22px 22px}
/* cta */
.ctabox{position:absolute;left:64px;right:64px;top:60px;height:250px;background:%CARD%;border-radius:34px;display:flex;align-items:center;justify-content:center;gap:34px;box-shadow:0 0 60px rgba(60,108,240,0.25)}
.cbub{font-size:110px;line-height:1}
.kw{font-size:150px;font-weight:900;letter-spacing:-3px;line-height:1}
.guide{position:absolute;left:150px;right:150px;top:340px;height:auto;background:#f4f6fb;border-radius:28px;padding:22px 28px;display:flex;flex-direction:column;gap:14px;box-shadow:0 20px 60px rgba(0,0,0,0.45)}
.guide.fsedge::before{padding:3px}
.gtitle{color:#141a28;font-size:36px;font-weight:900;line-height:1.2}
.prow{display:flex;align-items:center;gap:18px;background:#e3e8f2;border-radius:16px;padding:12px 20px}
.pbar{height:16px;border-radius:8px;background:#aeb8cc}
.pcp{margin-left:auto;width:52px;height:52px;border-radius:13px;background:#141a28;color:#fff;font-size:28px;font-weight:900;display:flex;align-items:center;justify-content:center}
.pcp{position:relative;overflow:hidden}.pcp i{font-style:normal;position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pcp i.ok{background:%GRAD%;opacity:0}
/* final */
.fshero{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px;padding-bottom:40px}
.fstw{position:relative}
.fshero .fstile{width:320px;height:320px;opacity:0}
.fsname{color:#fff;font-size:96px;font-weight:900;letter-spacing:-2px;opacity:0}
.dm{position:absolute;right:-50px;top:-30px;font-size:92px;opacity:0;filter:drop-shadow(0 8px 20px rgba(0,0,0,0.5))}
"""
for k, v in {"%A%": A, "%GRAD%": GRAD, "%CARD%": CARD}.items():
    CSS = CSS.replace(k, v)

HTML = f'''<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
{FS_CSS}
.fsedge.abs{{position:absolute !important}}
</style></head><body>{SVG_DEFS}
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="1080" data-height="1920">
  <div id="bgz" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="0"><div id="grid"></div><div id="glow"></div>{streaks_html}{parts_html}</div>
  {"".join(clips)}
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(bg)}
{chr(10).join(tws)}
window.__timelines["main"]=tl;</script></body></html>'''
open("index.html", "w").write(HTML)
json.dump({"broll": BROLL, "starts": starts, "ends": ends}, open("timing.json", "w"))
print(f"{len(KIND)} beats, B-roll {BROLL}")
for i, (t, s, e) in enumerate(zip(KIND, starts, ends)):
    print(f"  {s:5.2f}-{e:5.2f} {t}")
