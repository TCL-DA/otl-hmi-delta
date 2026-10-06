# -*- coding: utf-8 -*-
"""Ghep nhieu anh thanh mot to de xem mot lan (luat C3: ghep to, cat vung).
   python ghep_to.py <ra.png> <cot> [--cat x0,y0,x1,y1] <nhan>=<anh> ..."""
import sys
from PIL import Image, ImageDraw, ImageFont

out, cols = sys.argv[1], int(sys.argv[2])
args = sys.argv[3:]
cat = None
if args and args[0] == '--cat':
    cat = tuple(int(v) for v in args[1].split(','))
    args = args[2:]
ims = []
for a in args:
    nhan, p = a.split('=', 1)
    im = Image.open(p).convert('RGB')
    if cat:
        im = im.crop(cat)
    ims.append((nhan, im))
w = max(im.width for _, im in ims)
h = max(im.height for _, im in ims)
rows = (len(ims) + cols - 1) // cols
try:
    f = ImageFont.truetype('arial.ttf', 20)
except OSError:
    f = ImageFont.load_default()
sheet = Image.new('RGB', (cols * w + (cols + 1) * 8, rows * (h + 30) + 8), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, (nhan, im) in enumerate(ims):
    x = 8 + (i % cols) * (w + 8)
    y = 8 + (i // cols) * (h + 30)
    d.text((x, y), nhan, fill=(255, 255, 255), font=f)
    sheet.paste(im, (x, y + 26))
sheet.save(out)
print('da ghep %d anh -> %s (%dx%d)' % (len(ims), out, sheet.width, sheet.height))
