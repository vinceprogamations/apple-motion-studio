# Tile a folder of stills (named <t>.jpg) into one labelled contact sheet, for frame-by-frame review.
# Usage: python3 contact_sheet.py <stills dir> <out.jpg> [--cols 4]
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 4
fs = sorted(glob.glob(os.path.join(d, '[0-9]*.jpg')), key=lambda f: float(os.path.basename(f)[:-4]))
w0, h0 = Image.open(fs[0]).size if fs else (16, 9); W = 640 if w0 >= h0 else 360; H = round(W * h0 / w0); im = Image.new('RGB', (W * cols, H * ((len(fs) + cols - 1) // cols)))
for i, f in enumerate(fs):
    t = Image.open(f).resize((W, H)); ImageDraw.Draw(t).text((10, 10), os.path.basename(f)[:-4] + 's', fill='white'); im.paste(t, ((i % cols) * W, (i // cols) * H))
im.save(out, quality=85); print(out, len(fs), 'frames')
