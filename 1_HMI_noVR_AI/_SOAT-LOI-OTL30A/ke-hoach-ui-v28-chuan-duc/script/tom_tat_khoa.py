# -*- coding: utf-8 -*-
"""AP0b §3/§12 — tom tat khoa lien dong, an/hien, cap bao mat, xac nhan tu phan-tu.csv."""
import csv, os, sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open(os.path.join(sys.argv[1], 'phan-tu.csv'), encoding='utf-8-sig')))

kh = defaultdict(list)
for r in rows:
    if r['khoa']:
        kh[(r['khoa'], r['khoa_muc'])].append(r)
print('== KHOA LIEN DONG (dia chi, muc duoc bam) -> so phan tu, man, vi du')
for (k, m), ls in sorted(kh.items()):
    man = Counter(int(r['man']) for r in ls)
    vd = '; '.join(sorted(set((r['ghi'] or ('->man ' + r['toi_man'])) for r in ls))[:14])
    print('%-5s bam duoc khi = %s | %3d phan tu | man %s | %s' % (k, m, len(ls), dict(sorted(man.items())), vd[:150]))

an = defaultdict(list)
for r in rows:
    if r['an_hien']:
        an[r['an_hien']].append(r)
print('== AN/HIEN (VisibleVar) -> so phan tu, man')
for k, ls in sorted(an.items()):
    print('%-10s %3d phan tu | man %s | loai %s' % (k, len(ls), sorted(set(int(r['man']) for r in ls)), dict(Counter(r['loai'] for r in ls))))

cap = Counter((r['cap'], r['loai'].split('.')[0]) for r in rows if r['cap'] not in ('', '0'))
print('== CAP BAO MAT khac 0:', dict(cap) or 'KHONG CO phan tu nao dat cap > 0')
capman = defaultdict(Counter)
for r in rows:
    if r['loai'].startswith(('1.', '6.', '12.')):
        capman[int(r['man'])][r['cap']] += 1
print('   cap theo man (nut + o nhap):', {m: dict(c) for m, c in sorted(capman.items())})

xn = [r for r in rows if r['xac_nhan']]
print('== CO MAN XAC NHAN (ConfirmScreenID): %d phan tu' % len(xn))
for r in xn[:20]:
    print('   man %s %s ghi %s -> xac nhan man %s | %s' % (r['man'], r['loai'], r['ghi'] or r['toi_man'], r['xac_nhan'], r['chu'][:50]))
mac = [r for r in rows if r['macro']]
print('== PHAN TU CO MACRO: %d' % len(mac))
for r in mac:
    if not (r['ghi'].startswith('W402') or r['ghi'].startswith('$M')):
        print('   man %-2s idx %-3s %s ghi %-8s %s | %s' % (r['man'], r['idx'], r['loai'], r['ghi'] or ('->' + r['toi_man']), r['macro'], r['chu'][:46]))
nav = defaultdict(set)
for r in rows:
    if r['toi_man']:
        nav[int(r['man'])].add(int(r['toi_man']))
print('== DIEU HUONG (man -> cac man dich):', {m: sorted(v) for m, v in sorted(nav.items())})
