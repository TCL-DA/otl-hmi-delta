# -*- coding: utf-8 -*-
"""AP0b — ghep dia chi HMI <-> ten firmware (Define.h) <-> cho firmware dung (file:dong).
   python bang_lenh.py <thu muc kiem-ke> [include firmware] [--in nut|nhap|doc]
   Ra: dia-chi.csv (moi dia chi HMI dung: vung, so, ten firmware, chu thich, man, loai phan tu, chu, khoa, cho dung)."""
import csv, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
KK = sys.argv[1]
INC = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'F:/Project/100_OTL_06ALS - CMS - Cacao/include'
rows = list(csv.DictReader(open(os.path.join(KK, 'phan-tu.csv'), encoding='utf-8-sig')))

# --- Define.h: ten theo vung nho
src = open(os.path.join(INC, 'Define.h'), encoding='utf-8', errors='replace').read().split('\n')
val = {}       # NAME_W -> (so, chu thich, dong)
for i, l in enumerate(src, 1):
    m = re.match(r'\s*#define\s+(\w+)\s+(\d+)\s*(?://\s*(.*))?$', l)
    if m:
        val[m.group(1)] = (int(m.group(2)), (m.group(3) or '').strip(), i)
ten = {}       # ('W'|'M'|'B', so) -> [(ten _R, ten _W, chu thich, dong)]
for i, l in enumerate(src, 1):
    m = re.match(r'\s*#define\s+(\w+)\s+(dAddress|iMemHMI|cAddress)\[(\w+)\]', l)
    if m and not m.group(1).endswith('_CP') and m.group(3) in val:
        vung = {'dAddress': 'W', 'iMemHMI': 'M', 'cAddress': 'B'}[m.group(2)]
        so, ct, _ = val[m.group(3)]
        ten.setdefault((vung, so), []).append((m.group(1), m.group(3), ct, i))
# coil chi co _W (firmware ghi), khong co _R
for n, (so, ct, i) in val.items():
    if re.search(r'(COIL|LOCK)\w*_W$', n) and ('B', so) not in ten:
        ten.setdefault(('B', so), []).append(('', n, ct, i))

# --- cho firmware dung tung ten
files = {}
for fn in sorted(os.listdir(INC)):
    if fn.endswith('.h') and fn not in ('Define.h', 'Define v3.5.h'):
        files[fn] = open(os.path.join(INC, fn), encoding='utf-8', errors='replace').read().split('\n')
main = os.path.join(INC, '..', 'src', 'main.cpp')
if os.path.exists(main):
    files['main.cpp'] = open(main, encoding='utf-8', errors='replace').read().split('\n')


def cho_dung(names, toi_da=8):
    out = []
    pats = [re.compile(r'\b%s\b' % re.escape(n)) for n in names if n]
    for fn, ls in files.items():
        for i, l in enumerate(ls, 1):
            s = l.strip()
            if s.startswith('//'):
                continue
            if any(p.search(l) for p in pats):
                out.append('%s:%d' % (fn, i))
    return out[:toi_da], len(out)


def phan(addr):
    m = re.match(r'^W4(\d{4})$', addr)
    if m:
        return 'W', int(m.group(1))
    m = re.match(r'^\$M(\d+)(?:\.(\d+))?$', addr)
    if m:
        return 'M', int(m.group(1))
    m = re.match(r'^B(\d+)$', addr)
    if m:
        return 'B', int(m.group(1))
    return '?', addr


theo = {}
for r in rows:
    for vai, a in (('ghi', r['ghi']), ('doc', r['doc']), ('khoa', r['khoa']), ('an_hien', r['an_hien'])):
        if not a:
            continue
        d = theo.setdefault(a, {'vai': set(), 'man': set(), 'loai': set(), 'chu': [], 'khoa': set(), 'xn': set(), 'macro': 0, 'minmax': set(), 'nut': 0, 'nhap': 0})
        d['vai'].add(vai)
        d['man'].add(int(r['man']))
        d['loai'].add(r['loai'])
        if vai == 'ghi':
            if r['loai'].startswith('1.'):
                d['nut'] += 1
            if r['loai'].startswith('6.'):
                d['nhap'] += 1
            if r['chu'] and r['chu'] not in d['chu']:
                d['chu'].append(r['chu'])
            if r['khoa']:
                d['khoa'].add('%s=%s' % (r['khoa'], r['khoa_muc']))
            if r['xac_nhan']:
                d['xn'].add(r['xac_nhan'])
            if r['macro']:
                d['macro'] += 1
            if r['min'] or r['max']:
                d['minmax'].add('%s..%s' % (r['min'], r['max']))

out = []
for a, d in theo.items():
    vung, so = phan(a)
    tn = ten.get((vung, so), [])
    names = [x for t in tn for x in (t[0], t[1]) if x]
    refs, n = cho_dung(names) if names else ([], 0)
    out.append({
        'dia_chi': a, 'vung': vung, 'so': so, 'ten_fw': ' / '.join(t[0] or t[1] for t in tn), 'chu_thich_fw': ' / '.join(t[2] for t in tn if t[2]),
        'define_dong': ','.join(str(t[3]) for t in tn), 'vai': '+'.join(sorted(d['vai'])), 'man': ' '.join(str(m) for m in sorted(d['man'])),
        'loai': ' '.join(sorted(d['loai'])), 'so_nut': d['nut'], 'so_o_nhap': d['nhap'], 'khoa': ' '.join(sorted(d['khoa'])),
        'xac_nhan_man': ' '.join(sorted(d['xn'])), 'co_macro': d['macro'], 'min_max': ' '.join(sorted(d['minmax'])),
        'chu': ' ## '.join(d['chu'][:3]), 'fw_cho_dung': ' '.join(refs), 'fw_so_cho': n,
    })
out.sort(key=lambda r: (r['vung'], r['so'] if isinstance(r['so'], int) else 0, str(r['so'])))
with open(os.path.join(KK, 'dia-chi.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

print('dia chi khac nhau: %d (W %d, $M %d, B %d, khac %d)' % (len(out), sum(r['vung'] == 'W' for r in out), sum(r['vung'] == 'M' for r in out),
                                                                 sum(r['vung'] == 'B' for r in out), sum(r['vung'] == '?' for r in out)))
print('khong co ten firmware: %d -> %s' % (sum(not r['ten_fw'] for r in out), ' '.join(r['dia_chi'] for r in out if not r['ten_fw'])[:600]))
che = [a for a in sys.argv if a.startswith('--in')]
if che:
    kieu = sys.argv[sys.argv.index(che[0]) + 1]
    for r in out:
        if kieu == 'nut' and not r['so_nut']:
            continue
        if kieu == 'nhap' and not r['so_o_nhap']:
            continue
        if kieu == 'doc' and 'ghi' in r['vai']:
            continue
        print('%-9s %-24s man[%s] %s%s%s | %s | fw %d: %s' % (
            r['dia_chi'], r['ten_fw'][:24], r['man'], ('khoa ' + r['khoa'] + ' ') if r['khoa'] else '', ('XN' + r['xac_nhan_man'] + ' ') if r['xac_nhan_man'] else '',
            ('macro×%d' % r['co_macro']) if r['co_macro'] else '', r['chu'][:90], r['fw_so_cho'], r['fw_cho_dung'][:110]))
