#!/usr/bin/env python3
"""TEMPLATE - FlowStone tier-list cards. Copy to <project>/cards/gen.py and rewrite the marked
sections. Structure = the generator that shipped Albert's "Best AI for Research" reel (its anchors and
tools are still in EXPECT / TOOLS / the beat sheet as a worked example); the look is FlowStone's:
navy plate with logo light, dark Apple card board with the gradient hairline, Romanian CTA.

usage: python gen.py ../edit/transcript.json

REWRITE PER PROJECT
  EXPECT     word-index -> word guard, asserted before the timeline is built so a
             re-transcribe that shifts indices fails loudly instead of desyncing
  TOOLS      (key, label, row, slot, dark_icon_bg) - the FINAL board, taken from a
             screenshot of the real TierMaker page, not from what he says
  PILL_W     per-tool tile width; size each to its own label or long ones truncate
  the beat sheet   pick_up() on the naming word, place() landing on the verdict word
  GUIDE_ORDER      the CTA logo grid; CTA_WORD the comment keyword (capitals, no diacritics:
                   AI, SITE, AUTO, PRET, BOT, CLAUDE)

STRUCTURE
  One long beat holds the board (a dark five-row panel, drawn empty then filled one
  tile at a time); a second holds the CTA. Per tool exactly two moves: the tile is
  picked up - it fades in already held large at the hold point while the rows dim -
  then physically translates into its row. Tiles never cross-fade into place; the
  translation IS the reel's signature move, which is why there is no rubber stamp.

DO NOT
  * set an initial `transform` in CSS for anything a GSAP tween will animate - it
    fights the tween and the element never appears (see SKILL.md ERRORS)
  * reuse a class name from theme.py without resetting its inherited paint
  * park the hold point on a row, or centred - it reads as already placed
"""
import json, sys, html
import os
sys.path.insert(0, os.path.join(os.environ.get("FS_TIER", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-tierlist"), "scripts"))
from theme import CSS, NAVY, INK, INK_SOFT, GREY, A, CYAN, BLUE, VIOLET, GRAD, CARD, CARD2, RED

d = json.load(open(sys.argv[1], encoding="utf-8"))
WS = [w for w in d["words"] if w.get("type") != "spacing" and w.get("start") is not None]
TOTAL = round(WS[-1]["end"], 2) + 0.44

EXPECT = {
    0: "ChatGPT", 3: "terrible", 7: "2026", 14: "stuck", 16: "2023",
    17: "Copilot", 20: "worse", 29: "forced", 37: "Microsoft",
    38: "Perplexity", 41: "good", 46: "Perplexity",
    49: "Grok", 53: "good", 62: "access", 66: "X", 71: "A",
    73: "Manus", 76: "right", 90: "B",
    92: "Claude", 101: "either", 107: "A",
    110: "Gemini", 113: "absolute", 114: "GOAT", 116: "research", 125: "Google",
    128: "Notebook", 129: "LM", 134: "Gemini", 137: "GOATed", 139: "research",
    140: "If", 144: "fully", 155: "comment", 156: "free", 165: "free",
}


def _bare(x):
    return x.lower().strip().rstrip(",.;:!?")


for i, t in EXPECT.items():
    got = WS[i]["text"]
    assert _bare(got) == _bare(t), f"anchor mismatch idx {i}: expected {t!r} got {got!r}"


def T(i):
    return round(WS[i]["start"], 2)


def TE(i):
    return round(WS[i]["end"], 2)


def esc(s):
    return html.escape(s)


clips, tw = [], []
_bi = [0]


def beat(s, e, inner_html, js_lines, cls=""):
    i = _bi[0]
    clips.append(
        f'<div class="beat" id="beat{i}" data-start="{s:.2f}" data-duration="{max(0.5,e-s):.2f}" '
        f'data-track-index="{i+2}"><div class="inner {cls}" id="in{i}">{inner_html}</div></div>')
    js = [f'tl.fromTo("#beat{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.32,ease:"power2.out"}},{s:.2f});']
    js += [x for x in js_lines if x]
    js.append(f'tl.to("#beat{i}",{{opacity:0,duration:0.24,ease:"power2.in"}},{e-0.24:.2f});')
    tw.append("\n      ".join(js))
    _bi[0] += 1


# --------------------------------------------------------------- motion helpers
def rise(sel, t, dur=0.55):
    """The house move: type slides up from behind its own mask. No overshoot."""
    return f'tl.fromTo("{sel}",{{yPercent:112}},{{yPercent:0,duration:{dur},ease:"power3.out"}},{t:.2f});'


def fade(sel, t, dur=0.42, y=14, stag=0):
    st = f',stagger:{stag}' if stag else ''
    return (f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{dur},'
            f'ease:"power2.out"{st}}},{t:.2f});')


def growx(sel, t, dur=0.5, stag=0, to=1):
    st = f',stagger:{stag}' if stag else ''
    return (f'tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:{to},duration:{dur},'
            f'ease:"power3.inOut"{st}}},{t:.2f});')


def stamp(sel, t):
    return (f'tl.fromTo("{sel}",{{opacity:0,scale:1.55,rotation:-15}},'
            f'{{opacity:1,scale:1,rotation:-7,duration:0.32,ease:"power4.out"}},{t:.2f});')


# =================================================================== board geometry
BOARD_TOP = 200                # below the Reels/TikTok top overlay (nothing important above ~190)
BW, BH = 936, 605              # the .inner box the board lives in (canvas 200..805,
                               # clear of the caption glyphs which start at ~849)
ROW_H = 121                    # 5 flush rows in one dark panel, TierMaker-style
CHIP_W = 108
TRACK_X = CHIP_W + 34          # a wide gutter: at +12 the tile's shadow read as
                               # overlapping the rank chip
PILL_H, PILL_G = 96, 12
# Per-tool tile width. A fixed 238 truncated "NotebookLM" and crowded "Perplexity";
# sizing each tile to its own label is also just what a real tier board looks like.
PILL_W = {"grok": 200, "manus": 212, "claude": 220, "gemini": 220,
          "chatgpt": 238, "copilot": 238, "perplexity": 284, "notebooklm": 292}

PANEL      = CARD              # Apple dark card on the navy plate, gradient hairline (fsedge)
ROWLINE    = "rgba(255,255,255,0.09)"
PILL_BG    = CARD2
PILL_BORDER= "rgba(255,255,255,0.17)"
PILL_TEXT  = "#FFFFFF"
CHIP_INK   = "#0B0F17"

# The classic tier-list ramp, straight off the reference board. Dark ink letters.
TIERS = [("S", "#FF7F7F"), ("A", "#FFBF7F"), ("B", "#FFDF7F"),
         ("C", "#FFFF7F"), ("D", "#BFFF7F")]


def row_y(r):
    return r * ROW_H


def pill_y(r):
    return row_y(r) + (ROW_H - PILL_H) // 2


# Where a tile is held while he names it. NOT the centre of the rows area: that put the
# held tile at exactly the B-row height, so a held tile next to the placed Manus tile
# read as "already in B". Sitting on the B/C boundary makes it belong to neither.
# The hold is pushed RIGHT of centre on purpose: centred, a held tile overlapped the
# Manus tile sitting in B slot 0, so picking up Claude looked like it was in front of
# Manus. Nothing is ever laid out past x=352 in rows B/C, so 600 always clears it.
HOLD_CX = 600
HOLD_CY = 3 * ROW_H
HOLD_SCALE = 1.45

# key -> (label, row, slot, dark_icon_bg)
TOOLS = [
    ("chatgpt",    "ChatGPT",    4, 0, False),
    ("copilot",    "Copilot",    4, 1, False),
    ("perplexity", "Perplexity", 1, 0, True),
    ("grok",       "Grok",       1, 1, True),
    ("claude",     "Claude",     1, 2, False),
    ("manus",      "Manus",      2, 0, False),
    ("gemini",     "Gemini",     0, 0, False),
    ("notebooklm", "NotebookLM", 0, 1, True),
]
ROWOF = {k: r for k, _, r, _, _ in TOOLS}
# lay each row out left to right from its own tile widths
POS = {}
_byrow = {}
for _k, _lb, _r, _s, _dk in TOOLS:
    _byrow.setdefault(_r, []).append((_s, _k))
for _r, _items in _byrow.items():
    _x = TRACK_X
    for _s, _k in sorted(_items):
        POS[_k] = (_x, pill_y(_r))
        _x += PILL_W[_k] + PILL_G


def hold_delta(key):
    """Offset that puts the tile's centre at the hold point, from its final slot."""
    px, py = POS[key]
    return HOLD_CX - (px + PILL_W[key] // 2), HOLD_CY - (py + PILL_H // 2)


def pick_up(key, t):
    """The tile fades in already held large at the centre - it never 'flies in'."""
    dx, dy = hold_delta(key)
    return (f'tl.fromTo("#p_{key}",{{opacity:0,x:{dx},y:{dy},scale:{HOLD_SCALE}}},'
            f'{{opacity:1,duration:0.34,ease:"power2.out"}},{t:.2f});'
            f'tl.to("#rowsbg",{{opacity:0.45,duration:0.30,ease:"power2.out"}},{t:.2f});')


def place(key, t, dur=0.62):
    """The signature move: the tile physically translates into its row."""
    r = ROWOF[key]
    return (f'tl.to("#p_{key}",{{x:0,y:0,scale:1,duration:{dur},ease:"power3.inOut"}},{t:.2f});'
            f'tl.to("#rowsbg",{{opacity:1,duration:0.40,ease:"power2.out"}},{t+dur-0.34:.2f});'
            f'tl.fromTo("#wash{r}",{{opacity:0}},{{opacity:0.22,duration:0.16,ease:"power2.out"}},{t+dur-0.10:.2f});'
            f'tl.to("#wash{r}",{{opacity:0,duration:0.55,ease:"power2.inOut"}},{t+dur+0.08:.2f});'
            f'tl.fromTo("#chip{r}",{{scale:1}},{{scale:1.07,duration:0.16,ease:"power2.out"}},{t+dur-0.10:.2f});'
            f'tl.to("#chip{r}",{{scale:1,duration:0.40,ease:"power2.inOut"}},{t+dur+0.08:.2f});')


def pill(key, label, dark):
    px, py = POS[key]
    return (f'<div class="pill" id="p_{key}" '
            f'style="left:{px}px;top:{py}px;width:{PILL_W[key]}px;opacity:0">'
            f'<span class="pico{" dk" if dark else ""}">'
            f'<img src="assets/marks/{key}.png" alt=""/><span class="plive"></span></span>'
            f'<span class="plbl">{esc(label)}</span></div>')


rows_html = "".join(
    f'<div class="trow" style="top:{row_y(r)}px">'
    f'<div class="tchip" id="chip{r}" style="background:{col}">{ln}</div>'
    f'<div class="ttrack"><div class="wash" id="wash{r}" style="background:{col}"></div></div>'
    f'</div>'
    for r, (ln, col) in enumerate(TIERS))
lines_html = "".join(
    f'<div class="rline" style="top:{row_y(r)}px"></div>' for r in range(1, 5))

pills_html = "".join(pill(k, lb, dk) for k, lb, _, _, dk in TOOLS)

board = f'''
<div class="board">
  <div id="panel" class="fsedge">
    <div id="rowsbg">{rows_html}{lines_html}</div>
  </div>
  <div id="pills">{pills_html}</div>
</div>'''

CTA_AT = 44.40
bjs = [
    # ---- the board is drawn empty, in the first second, while he says "ChatGPT is"
    'tl.fromTo("#panel",{scaleY:0.84,opacity:0},'
    '{scaleY:1,opacity:1,duration:0.52,ease:"power3.out"},0.04);',
    fade("#in0 .tchip", 0.22, 0.42, y=20, stag=0.055),
    growx("#in0 .rline", 0.30, 0.46, stag=0.055),
]

# ---- ChatGPT -> D ------------------------------------------------------------
bjs += [pick_up("chatgpt", T(3)),               # "terrible"
        place("chatgpt", T(7) - 0.10)]          # lands on "2026"
# "...anyone that says otherwise are stuck in 2023" - the D row answers, no new text
bjs += [f'tl.fromTo("#wash4",{{opacity:0}},{{opacity:0.30,duration:0.22,ease:"power2.out"}},{T(14):.2f});',
        f'tl.to("#wash4",{{opacity:0,duration:0.70,ease:"power2.inOut"}},{T(16):.2f});']

# ---- Copilot -> D ------------------------------------------------------------
bjs += [pick_up("copilot", T(17)),              # "Copilot"
        place("copilot", T(20) - 0.10)]         # lands on "worse"
# the B-roll covers 9.30-14.30; the board resumes for Perplexity

# ---- Perplexity -> A ---------------------------------------------------------
bjs += [pick_up("perplexity", T(38)),           # "Perplexity"
        place("perplexity", T(41) - 0.10)]      # lands on "good."
# ---- Grok -> A ---------------------------------------------------------------
bjs += [pick_up("grok", T(49)),                 # "Grok"
        place("grok", T(53) - 0.10)]            # lands on "good,"
# "...it has access to all of X" -> a live dot on the tile, then the A chip answers
bjs += [fade("#p_grok .plive", T(62) + 0.04, 0.30, y=0),
        f'tl.fromTo("#p_grok .plive",{{scale:0.6}},{{scale:1,duration:0.34,ease:"power3.out"}},{T(62)+0.04:.2f});',
        f'tl.fromTo("#chip1",{{scale:1}},{{scale:1.07,duration:0.16,ease:"power2.out"}},{T(71):.2f});',
        f'tl.to("#chip1",{{scale:1,duration:0.42,ease:"power2.inOut"}},{T(71)+0.18:.2f});']

# ---- Manus -> B --------------------------------------------------------------
bjs += [pick_up("manus", T(73)),                # "Manus"
        place("manus", T(90) - 0.44)]           # lands ON "B tier"

# ---- Claude -> A -------------------------------------------------------------
bjs += [pick_up("claude", T(92)),               # "Claude"
        place("claude", T(107) - 0.44)]         # lands ON "A tier"

# ---- Gemini -> S ------------------------------------------------------------
bjs += [pick_up("gemini", T(110)),              # "Gemini"
        place("gemini", T(113) - 0.32)]         # lands ON "absolute"

# ---- NotebookLM -> S ---------------------------------------------------------
bjs += [pick_up("notebooklm", T(124)),          # "Notebook"
        place("notebooklm", T(133) - 0.40)]     # lands ON "GOATed"
# the board is complete - settle it
bjs += [f'tl.fromTo("#rowsbg",{{scale:1}},{{scale:1.012,duration:0.30,ease:"power2.out"}},{T(135):.2f});',
        f'tl.to("#rowsbg",{{scale:1,duration:0.55,ease:"power2.inOut"}},{T(135)+0.30:.2f});']

beat(0.0, CTA_AT, board, bjs, cls="boardin")

# =================================================================== CTA
GUIDE_ORDER = ["gemini", "notebooklm", "perplexity", "grok",
               "claude", "manus", "chatgpt", "copilot"]
CTA_WORD = "AI"                # the comment keyword; the DM automation is wired to the same word
_dark = {k: dk for k, _, _, _, dk in TOOLS}
chips = "".join(
    f'<span class="lchip{" dk" if _dark[k] else ""}">'
    f'<img src="assets/marks/{k}.png" alt=""/></span>' for k in GUIDE_ORDER)

letters = "".join(f'<span class="mk lm"><span class="lt fsg">{esc(c)}</span></span>' for c in CTA_WORD)
cta = f'''
<div class="ctawrap">
  <img class="fstile" src="assets/logos/flowstone.png" alt=""/>
  <div class="lgrid">{chips}</div>
  <div class="cbox">
    <span class="cboxedge"></span>
    <span class="cboxlbl">Adaugă un comentariu\u2026</span>
    <span class="cboxfree">
      <span class="qm">\u201E</span>{letters}<span class="qm">\u201D</span>
    </span>
  </div>
</div>'''

cjs = [
    f'tl.fromTo("#in1 .fstile",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.45,ease:"power3.out"}},{T(140)+0.02:.2f});',
    fade("#in1 .lchip", T(144) + 0.02, 0.44, y=22, stag=0.055),
    # the empty comment field arrives on "comment"
    f'tl.fromTo("#in1 .cbox",{{opacity:0,y:20,scale:0.96}},'
    f'{{opacity:1,y:0,scale:1,duration:0.40,ease:"power3.out"}},{T(155)+0.02:.2f});',
    # ...the placeholder clears just before the word
    f'tl.to("#in1 .cboxlbl",{{opacity:0,duration:0.16,ease:"power2.in"}},{T(156)-0.32:.2f});',
    # ...and the keyword sets in behind its own mask, one letter at a time - the house move,
    # not a textContent swap. Quotes bracket it once the letters are away.
    f'tl.fromTo("#in1 .cboxfree",{{opacity:0}},{{opacity:1,duration:0.01}},{T(156)-0.10:.2f});',
    f'tl.fromTo("#in1 .lt",{{yPercent:112}},{{yPercent:0,duration:0.40,'
    f'ease:"power3.out",stagger:0.07}},{T(156)-0.08:.2f});',
    f'tl.fromTo("#in1 .qm",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.34,'
    f'ease:"power3.out",stagger:0.30}},{T(156)+0.10:.2f});',
    # the field confirms: the gradient hairline lights up and the pill takes one soft breath
    f'tl.to("#in1 .cboxedge",{{opacity:1,duration:0.30,ease:"power2.out"}},{T(156)+0.46:.2f});',
    f'tl.fromTo("#in1 .cbox",{{scale:1}},{{scale:1.035,duration:0.18,ease:"power2.out"}},{T(156)+0.46:.2f});',
    f'tl.to("#in1 .cbox",{{scale:1,duration:0.46,ease:"power2.inOut"}},{T(156)+0.64:.2f});',
]

beat(CTA_AT, TOTAL, cta, cjs, cls="ctain")

# =================================================================== ground
bgjs = []

EXTRA = f"""
.inner.boardin,.inner.ctain{{display:block;padding:0;top:{BOARD_TOP}px;height:{BH}px}}
.board{{position:relative;width:{BW}px;height:{BH}px}}

/* ---------- the dark board panel ---------- */
#panel{{position:absolute;inset:0;background:{PANEL};border-radius:14px;overflow:hidden;
  box-shadow:0 26px 60px rgba(0,0,0,0.55),0 0 90px rgba(60,108,240,0.18);transform-origin:50% 50%}}
#rowsbg{{position:absolute;inset:0;transform-origin:50% 60%}}
/* the original theme styled .trow as a light table row: keep these resets, or the dark panel
   renders light grey if a theme ever styles .trow again. */
.trow{{position:absolute;left:0;width:{BW}px;height:{ROW_H}px;display:flex;
  background:transparent;border:none;border-radius:0;padding:0;box-shadow:none;gap:0}}
.tchip{{width:{CHIP_W}px;height:{ROW_H}px;display:flex;align-items:center;
  justify-content:center;font-size:52px;font-weight:900;color:{CHIP_INK};
  letter-spacing:1px;opacity:0;flex:0 0 {CHIP_W}px}}
.ttrack{{position:relative;flex:1;height:{ROW_H}px;overflow:hidden}}
.wash{{position:absolute;inset:0;opacity:0}}
.rline{{position:absolute;left:{CHIP_W}px;right:0;height:1px;background:{ROWLINE};
  transform-origin:left center;transform:scaleX(0)}}

/* ---------- tiles ---------- */
#pills{{position:absolute;left:0;top:0;width:{BW}px;height:{BH}px}}
.pill{{position:absolute;height:{PILL_H}px;border-radius:11px;
  background:{PILL_BG};border:1px solid {PILL_BORDER};
  box-shadow:0 16px 36px rgba(0,0,0,0.42);display:flex;align-items:center;gap:14px;
  padding:0 16px;transform-origin:50% 50%}}
.pico{{width:62px;height:62px;border-radius:14px;flex:0 0 62px;position:relative;
  overflow:hidden;background:#FFFFFF}}
.pico.dk{{background:#0B0B0B}}
.pico img{{width:100%;height:100%;object-fit:cover;display:block}}
.plbl{{font-size:30px;font-weight:800;color:{PILL_TEXT};letter-spacing:-0.5px;white-space:nowrap}}
.plive{{position:absolute;right:-6px;top:-6px;width:18px;height:18px;border-radius:50%;
  background:#BFFF7F;border:3px solid {PILL_BG};opacity:0}}

/* ---------- CTA: FlowStone tile, logo grid, Instagram (RO, dark) comment field ---------- */
.ctawrap{{display:flex;flex-direction:column;align-items:center;gap:34px;
  width:{BW}px;height:{BH}px;justify-content:center}}
.fstile{{width:128px;height:128px;border-radius:22.5%;opacity:0;
  box-shadow:0 0 0 2px rgba(255,255,255,0.10),0 18px 60px rgba(25,228,248,0.22),0 0 90px rgba(136,40,222,0.22)}}
.lgrid{{display:grid;grid-template-columns:repeat(4,118px);gap:26px;justify-content:center}}
.lchip{{width:118px;height:118px;border-radius:26px;overflow:hidden;background:#FFFFFF;
  border:1px solid rgba(255,255,255,0.14);box-shadow:0 12px 26px rgba(0,0,0,0.45);opacity:0}}
.lchip.dk{{background:#0B0B0B;border-color:rgba(255,255,255,0.22)}}
.lchip img{{width:100%;height:100%;object-fit:cover;display:block}}
.cbox{{position:relative;width:700px;height:124px;border-radius:100px;background:{CARD};
  border:2px solid rgba(255,255,255,0.14);display:flex;align-items:center;
  justify-content:center;padding:0 40px;opacity:0;
  box-shadow:0 14px 32px rgba(0,0,0,0.45)}}
.cboxedge{{position:absolute;inset:-2px;border-radius:100px;padding:3px;background:{GRAD};opacity:0;
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
  mask-composite:exclude;pointer-events:none}}
.cboxlbl{{position:absolute;left:0;right:0;text-align:center;
  font-size:36px;font-weight:500;color:{GREY}}}
.cboxfree{{display:flex;align-items:center;justify-content:center;opacity:0}}
.qm{{font-size:76px;font-weight:900;color:{A};line-height:1;opacity:0;
  transform-origin:50% 60%}}
.lm{{overflow:hidden;display:block}}
.lt{{display:block;font-size:70px;font-weight:900;letter-spacing:2px;line-height:1.16}}
"""

HTML = ('<!doctype html><html lang="ro"><head><meta charset="UTF-8"/>'
        '<meta name="viewport" content="width=1080, height=1920"/>'
        '<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>'
        f'<style>{CSS}{EXTRA}</style></head><body>'
        f'<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" '
        f'data-width="1080" data-height="1920">'
        f'<div id="bgz" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="0">'
        f'<div id="grid"></div><div id="vign"></div></div>'
        + "".join(clips) +
        '</div><script>window.__timelines=window.__timelines||{};'
        'const tl=gsap.timeline({paused:true});\n'
        + "\n".join(bgjs) + "\n" + "\n".join(tw) +
        '\nwindow.__timelines["main"]=tl;</script></body></html>')
open("index.html", "w").write(HTML)
print(f"cards: {_bi[0]} beats, total {TOTAL}s")
print(f"  hold point ({HOLD_CX},{HOLD_CY})  rows {[row_y(r) for r in range(5)]}")
