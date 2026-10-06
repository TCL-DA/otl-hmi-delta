# -*- coding: utf-8 -*-
"""AP0b §2 — tu dien so lieu: MOI o so (5.x hien thi, 6.x nhap) cua mot file .dpa.
   python tu_dien_so_lieu.py <file.dpa> <thu muc kiem-ke> [include firmware]
   Ra: tu-dien-so-lieu.csv  (dia chi, ten firmware, thang hien thi, khoang nhap, he so firmware, nhan gan nhat, man)
   Nhan "gan nhat" suy theo vi tri (ben trai cung hang, neu khong co thi ngay phia tren) -> muc bang chung E1."""
import csv, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W

SRC, KK = sys.argv[1], sys.argv[2]
INC = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 'F:/Project/100_OTL_06ALS - CMS - Cacao/include'
head, ini = W.decode(SRC)


def a(v):
    return '' if v in ('', 'None', None) else str(v).replace('{Link2}1@', '')


def iv(v, d=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d


# --- firmware: ten + he so _CV
src = open(os.path.join(INC, 'Define.h'), encoding='utf-8', errors='replace').read().split('\n')
val = {}
for i, l in enumerate(src, 1):
    m = re.match(r'\s*#define\s+(\w+)\s+(\d+)\s*(?://\s*(.*))?$', l)
    if m:
        val[m.group(1)] = (int(m.group(2)), (m.group(3) or '').strip(), i)
ten = {}
for i, l in enumerate(src, 1):
    m = re.match(r'\s*#define\s+(\w+)\s+(dAddress|iMemHMI|cAddress)\[(\w+)\]', l)
    if m and not m.group(1).endswith('_CP') and m.group(3) in val:
        vung = {'dAddress': 'W', 'iMemHMI': 'M', 'cAddress': 'B'}[m.group(2)]
        so, ct, _ = val[m.group(3)]
        ten.setdefault((vung, so), []).append((m.group(1), ct, i))
mm = open(os.path.join(INC, 'Modbus_Master.h'), encoding='utf-8', errors='replace').read()
heso = {}
for m in re.finditer(r'(\w+)_R_CV\s*=\s*(\w+)_R\s*(\*\s*10)?\s*;', mm):
    if m.group(1) == m.group(2):
        heso[m.group(1) + '_R'] = '×10' if m.group(3) else '×1'


def phan(addr):
    m = re.match(r'^W4(\d{4})$', addr)
    if m:
        return 'W', int(m.group(1))
    m = re.match(r'^\$M(\d+)', addr)
    if m:
        return 'M', int(m.group(1))
    m = re.match(r'^B(\d+)$', addr)
    if m:
        return 'B', int(m.group(1))
    return '?', addr


rows = []
for sid in W.screen_ids(ini):
    items = W.elements_of(ini, sid)
    texts = []
    for el, sts in items:
        kv = W.block_kv(el)
        if kv.get('Type') == '10' and kv.get('SubType') == '6' and sts:
            en, vi = W.getstr(sts[0], 'wTextLen0').strip(), W.getstr(sts[0], 'wTextLen1').strip()
            if en or vi:
                texts.append((iv(kv.get('X')), iv(kv.get('Y')), iv(kv.get('Width')), iv(kv.get('Height')), en.replace('\n', ' '), vi.replace('\n', ' ')))
    for idx, (el, sts) in enumerate(items):
        kv = W.block_kv(el)
        t = '%s.%s' % (kv.get('Type'), kv.get('SubType'))
        if t not in ('5.1', '5.2', '6.1', '6.2', '3.1'):
            continue
        rd, wr = a(kv.get('ReadVar')), a(kv.get('WriteVar'))
        addr = wr or rd
        if not addr:
            continue
        x, y, w, h = iv(kv.get('X')), iv(kv.get('Y')), iv(kv.get('Width')), iv(kv.get('Height'))
        cy = y + h / 2
        trai = [(x - (tx + tw), en, vi) for tx, ty, tw, th, en, vi in texts if abs((ty + th / 2) - cy) <= max(h, th) / 2 and tx + tw <= x + 6 and x - (tx + tw) < 400]
        tren = [(y - (ty + th), en, vi) for tx, ty, tw, th, en, vi in texts if ty + th <= y + 6 and y - (ty + th) < 60 and tx < x + w and tx + tw > x]
        nhan = min(trai, default=None) or min(tren, default=None)
        dv = [(tx - (x + w), en) for tx, ty, tw, th, en, vi in texts if abs((ty + th / 2) - cy) <= max(h, th) / 2 and 0 <= tx - (x + w) < 60 and len(en) <= 6]
        vung, so = phan(addr)
        tn = ten.get((vung, so), [])
        dot, gain = iv(kv.get('DotNum')), kv.get('GainValue', '')
        rows.append({
            'man': sid, 'idx': idx, 'loai': t, 'dia_chi': addr, 'vai': 'nhap' if t.startswith('6.') else 'hien',
            'ten_fw': ' / '.join(n for n, _, _ in tn), 'chu_thich_fw': ' / '.join(c for _, c, _ in tn if c),
            'so_nguyen': kv.get('IntNum', ''), 'so_le': dot, 'gain': gain, 'offset': kv.get('OffsetValue', ''),
            'min_tho': kv.get('MinValue', ''), 'max_tho': kv.get('MaxValue', ''),
            'fw_he_so_CV': ' '.join(heso.get(n, '') for n, _, _ in tn).strip(),
            'khoa': a(kv.get('InterLockVar')), 'an_hien': a(kv.get('VisibleVar')), 'cap': kv.get('Level', ''),
            'nhan_EN_gan_nhat': nhan[1] if nhan else '', 'nhan_VI_gan_nhat': nhan[2] if nhan else '',
            'don_vi_canh': min(dv)[1] if dv else '', 'x': x, 'y': y, 'w': w, 'h': h,
        })

with open(os.path.join(KK, 'tu-dien-so-lieu.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    wri = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wri.writeheader()
    wri.writerows(rows)

nhap = [r for r in rows if r['vai'] == 'nhap']
dc_nhap = sorted(set(r['dia_chi'] for r in nhap))
print('o so: %d (nhap %d, hien %d) | dia chi nhap khac nhau: %d' % (len(rows), len(nhap), len(rows) - len(nhap), len(dc_nhap)))
print('o nhap KHONG co khoang min/max (ca hai = 0 hoac trong): %d' % sum(1 for r in nhap if r['loai'] == '6.1' and str(r['min_tho']) in ('', '0') and str(r['max_tho']) in ('', '0')))
print('o nhap khong tim ra nhan gan nhat: %d' % sum(1 for r in nhap if not r['nhan_EN_gan_nhat']))
print('o nhap $M khong co ten firmware: %s' % sorted(set(r['dia_chi'] for r in nhap if not r['ten_fw']))[:40])
if '--in' in sys.argv:
    seen = set()
    for r in sorted(nhap, key=lambda r: (r['dia_chi'][0:2], iv(re.sub(r'\D', '', r['dia_chi'])))):
        k = (r['dia_chi'], r['man'])
        if k in seen or r['loai'] != '6.1':
            continue
        seen.add(k)
        print('%-8s man %-2s %-20s %s.%s g%s [%s..%s] CV%s | %s | %s' % (r['dia_chi'], r['man'], r['ten_fw'][:20], r['so_nguyen'], r['so_le'], r['gain'], r['min_tho'], r['max_tho'],
                                                                   r['fw_he_so_CV'] or '-', r['nhan_EN_gan_nhat'][:34], r['don_vi_canh']))
