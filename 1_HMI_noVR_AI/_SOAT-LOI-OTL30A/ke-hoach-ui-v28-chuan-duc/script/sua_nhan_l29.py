# -*- coding: utf-8 -*-
"""L29: tu dien nhan (thiet-ke/nhan-chuc-nang.json) — START W40151 them hai ly do khoa (DNTD-29). Chay lai duoc."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
raw = open(P, 'rb').read()
d = json.loads(raw.decode('utf-8-sig'))
ds = d['nhan']['{Link2}1@W40151']
for t in ('No profile loaded', 'Chưa nạp hồ sơ', 'Drop door open', 'Cửa xả đang mở'):
    if t not in ds:
        ds.append(t)
d['ghi_chu_L29'] = ('DNTD-29 (L29, 05/10/2026): ly do khoa START o dong duoi nut (cho dong hau qua, trong khi ranh) — "Chưa nạp hồ sơ" / "No profile loaded" (B15), '
                    '"Cửa xả đang mở" / "Drop door open" (B16); chu theo NGU-NGHIA muc B3 (ly do khoa).')
txt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
if b'\r\n' in raw:
    txt = txt.replace('\n', '\r\n')
open(P, 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + txt.encode('utf-8'))
print('ok', P)
