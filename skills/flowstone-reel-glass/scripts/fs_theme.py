"""FlowStone theme for the card generators (gen.py and references/examples/gen-*.py).

Source of truth: stoneflow.ro and the flowstone-reel-dark skill (draw.py / brand.py, Oct 2026).
- Ground: navy #0B0F17 with soft logo light (cyan top-left, violet lower right), never pure black.
- Accent: glacier #5ED3E6 (the calmed logo cyan) for single-colour elements.
- Gradient: the logo's glowing stripe cyan #19E4F8 -> blue #3C6CF0 -> violet #8828DE, for card edges,
  graphs, meters and payoff keywords. White stays the text colour.
- Red stays for "lost / expensive / the rival". The mark is navy: always on its white tile (assets/logos/flowstone.png).

Usage at the top of a generator:
    import os, sys
    sys.path.insert(0, os.path.join(os.environ.get("FS_SKILL", "/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass"), "scripts"))
    from fs_theme import *
then put FS_CSS at the END of the <style> block (it overrides the base rules) and SVG_DEFS right after <body>.
"""
import re, unicodedata

A = "#5ED3E6"                      # glacier: single-colour accent
AB = "#19E4F8"                     # bright cyan (logo stripe start)
AD = "rgba(94,211,230,0.45)"       # accent border
GL = "rgba(94,211,230,0.16)"       # accent glow
CYAN, BLUE, VIOLET = "#19E4F8", "#3C6CF0", "#8828DE"
VD = "rgba(136,40,222,0.45)"
NAVY = "#0B0F17"
CARD = "rgba(17,23,36,0.86)"       # card fill on the navy plate
RED = "#ff5470"; REDD = "rgba(255,84,112,0.45)"
GREY = "#8b93a3"
GRAD = f"linear-gradient(120deg,{CYAN} 0%,{BLUE} 52%,{VIOLET} 100%)"
WA = "#25D366"; WAB = "#005c4b"; WAIN = "#1f2c33"   # WhatsApp keeps its own UI colours


def norm(s):
    """Match key for triggers: lowercase, Romanian diacritics folded (ș->s, ă->a), punctuation dropped.
    The original template kept only [a-z0-9àèéìòù], which turned "și" into "i" and broke Romanian triggers."""
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", "", s)


def num_ro(n, dec=0):
    """Romanian number format: dot for thousands, comma for decimals (1.500, 3,5)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# SVG gradient referenced as stroke="url(#fsg)" / fill="url(#fsg)" by graphs.
SVG_DEFS = (f'<svg width="0" height="0" style="position:absolute"><defs>'
            f'<linearGradient id="fsg" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{CYAN}"/><stop offset=".52" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/>'
            f'</linearGradient>'
            f'<linearGradient id="fsga" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>'
            f'</linearGradient></defs></svg>')

# Appended last in <style>: navy plate + logo light, gradient particles, gradient edges and keywords.
FS_CSS = f"""
html,body{{background:{NAVY} !important}}
#bgz{{background:
  radial-gradient(620px 460px at 8% 4%,rgba(25,228,248,0.20),transparent 70%),
  radial-gradient(640px 520px at 96% 92%,rgba(136,40,222,0.22),transparent 70%),
  {NAVY}}}
#grid{{background-image:linear-gradient(rgba(94,211,230,0.045) 1px,transparent 1px),linear-gradient(90deg,rgba(94,211,230,0.045) 1px,transparent 1px) !important}}
#glow{{background:radial-gradient(circle,rgba(60,108,240,0.24),transparent 65%) !important}}
.pt:nth-child(even){{background:{VIOLET} !important;box-shadow:0 0 12px {VIOLET} !important}}
.stk{{background:linear-gradient(90deg,transparent,{CYAN},{VIOLET},transparent) !important}}
/* gradient text for payoff keywords: add class "fsg" to any element */
.fsg,.kw{{background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent !important;
  -webkit-text-fill-color:transparent;text-shadow:none !important;filter:drop-shadow(0 0 22px rgba(60,108,240,0.35))}}
/* gradient hairline edge: add class "fsedge" to any card (keeps its own background) */
.fsedge{{border-color:transparent !important}}
.fsedge:not(.inner):not(.innerfull){{position:relative}}
/* an absolutely positioned card with the gradient edge: add class "abs" too, or the rule above drops it into the flow */
.fsedge.abs{{position:absolute !important}}
.fsedge::before{{content:"";position:absolute;inset:0;border-radius:inherit;padding:2px;background:{GRAD};
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
  mask-composite:exclude;pointer-events:none}}
.fstile{{border-radius:22.5%;box-shadow:0 0 0 2px rgba(255,255,255,0.10),0 18px 60px rgba(25,228,248,0.22),0 0 90px rgba(136,40,222,0.22)}}
"""
