# -*- coding: utf-8 -*-
"""AP3 (L27): dữ kiện để sửa thư viện — khoá ẩn/hiện của phần tử B10/B11, coil đã dùng, mục cho phép liên quan. Chỉ đọc."""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_guard2 as G  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

h, ini = W.decode(K.SRC)
A, _ = G.chup(K.SRC)
print('== khoá ẩn/hiện, định dạng số của vài phần tử màn 2')
for pid in ('138', '146', '110', '19', '32', '36', '73'):
    kv = A['el'][('2', pid)]['kv']
    print(pid, {k: v for k, v in kv.items() if re.search(r'Visible|DotNum|Gain|IntNum|MemFmt|MemLen|ReadVar|ReadLink|Type|SubType|Max|Min|Scale|Div', k)})
print('== coil B đã dùng trong v26 (phần tử + macro)')
bs = sorted({int(x) for x in re.findall(rb'@B(\d+)', ini)})
print(bs)
print('== mục cho phép liên quan')
ds = json.load(open(G.DS_CHO_PHEP, encoding='utf-8'))
for nhom in ('xoa_phan_tu', 'them_phan_tu'):
    for m in ds[nhom]:
        print(nhom, json.dumps({k: v for k, v in m.items() if k != 'ly_do'}, ensure_ascii=False)[:420])
for m in ds['macro']:
    print('macro', json.dumps(m, ensure_ascii=False)[:600])
print('coil_moi', list(ds['coil_moi']))
