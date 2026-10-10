# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B3 = T-B2 + tắt dải "Locked by controller".

Chủ máy chốt không khoá nút (T-B6). Dải "Locked by controller" (đèn đọc coil {Link2}1@B6) vẫn hiện trong mẻ trên panel
thật dù firmware luôn ép B6 = 0 -> chỉ gây hiểu nhầm. Đèn đổi sang bit nội bộ $943.0 (không ai ghi, luôn 0) -> dải không
bao giờ hiện; giữ nguyên phần tử để không xáo nPartsID.

    python thi_nghiem_b3.py      # -> nap/T-B3_nap.dpa
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = HERE + '/nap/T-B2_nap.dpa'
OUT = HERE + '/nap/T-B3_nap.dpa'
CU, MOI = '{Link2}1@B6', '$943.0'


def main():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    doi = []
    for sid in [str(s) for s in W.screen_ids(k.ini)]:
        items, co = [], False
        for el, sts in W.elements_of(k.ini, sid):
            el = bytes(el)
            for key in ('ReadVar', 'VisibleVar', 'InterLockVar'):
                if W.getk(el, key) == CU:
                    el = W.setk(el, key, MOI)
                    doi.append((sid, key, W.getk(el, 'X'), W.getk(el, 'Y')))
                    co = True
            items.append((el, [bytes(s) for s in sts]))
        if co:
            k.ini = W._rebuild_screen(k.ini, sid, items)
    for d in doi:
        print('  màn %s %s x=%s y=%s -> $943.0' % d)
    if k.ini.count(CU.encode()):
        print('  CÒN %d chỗ khác dùng B6 (macro / cảnh báo) — không đổi' % k.ini.count(CU.encode()))
    o, h = k.save(OUT)
    print('%d chỗ đọc B6 -> %s %s' % (len(doi), os.path.basename(o), h))


if __name__ == '__main__':
    main()
