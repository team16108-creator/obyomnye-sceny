# python3 лист.py proba раскадровка-A4-черновик.png
# Складывает пробные кадры в один лист, по 13 в ряд, с секундой в углу.
import sys, os, glob
from PIL import Image, ImageDraw
src = sys.argv[1] if len(sys.argv) > 1 else 'proba'
out = sys.argv[2] if len(sys.argv) > 2 else 'раскадровка-A4-черновик.png'
fs = sorted(glob.glob(os.path.join(src, '*.jpg')))
if not fs: raise SystemExit('нет кадров в ' + src)
COLS = 13
im0 = Image.open(fs[0]); w, h = im0.size
rows = (len(fs) + COLS - 1) // COLS
sheet = Image.new('RGB', (w * COLS, h * rows), (0, 0, 0))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    x, y = (i % COLS) * w, (i // COLS) * h
    sheet.paste(Image.open(f), (x, y))
    d.text((x + 5, y + 4), os.path.basename(f)[:-4].lstrip('0') + ' c', fill=(255, 220, 120))
sheet.save(out)
print(out, sheet.size, len(fs), 'кадров')
