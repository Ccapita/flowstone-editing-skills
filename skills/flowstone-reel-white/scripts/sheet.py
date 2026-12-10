"""python sheet.py <video> <out.jpg> <cols> <y0> <y1> t1 t2 ... : labelled contact sheet (frames cropped to rows y0..y1)."""
import sys, subprocess
from PIL import Image, ImageDraw
v, out, cols, y0, y1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ts = [float(x) for x in sys.argv[6:]]
W = 1080; h = y1 - y0; sc = 0.4
ims = []
for t in ts:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = Image.frombytes("RGB", (1080, 1920), raw[:1080 * 1920 * 3]).crop((0, y0, W, y1)).resize((round(W * sc), round(h * sc)))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 70, 26], fill=(255, 0, 0)); d.text((5, 5), f"{t:.2f}", fill=(255, 255, 255))
    ims.append(im)
rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (cols * ims[0].width + (cols - 1) * 4, rows * ims[0].height + (rows - 1) * 4), (128, 128, 128))
for k, im in enumerate(ims): sh.paste(im, ((k % cols) * (im.width + 4), (k // cols) * (im.height + 4)))
sh.save(out, quality=88); print(out, sh.size)
