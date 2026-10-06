# -*- coding: utf-8 -*-
"""Ghi nhat ky thi cong (chi THEM dong). Doc hang doi script/nk_hang-doi.txt (UTF-8), moi dong:
     TC¦Goi.Buoc¦Viec¦Lenh/script¦Vao¦Ra¦Ket qua¦Bang chung      -> bang "Thi cong"
     PH¦PH-xx¦Goi.Buoc¦Mo ta¦Muc¦Loai loi¦Bang chung¦Xu ly        -> bang "Danh sach phat hien"
     DN¦DNTD-xx¦Noi dung¦Ly do¦Phuong an¦Quyet dinh               -> bang "De nghi thay doi"
   Ghi xong thi xoa hang doi."""
import os, sys, datetime

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NK = os.path.join(HS, 'NHAT-KY.md')
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
DAU = {'TC': '## Thi công — chưa bắt đầu', 'PH': '## Danh sách phát hiện', 'DN': '## Đề nghị thay đổi kế hoạch'}

raw = open(NK, 'rb').read()
crlf = b'\r\n' in raw
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')
now = datetime.datetime.now().strftime('%d/%m %H:%M')
n = 0
for dong in open(HD, encoding='utf-8-sig').read().split('\n'):
    dong = dong.strip()
    if not dong:
        continue
    c = [x.strip() for x in dong.split('¦')]
    loai = c[0]
    i = next(k for k, l in enumerate(L) if l.startswith(DAU[loai]))
    j = i + 1
    cuoi = None
    while j < len(L) and not L[j].startswith('## '):
        if L[j].startswith('|'):
            cuoi = j
        j += 1
    if loai == 'TC':
        hang = '| %s | %s |' % (now, ' | '.join(c[1:8]))
    elif loai == 'PH':
        hang = '| %s |' % ' | '.join(c[1:8])
    else:
        hang = '| %s | %s | %s |' % (c[1], now[:5], ' | '.join(c[2:6]))
    L.insert(cuoi + 1, hang)
    n += 1
t = '\n'.join(L)
if crlf:
    t = t.replace('\n', '\r\n')
open(NK, 'wb').write(t.encode('utf-8'))
open(HD, 'w', encoding='utf-8').write('')
print('nhat ky: +%d dong (%s)' % (n, now))
