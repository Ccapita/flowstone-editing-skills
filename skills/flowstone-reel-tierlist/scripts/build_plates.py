#!/usr/bin/env python3
"""Build every static plate the composite needs. Run once per project, from the root.

  seg/frame_shadow.png   drop shadow + soft logo glow under the floating speaker card
  seg/frame_mask.png     rounded-corner alpha for the speaker video
  seg/frame_border.png   gradient hairline (cyan -> blue -> violet) so the card reads as a FlowStone object
  seg/broll_mask.png     rounded-corner alpha for a B-roll card
  seg/broll_shadow.png   drop shadow under the B-roll card
  seg/broll_cover.png    navy plate that hides the board under a B-roll window

On the navy ground the card edge disappears without the hairline, and the head popout then reads as nothing.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import (W, H, FR_X, FR_Y, FR_W, FR_H, FR_R,
                    BR_X, BR_Y, BR_W, BR_H, BR_R, BAND_H, NAVY_RGB)

STOPS = [(0.0, (0x19, 0xE4, 0xF8)), (0.52, (0x3C, 0x6C, 0xF0)), (1.0, (0x88, 0x28, 0xDE))]


def grad_row(width, alpha):
    row = Image.new("RGBA", (width, 1))
    for px in range(width):
        u = px / max(1, width - 1)
        for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
            if u <= b:
                k = (u - a) / (b - a)
                row.putpixel((px, 0), tuple(round(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)) + (alpha,))
                break
    return row


os.makedirs("seg", exist_ok=True)

sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(sh)
d.rounded_rectangle([FR_X, FR_Y + 18, FR_X + FR_W, FR_Y + FR_H + 18], radius=FR_R, fill=(0, 0, 0, 150))
sh = sh.filter(ImageFilter.GaussianBlur(26))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gm = Image.new("L", (W, H), 0)
ImageDraw.Draw(gm).rounded_rectangle([FR_X, FR_Y, FR_X + FR_W, FR_Y + FR_H], radius=FR_R, outline=70, width=10)
glow.paste(grad_row(FR_W, 255).resize((FR_W, H)), (FR_X, 0),
           gm.filter(ImageFilter.GaussianBlur(18)).crop((FR_X, 0, FR_X + FR_W, H)))
Image.alpha_composite(sh, glow).save("seg/frame_shadow.png")

m = Image.new("L", (FR_W, FR_H), 0)
ImageDraw.Draw(m).rounded_rectangle([0, 0, FR_W - 1, FR_H - 1], radius=FR_R, fill=255)
m.save("seg/frame_mask.png")

bd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bm_ = Image.new("L", (W, H), 0)
ImageDraw.Draw(bm_).rounded_rectangle([FR_X, FR_Y, FR_X + FR_W - 1, FR_Y + FR_H - 1], radius=FR_R,
                                      outline=255, width=2)
bd.paste(grad_row(FR_W, 230).resize((FR_W, H)), (FR_X, 0), bm_.crop((FR_X, 0, FR_X + FR_W, H)))
bd.save("seg/frame_border.png")

bm = Image.new("L", (BR_W, BR_H), 0)
ImageDraw.Draw(bm).rounded_rectangle([0, 0, BR_W - 1, BR_H - 1], radius=BR_R, fill=255)
bm.save("seg/broll_mask.png")

bs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(bs).rounded_rectangle(
    [BR_X, BR_Y + 14, BR_X + BR_W, BR_Y + BR_H + 14], radius=BR_R, fill=(0, 0, 0, 140))
bs.filter(ImageFilter.GaussianBlur(22)).save("seg/broll_shadow.png")

# A STILL plate, never an infinite lavfi colour source - see ERRORS in SKILL.md.
cover = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cover.paste(NAVY_RGB + (255,), (0, 0, W, BAND_H))
cover.save("seg/broll_cover.png")

print("plates -> seg/")
print(f"  speaker card {FR_W}x{FR_H} at ({FR_X},{FR_Y})")
print(f"  B-roll card  {BR_W}x{BR_H} at ({BR_X},{BR_Y}), bottom edge {BR_Y+BR_H}")
