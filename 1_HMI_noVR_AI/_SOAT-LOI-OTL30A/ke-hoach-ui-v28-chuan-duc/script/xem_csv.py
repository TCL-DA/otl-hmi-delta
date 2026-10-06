# -*- coding: utf-8 -*-
"""Xem nhanh mot CSV kiem ke: python xem_csv.py <csv> <cot=gia tri|cot~regex> ... [--cot a,b,c] [--toi-da N]"""
import csv, re, sys
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')))
cot, toi_da, loc = None, 60, []
i = 2
while i < len(sys.argv):
    a = sys.argv[i]
    if a == '--cot':
        cot = sys.argv[i + 1].split(','); i += 2; continue
    if a == '--toi-da':
        toi_da = int(sys.argv[i + 1]); i += 2; continue
    loc.append(a); i += 1
for f in loc:
    if '~' in f:
        k, v = f.split('~', 1)
        rows = [r for r in rows if re.search(v, r.get(k, ''))]
    else:
        k, v = f.split('=', 1)
        rows = [r for r in rows if r.get(k, '') == v]
print('%d dong' % len(rows))
for r in rows[:toi_da]:
    ks = cot or list(r.keys())
    print(' | '.join('%s' % (r.get(k, '') or '-')[:46] for k in ks))
