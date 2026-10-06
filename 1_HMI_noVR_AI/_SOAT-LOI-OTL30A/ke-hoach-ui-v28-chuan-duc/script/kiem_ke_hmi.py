# -*- coding: utf-8 -*-
"""AP0b — kiem ke MOI phan tu co dia chi / hanh dong cua mot file .dpa.
   python kiem_ke_hmi.py <file.dpa> <thu muc ra> [--khoa]
   Ra: phan-tu.csv (moi phan tu co doc/ghi/khoa/an hien/chuyen man/macro), man.csv, tom-tat in ra man hinh.
   --khoa: chi in tap khoa theo loai phan tu (de biet ten khoa)."""
import csv, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W
import dpa_parser as P

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
head, ini = W.decode(SRC)
data = P.load(SRC)
ten_man = {str(s.get('id')): s for s in P.screens(data)}

NONE = ('', 'None', None)


def a(v):
    return '' if v in NONE else str(v).replace('{Link2}1@', '')


if '--khoa' in sys.argv:
    theo = {}
    for sid in W.screen_ids(ini):
        for el, sts in W.elements_of(ini, sid):
            kv = W.block_kv(el)
            t = '%s.%s' % (kv.get('Type'), kv.get('SubType'))
            d = theo.setdefault(t, {'n': 0, 'el': set(), 'st': set()})
            d['n'] += 1
            d['el'] |= set(kv)
            if sts:
                d['st'] |= set(W.block_kv(sts[0]))
    for t in sorted(theo, key=lambda x: [int(p) if p.isdigit() else 0 for p in x.split('.')]):
        d = theo[t]
        loc = sorted(k for k in d['el'] if re.search(r'Var|Macro|Min|Max|Level|InterLock|Screen|Confirm|IntNum|DotNum|Gain|Fmt|Value|Hold|Press|Limit|Step|Action', k)
                     and not re.search(r'\d+$', k))          # bo cac khoa danh so theo kenh (9.x co hang tram)
        print('%-6s x%-4d %s' % (t, d['n'], ' '.join(loc)[:400]))
    sys.exit(0)

rows = []
for sid in W.screen_ids(ini):
    for idx, (el, sts) in enumerate(W.elements_of(ini, sid)):
        kv = W.block_kv(el)
        t = '%s.%s' % (kv.get('Type'), kv.get('SubType'))
        rd, wr = a(kv.get('ReadVar')), a(kv.get('WriteVar'))
        il, vis = a(kv.get('InterLockVar')), a(kv.get('VisibleVar'))
        goto = a(kv.get('GoToScreenID'))
        mac = {k: kv[k] for k in kv if k.endswith('MacroLen') and str(kv[k]).isdigit() and int(kv[k]) > 0}
        if not (rd or wr or il or vis or goto or mac or t.startswith(('9.', '11.', '12.'))):
            continue
        st0 = W.block_kv(sts[0]) if sts else {}
        chu = []
        for k, st in enumerate(sts[:6]):
            en, vi = W.getstr(st, 'wTextLen0'), W.getstr(st, 'wTextLen1')
            if en or vi:
                chu.append('[%d] %s | %s' % (k, en.replace('\n', ' / '), vi.replace('\n', ' / ')))
        rows.append({
            'man': sid, 'ten_man': (ten_man.get(str(sid)) or {}).get('name', ''), 'idx': idx, 'loai': t,
            'x': kv.get('X'), 'y': kv.get('Y'), 'w': kv.get('Width'), 'h': kv.get('Height'),
            'doc': rd, 'ghi': wr, 'khoa': il, 'khoa_muc': kv.get('InterLockLevel', '') if il else '',
            'an_hien': vis, 'toi_man': goto, 'cap': kv.get('Level', ''),
            'min': kv.get('MinValue', ''), 'max': kv.get('MaxValue', ''),
            'buoc': kv.get('StepValue', ''), 'gioi_han': kv.get('LimitValue', ''),
            'so_nguyen': kv.get('IntNum', ''), 'so_le': kv.get('DotNum', ''), 'gain': kv.get('GainValue', ''),
            'dinh_dang': kv.get('MemFmt', ''), 'do_dai': kv.get('MemLen', ''),
            'macro': ';'.join('%s=%s' % (k, v) for k, v in mac.items()),
            'xac_nhan': kv.get('ConfirmScreenID', '') if str(kv.get('ConfirmScreenID', '0')) not in ('0', '') else '', 'so_state': len(sts),
            'mo_ta': (kv.get('wDescTextLen0') or '').strip(),
            'chu': ' || '.join(chu), 'part_id': kv.get('nPartsID', ''),
        })

cols = list(rows[0].keys())
with open(os.path.join(OUT, 'phan-tu.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

# tom tat
theo_man = {}
for r in rows:
    d = theo_man.setdefault(r['man'], {'n': 0, 'ghi': 0, 'nhap': 0, 'nut_man': 0})
    d['n'] += 1
    if r['ghi'] and r['loai'].startswith('1.'):
        d['ghi'] += 1
    if r['loai'].startswith('6.'):
        d['nhap'] += 1
    if r['toi_man']:
        d['nut_man'] += 1
print('phan tu co dia chi/hanh dong: %d tren %d man' % (len(rows), len(theo_man)))
print('man | ten | phan tu | nut lenh (1.x co ghi) | o nhap (6.x) | nut chuyen man')
for sid in sorted(theo_man, key=lambda s: int(s)):
    d = theo_man[sid]
    print('%3s | %-22s | %3d | %3d | %3d | %3d' % (sid, ((ten_man.get(str(sid)) or {}).get('name') or '')[:22], d['n'], d['ghi'], d['nhap'], d['nut_man']))
ghi = sorted(set(r['ghi'] for r in rows if r['ghi']), key=lambda s: (s[0], int(re.sub(r'\D', '', s) or 0)))
doc = sorted(set(r['doc'] for r in rows if r['doc']), key=lambda s: (s[0], int(re.sub(r'\D', '', s) or 0)))
print('dia chi GHI khac nhau: %d ; dia chi DOC khac nhau: %d' % (len(ghi), len(doc)))
print('loai phan tu:', ' '.join('%s×%d' % (t, sum(1 for r in rows if r['loai'] == t)) for t in sorted(set(r['loai'] for r in rows), key=lambda x: [int(p) if p.isdigit() else 0 for p in x.split('.')])))
