# -*- coding: utf-8 -*-
"""AP0 - xem khoa cua phan tu mau.   python xem_mau.py <file.dpa> <man> <idx> [--state] [--loc regex]
   hoac: python xem_mau.py <file.dpa> --loai 4.1,4.2      -> liet ke moi phan tu loai do (man, idx, kich thuoc, dia chi, chu)
   Chi doc."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W

f = sys.argv[1]
head, ini = W.decode(f)
if '--loai' in sys.argv:
    loai = set(sys.argv[sys.argv.index('--loai') + 1].split(','))
    for sid in W.screen_ids(ini):
        for idx, (el, sts) in enumerate(W.elements_of(ini, sid)):
            kv = W.block_kv(el)
            t = '%s.%s' % (kv.get('Type'), kv.get('SubType'))
            if t in loai:
                chu = ''
                if sts:
                    try:
                        chu = W.getstr(sts[0], 'wTextLen0').strip()[:30]
                    except Exception:      # noqa: BLE001
                        chu = ''
                print('man %-3s idx %-3s %-5s x%-4s y%-4s %sx%s doc %s ghi %s so-state %d | %s' % (
                    sid, idx, t, kv.get('X'), kv.get('Y'), kv.get('Width'), kv.get('Height'),
                    str(kv.get('ReadVar', ''))[:24], str(kv.get('WriteVar', ''))[:24], len(sts), chu))
    sys.exit(0)
sid, idx = sys.argv[2], int(sys.argv[3])
el, sts = W.elements_of(ini, sid)[idx]
loc = re.compile(sys.argv[sys.argv.index('--loc') + 1]) if '--loc' in sys.argv else None
kv = W.block_kv(el)
print('== PHAN TU man %s idx %s: %d khoa' % (sid, idx, len(kv)))
dong = []
for k, v in kv.items():
    if loc and not loc.search(k):
        continue
    dong.append('%s=%s' % (k, str(v)[:40]))
print(' | '.join(dong))
if '--state' in sys.argv:
    for n, st in enumerate(sts[:3]):
        sk = W.block_kv(st)
        print('== STATE %d: %d khoa' % (n, len(sk)))
        print(' | '.join('%s=%s' % (k, str(v)[:30]) for k, v in sk.items() if not loc or loc.search(k)))
