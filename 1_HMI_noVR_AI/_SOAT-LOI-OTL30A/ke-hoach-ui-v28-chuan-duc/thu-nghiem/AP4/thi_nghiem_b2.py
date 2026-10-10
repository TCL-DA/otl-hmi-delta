# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B2 = T-B1 + đồ thị chứa đủ mẻ 22 phút + trục Y tới 400 °C.

Đo trên panel thật: đồ thị ~42 px/phút, vùng vẽ ~656 px -> cả khung ~15,5 phút (chu kỳ History 5760 ms, ~4 px/mẫu).
Chủ máy: mẻ cà phê tới 22 phút; ET thường > 300 °C (trục cũ 0–300 cắt mất ET).
- History buffer 1: SampleCycle01 5760 -> 9000 ms  => ~24 phút / khung.
- Mọi Historical Trend đọc buffer 1: CurveMax / LineCurveMaxN 300 -> 400, MainScale 7 -> 9 (vạch 50 °C).

    python thi_nghiem_b2.py      # -> nap/T-B2_nap.dpa
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = HERE + '/nap/T-B1_nap.dpa'
OUT = HERE + '/nap/T-B2_nap.dpa'
CHU_KY_CU, CHU_KY_MOI = b'SampleCycle01=5760\r\n', b'SampleCycle01=9000\r\n'


def main():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    if k.ini.count(CHU_KY_CU) != 1:
        raise SystemExit('không thấy đúng 1 dòng %r' % CHU_KY_CU)
    k.ini = k.ini.replace(CHU_KY_CU, CHU_KY_MOI)
    doi = []
    for sid in [str(s) for s in W.screen_ids(k.ini)]:
        items, co = [], False
        for el, sts in W.elements_of(k.ini, sid):
            el = bytes(el)
            if W.getk(el, 'Type') == '9' and W.getk(el, 'ReadBuffer') == '1':
                n = 0
                for key in ['CurveMax'] + ['LineCurveMax%d' % i for i in range(1, 61)]:
                    if W.getk(el, key) == '300':
                        el = W.setk(el, key, '400')
                        n += 1
                if n == 0:                     # bảng số 9.2 cũng đọc buffer 1 — không phải đồ thị, để nguyên
                    items.append((el, [bytes(s) for s in sts]))
                    continue
                if W.getk(el, 'MainScale') == '7':
                    el = W.setk(el, 'MainScale', '9')
                doi.append((sid, W.getk(el, 'nPartsID'), n))
                co = True
            items.append((el, [bytes(s) for s in sts]))
        if co:
            k.ini = W._rebuild_screen(k.ini, sid, items)
    for d in doi:
        print('  màn %s đồ thị nPartsID=%s: %d trục 300 -> 400, MainScale 9' % d)
    o, h = k.save(OUT)
    print('History 5760 -> 9000 ms; %d đồ thị -> %s %s' % (len(doi), os.path.basename(o), h))


if __name__ == '__main__':
    main()
