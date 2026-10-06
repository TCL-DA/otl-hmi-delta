# -*- coding: utf-8 -*-
"""AP0 - in cac chuoi nam GAN mot chuoi moc trong file nhi phan (theo vi tri file), ca ASCII lan UTF-16LE.
   python chuoi_quanh.py <file> <chuoi moc> [truoc=12] [sau=25]      Chi doc."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
f, moc = sys.argv[1], sys.argv[2]
truoc = int(sys.argv[3]) if len(sys.argv) > 3 else 12
sau = int(sys.argv[4]) if len(sys.argv) > 4 else 25
b = open(f, 'rb').read()
ds = []
for m in re.finditer(rb'[\x20-\x7e]{3,120}', b):
    ds.append((m.start(), m.group().decode('ascii'), 'a'))
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){3,120}', b):
    ds.append((m.start(), m.group().decode('utf-16le'), 'u'))
ds.sort()
vt = [i for i, (o, s, k) in enumerate(ds) if s == moc]
print('so lan gap "%s": %d' % (moc, len(vt)))
for i in vt[:4]:
    print('--- tai offset 0x%X (%s):' % (ds[i][0], ds[i][2]))
    print(' | '.join(s for o, s, k in ds[max(0, i - truoc):i + sau + 1]))
