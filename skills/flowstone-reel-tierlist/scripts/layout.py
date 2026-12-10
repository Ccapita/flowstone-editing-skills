"""Layout constants for the FlowStone TIER LIST reel. Shared by every build step.

    0 ───────────────────────────  Reels top band: NOTHING important above ~190
    200                            dark board panel (.inner top 200, 936x605)
    805                            board bottom
         caption corridor          CAPTION_CY 880 (2-3 words, one line)
    ~935 ← head-top at the median  the head breaks the card edge by POP px
    1040 ── speaker card top
    1536 ── bottom fifth: only the speaker's body lives here (no text, no tiles)
    1920 ──────────────────────

Why captions sit at ~46% and not at the usual ~65% (CLAUDE.md): in this format the speaker's face IS at
55-70%, and captions never cover the face. The corridor between the board and the head is the caption line.

Coordinate spaces:
    video   the speaker plate scaled to VID_W wide (VID_W x VID_H)
    canvas  the final 1080x1920 frame
    canvas_y = video_y + VID_Y0

VID_Y0 is the one number to re-derive per project. Measure with head_top.py, then set
VID_Y0 = FR_Y - POP - median_head_top. Pin to the p5/p10 head-top, not the absolute min, when the extreme
frames sit in one short stretch (head_top.py will then report COLLIDES against the min - expected).

THIS FILE IS EDITED PER PROJECT: copy it next to the project's own scripts if you change it, or edit it here
and note that the values belong to whichever reel was built last. Defaults below = Codrin's camera
(2160x3840 vertical, 30 fps), wide plate = the 9:16 cut scaled to 1000 wide (1000x1778), matte built FROM
the wide plate so the re-projection is an identity.
"""

W, H = 1080, 1920
BAND_H = 1000                  # motion-graphics band (board, B-roll, CTA live above this)
NAVY_RGB = (11, 15, 23)
SAFE_TOP = 190                 # Instagram/TikTok top overlay: nothing important above this

# ---- the floating speaker card ---------------------------------------------
FR_X, FR_Y = 40, 1040
FR_W, FR_H = 1000, 840
FR_R = 40                      # corner radius

# ---- where the scaled speaker plate sits on the canvas ----------------------
VID_W = 1000
VID_H = 1778                   # 2160x3840 master scaled to 1000 wide
VID_Y0 = 273                   # RE-DERIVE per project with head_top.py. 273 = first.MP4 framing (median head-top 662 in the 1000-wide plate)
POP = 105                      # how far the head breaks the card edge at the median

# ---- the strip of head drawn ABOVE the card edge ----------------------------
POP_TOP = 900                  # canvas; above the highest head-top, below the caption glyphs (~891)
POP_H = FR_Y - POP_TOP         # 140
POP_SRC_Y = POP_TOP - VID_Y0   # in video space

# ---- visible window of the speaker plate inside the card --------------------
CROP_SRC_Y = FR_Y - VID_Y0     # in video space (needs CROP_SRC_Y + FR_H <= VID_H)

# ---- B-roll card (sits where the board is, never over the CTA) --------------
BR_X, BR_Y = 70, 230
BR_W, BR_H = 940, 529          # 16:9
BR_R = 26

# ---- captions ---------------------------------------------------------------
# Centred, in the corridor between the board / B-roll bottom and the MINIMUM head-top.
# Re-check per project with head_top.py.
CAPTION_CY = 870
CAPTION_SIZE = 58

FPS = 30

# ---- matte -> wide plate mapping --------------------------------------------
# matte.py builds the matte FROM the wide plate, so this is an identity.
MATTE_SRC_W, MATTE_SRC_H = VID_W, VID_H
MATTE_SCALE = 1.0
MATTE_OX = 0
