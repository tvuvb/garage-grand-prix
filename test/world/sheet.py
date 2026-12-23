# contact sheet: python3 sheet.py out.png cols files...
import sys
from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
s = min(1, 1800 / (w * cols)); w, h = int(w * s), int(h * s)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (w * cols, h * rows), "black")
for i, (im, f) in enumerate(zip(ims, files)):
    S.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    ImageDraw.Draw(S).text(((i % cols) * w + 4, (i // cols) * h + 4), f.split("/")[-1], fill="yellow")
S.save(out)
