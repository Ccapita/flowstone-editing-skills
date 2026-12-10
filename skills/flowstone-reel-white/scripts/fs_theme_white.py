"""FlowStone WHITE theme for the popout card generators (gen.py, references/examples/gen-yoom-white.py).

Light counterpart of fs_theme.py (the navy plate used by flowstone-reel-glass), same brand, Oct 2026:
- Ground: white #FFFFFF with very soft logo light (cyan top-left, violet lower right), so the plate is not flat.
- Ink: FlowStone navy #0B0F17 for every word (never pure black #000, never the old #141414).
- Accent: logo blue #3C6CF0 for single-colour elements. The glacier cyan of the dark reels is too pale on white.
- Gradient: the logo's glowing stripe cyan #19E4F8 -> blue #3C6CF0 -> violet #8828DE on card edges, graphs going up,
  meters and payoff keywords.
- Tinted cards: rgba(60,108,240,0.06) fill + gradient hairline edge (the white skill's "rgba(ACCENT,0.07)" rule).
- Red stays for "lost / expensive / the rival". The FlowStone mark sits on its white tile with a soft shadow.

Usage at the top of a generator:
    import os, sys
    sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-white"), "scripts"))
    from fs_theme_white import *
then put FS_CSS at the END of the <style> block and SVG_DEFS right after <body>.
"""
from fs_theme import norm, num_ro, SVG_DEFS, CYAN, BLUE, VIOLET, GRAD, NAVY, RED, REDD, WA, WAB, WAIN

INK = NAVY                         # every word on the white plate
BG = "#FFFFFF"
A = BLUE                           # logo blue: single-colour accent on white
AB = CYAN
AD = "rgba(60,108,240,0.40)"       # accent border
GL = "rgba(60,108,240,0.13)"       # accent glow (the white skill's 0.13)
TINT = "rgba(60,108,240,0.06)"     # tinted card / pill fill
CARD = TINT
GREY = "#6b7385"                   # secondary text on white

FS_CSS = f"""
html,body{{background:{BG} !important}}
#bgz{{background:
  radial-gradient(620px 460px at 8% 4%,rgba(25,228,248,0.10),transparent 70%),
  radial-gradient(640px 520px at 96% 92%,rgba(136,40,222,0.09),transparent 70%),
  {BG} !important}}
#grid{{background-image:linear-gradient(rgba(60,108,240,0.10) 1px,transparent 1px),linear-gradient(90deg,rgba(60,108,240,0.10) 1px,transparent 1px) !important}}
#glow{{background:radial-gradient(circle,rgba(60,108,240,0.13),transparent 65%) !important}}
.pt{{background:{CYAN} !important;box-shadow:0 0 10px rgba(25,228,248,0.6) !important}}
.pt:nth-child(even){{background:{VIOLET} !important;box-shadow:0 0 10px rgba(136,40,222,0.5) !important}}
.stk{{background:linear-gradient(90deg,transparent,{CYAN},{VIOLET},transparent) !important;opacity:0.22 !important}}
/* every big word goes navy on white (the template wrote #fff) */
.big,.introt1,.lt,.vt1,.cn,.fsname,.plane,.ltxt,.paypill,.cmi{{color:{INK} !important;text-shadow:none !important}}
.cs,.vt2,.cal,.unit2{{color:{GREY} !important}}
.cmi.bad{{color:#b23a50 !important}}
.cal.hot{{color:#fff !important}}
/* WhatsApp keeps its own dark UI (a real interface), so .waname stays white */
/* dark glass fills of the dark template -> tinted white cards */
.crow,.lrow,.calg,.vbox,.inner.cta,.paypill{{background:{TINT} !important;box-shadow:0 10px 30px rgba(11,15,23,0.06) !important}}
.ava{{background:linear-gradient(135deg,#dfe6f6,#c9d4ee) !important}}
.meter{{background:rgba(11,15,23,0.06) !important}}
/* gradient text for payoff keywords: add class "fsg" to any element; .kw is gradient by default */
.fsg,.kw{{background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent !important;
  -webkit-text-fill-color:transparent;text-shadow:none !important;filter:drop-shadow(0 6px 16px rgba(60,108,240,0.18))}}
/* gradient hairline edge: add class "fsedge" to any card (keeps its own background) */
.fsedge{{border-color:transparent !important}}
.fsedge:not(.inner):not(.innerfull){{position:relative}}
.fsedge.abs{{position:absolute !important}}
.fsedge::before{{content:"";position:absolute;inset:0;border-radius:inherit;padding:2px;background:{GRAD};
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
  mask-composite:exclude;pointer-events:none}}
.fstile{{border-radius:22.5%;box-shadow:0 0 0 1px rgba(11,15,23,0.06),0 18px 50px rgba(60,108,240,0.22),0 0 80px rgba(136,40,222,0.14)}}
"""
