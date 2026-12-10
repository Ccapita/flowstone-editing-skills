"""FlowStone theme for the tier-list cards (gen.py imports it).

Source of truth: stoneflow.ro and the flowstone-reel-dark / flowstone-reel-glass skills (Oct 2026).
  * Ground: FlowStone navy #0B0F17 with soft logo light (cyan top-left, violet lower right) and a faint
    glacier grid. Never pure black, never the old cream.
  * Gradient: the logo's glowing stripe cyan #19E4F8 -> blue #3C6CF0 -> violet #8828DE, on card edges
    (class `fsedge`) and the CTA keyword (class `fsg`). White stays the text colour.
  * Glacier #5ED3E6 for single-colour details. Red #ff5470 only for "lost / the rival".
  * Font: Inter (bundled) for the cards, Montserrat Black for captions (every Romanian glyph).

Animation language (kept from the original skill): type rises from behind its own mask, rules and bars
scale from their own origin, power3.inOut, tiles physically translate into their row. No stamps, no
eyebrows, no grey sub-lines (FlowStone rule, same as flowstone-reel-dark rules 24 and 32).
"""

NAVY = "#0B0F17"
INK = "#FFFFFF"                    # text on the navy ground
INK_SOFT = "#C9CFDA"
GREY = "#8B93A3"
A = "#5ED3E6"                      # glacier accent
CYAN, BLUE, VIOLET = "#19E4F8", "#3C6CF0", "#8828DE"
GRAD = f"linear-gradient(120deg,{CYAN} 0%,{BLUE} 52%,{VIOLET} 100%)"
CARD = "#1C1C1E"                   # Apple dark card, as in flowstone-reel-dark
CARD2 = "#2C2C2E"
RED = "#ff5470"
LINE = "rgba(94,211,230,0.045)"    # grid lines

CSS = f"""
@font-face{{font-family:"IT";src:url("assets/fonts/Inter.ttf") format("truetype");font-weight:100 900;font-style:normal;}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:{NAVY};
  font-family:"IT",-apple-system,sans-serif;-webkit-font-smoothing:antialiased;color:{INK}}}
#root{{position:relative;width:1080px;height:1920px;background:{NAVY}}}

/* ---------- ambient ground: navy plate + logo light + faint grid ---------- */
#bgz{{position:absolute;inset:0;overflow:hidden;background:
  radial-gradient(620px 460px at 8% 6%,rgba(25,228,248,0.20),transparent 70%),
  radial-gradient(700px 560px at 96% 58%,rgba(136,40,222,0.22),transparent 70%),
  {NAVY}}}
#grid{{position:absolute;inset:-140px;
  background-image:linear-gradient({LINE} 1px,transparent 1px),linear-gradient(90deg,{LINE} 1px,transparent 1px);
  background-size:120px 120px}}
#vign{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,transparent 50%,rgba(0,0,0,0.35))}}

/* ---------- beat scaffolding ---------- */
.beat{{position:absolute;top:0;left:0;width:1080px;height:1920px}}
.inner{{position:absolute;left:72px;right:72px}}

/* ---------- type ---------- */
.mk{{overflow:hidden;display:block}}
.mk>*{{display:block}}

/* gradient text: payoff keyword, CTA keyword */
.fsg{{background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent !important;
  -webkit-text-fill-color:transparent;filter:drop-shadow(0 0 22px rgba(60,108,240,0.35))}}
/* gradient hairline edge on any card (keeps its own background) */
.fsedge{{position:relative}}
.fsedge::before{{content:"";position:absolute;inset:0;border-radius:inherit;padding:2px;background:{GRAD};
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
  mask-composite:exclude;pointer-events:none}}
"""
