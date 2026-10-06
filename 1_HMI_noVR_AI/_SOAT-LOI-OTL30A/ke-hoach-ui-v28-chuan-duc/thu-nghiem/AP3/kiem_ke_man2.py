# -*- coding: utf-8 -*-
"""AP3 bước 1 (chuẩn bị): kiểm kê phần tử màn 2 và màn 3 của v26 — loại, hộp, địa chỉ, chữ, khoá, macro — và mục cho phép
   liên quan (đổi / xoá / thêm). Ra kiem-ke_man2-3.json + in bảng gọn. Chỉ đọc."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
SC = 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'
sys.path.insert(0, SC)
import ui_kit_v28 as K  # noqa: E402
import ui_guard2 as G  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ds = json.load(open(G.DS_CHO_PHEP, encoding='utf-8'))
doi, xoa, xoa_man = G._cho_phep(ds)
h, ini = W.decode(K.SRC)
ra = {}
for sid in ('2', '3'):
    hang = []
    for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
        el = bytes(el)
        sts = [bytes(x) for x in sts]
        pid = W.getk(el, 'nPartsID')
        key = '%s:%s' % (sid, pid)
        x, y, w, hh = (int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))
        chu = sorted({(W.getstr(s, 'wTextLen0') or '').replace('\r\n', '/') for s in sts} - {''})[:3]
        mac = [k for k in ('BeforeExecMacroLen', 'AfterExecMacroLen') if (W.getk(el, k) or '0') not in ('0', '')]
        muc = [m['ma'] for m in doi.get(key, [])] + ([xoa[key]['ma']] if key in xoa else [])
        hang.append({'n': n, 'pt': key, 'loai': W.getk(el, 'Type') + '.' + W.getk(el, 'SubType'), 'hop': [x, y, w, hh],
                     'ghi': W.getk(el, 'WriteVar'), 'doc': W.getk(el, 'ReadVar'), 'den_man': W.getk(el, 'GoToScreenID'),
                     'khoa': W.getk(el, 'InterLockVar'), 'hien': W.getk(el, 'VisibleVar'), 'macro': mac, 'chu': chu, 'so_state': len(sts),
                     'muc_cho_phep': muc})
    ra[sid] = hang
json.dump(ra, open(os.path.join(HERE, 'kiem-ke_man2-3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for sid, hang in ra.items():
    print('==== màn %s: %d phần tử' % (sid, len(hang)))
    for r in hang:
        tac = ' '.join(x for x in (('ghi=' + r['ghi']) if r['ghi'] else '', ('->' + r['den_man']) if r['den_man'] not in ('', '0') else '',
                                    ('doc=' + r['doc']) if r['doc'] else '', ('khoa=' + r['khoa']) if r['khoa'] not in ('', 'None') else '',
                                    ('hien=' + r['hien']) if r['hien'] not in ('', 'None') else '', ('macro=' + ','.join(r['macro'])) if r['macro'] else '') if x)
        print('%3d %-7s %-5s %-18s %-46s %-34s %s' % (r['n'], r['pt'], r['loai'], r['hop'], tac[:46], '|'.join(r['chu'])[:34], ','.join(r['muc_cho_phep'])))
