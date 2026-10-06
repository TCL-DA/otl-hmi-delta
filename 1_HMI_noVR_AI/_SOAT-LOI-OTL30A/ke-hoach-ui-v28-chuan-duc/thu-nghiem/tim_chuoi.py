# -*- coding: utf-8 -*-
"""AP0 - tim chuoi trong file nhi phan (ASCII va UTF-16LE).   Chi doc.
   python tim_chuoi.py <file> <regex> [so ky tu toi thieu=4] [toi da dong=80]"""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
f, rx = sys.argv[1], re.compile(sys.argv[2], re.I)
nmin = int(sys.argv[3]) if len(sys.argv) > 3 else 4
toi_da = int(sys.argv[4]) if len(sys.argv) > 4 else 80
b = open(f, 'rb').read()
seen, n = set(), 0
for m in re.finditer(rb'[\x20-\x7e]{%d,200}' % nmin, b):
    s = m.group().decode('ascii')
    if rx.search(s) and s not in seen:
        seen.add(s)
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){%d,200}' % nmin, b):
    s = m.group().decode('utf-16le')
    if rx.search(s) and s not in seen:
        seen.add(s)
for s in sorted(seen)[:toi_da]:
    print(s[:160])
print('-- %d chuoi khop (in toi da %d)' % (len(seen), toi_da))
