# -*- coding: utf-8 -*-
"""Kiem lai ca P7: file pha co THAT hai phan tu nPartsID 126 khong, va lop kiem cua cong cu ghi (validate) co bat khong."""
import os, sys, runpy
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x']
ns = {'__file__': os.path.join(HERE, 'pha_bo_gac.py')}
src = open(os.path.join(HERE, 'pha_bo_gac.py'), encoding='utf-8').read().split("h0, ini0 = W.decode(K.SRC)")[0]
exec(compile(src, 'pha', 'exec'), ns)
W, K, G = ns['W'], ns['K'], ns['G']
full = open(os.path.join(HERE, 'pha_bo_gac.py'), encoding='utf-8').read()
p7_src = 'def p7(ini):' + full.split('def p7(ini):')[1].split("\n\n\nca('P7")[0]
exec(compile(p7_src, 'p7', 'exec'), ns)
h, ini = W.decode(K.SRC)
ini2 = ns['p7'](ini)
ds = [(n, W.getk(bytes(e), 'WriteVar')) for n, (e, _s) in enumerate(W.elements_of(ini2, '2')) if W.getk(bytes(e), 'nPartsID') == '126']
print('phần tử nPartsID=126 trên màn 2 của bản phá (thứ tự, WriteVar):', ds, '| tổng phần tử màn 2:', len(W.elements_of(ini, '2')), '->', len(W.elements_of(ini2, '2')))
p = os.path.join(HERE, '_p7.dpa')
open(p, 'wb').write(W.encode(h, ini2))
A, _ = G.chup(K.SRC)
B, _ = G.chup(p)
print('vân tay: số phần tử nguồn', len(A['el']), '· bản phá', len(B['el']), '(file có thêm 1 phần tử nhưng vân tay không thấy)')
for ten in ('validate', 'dpa_validate', 'check', 'self_check'):
    f = getattr(W, ten, None)
    if f:
        try:
            print('W.%s:' % ten, str(f(ini2) if ten != 'dpa_validate' else f(p))[:300])
        except Exception as e:      # noqa: BLE001
            print('W.%s từ chối: %s' % (ten, str(e)[:300]))
try:
    k = K.Kit28()
    k.ini = ini2
    k.save(os.path.join(HERE, '_p7b.dpa'))
    print('Kit.save: CHO QUA')
except Exception as e:      # noqa: BLE001
    print('Kit.save từ chối: %s' % str(e)[:300])
for f in ('_p7.dpa', '_p7b.dpa', '_p7b.dpa.v28.json'):
    if os.path.exists(os.path.join(HERE, f)):
        os.remove(os.path.join(HERE, f))
