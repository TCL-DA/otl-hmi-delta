# -*- coding: utf-8 -*-
"""L33: tu dien nhan (thiet-ke/nhan-chuc-nang.json) cho AP4 dot A — nhan cua nut theo bang chu da duyet (DNTD-44, DNTD-46). Chay lai duoc."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
raw = open(P, 'rb').read()
d = json.loads(raw.decode('utf-8-sig'))
BT = ['On', 'Off', 'Bật', 'Tắt']
THEM = {
    'GoTo:2': ['Operate', 'Vận hành'],
    'GoTo:5': ['Back', 'Next', 'Trước', 'Sau', 'Settings', 'Thông số'],
    'GoTo:24': ['Back', 'Next', 'Trước', 'Sau'],
    'GoTo:25': ['Back', 'Next', 'Trước', 'Sau'],
    'GoTo:9': ['System', 'Hệ thống'],
    'GoTo:30': ['Scale', 'Cân'],
    'GoTo:15': ['Lock', 'Khoá'],
    'GoTo:10': ['View past batches', 'Xem đồ thị mẻ cũ'],
    '$M37': BT, '$M29': BT, '$M47': BT, '$M53': BT,
    '{Link2}1@W40032': ['Start tuning', 'Stop tuning', 'Bắt đầu dò', 'Dừng dò'],
}
for k_, ds in THEM.items():
    cu = d['nhan'].setdefault(k_, [])
    for t in ds:
        if t not in cu:
            cu.append(t)
d['ghi_chu_L33'] = ('AP4 dot A (L33, 06/10/2026): nhan nut theo bang chu DNTD-44 (bao-cao/AP4_thiet-ke-bo-sung_dot-A.md muc 3) va hang tieu de '
                    'DNTD-46 (Van hanh -> 2, He thong -> 9, Truoc / Sau, Thong so -> 5, Can -> 30, Khoa -> 15); cong tac Bat / Tat (DNTD-41)')
txt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
if b'\r\n' in raw:
    txt = txt.replace('\n', '\r\n')
open(P, 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + txt.encode('utf-8'))
print('ok', P)
