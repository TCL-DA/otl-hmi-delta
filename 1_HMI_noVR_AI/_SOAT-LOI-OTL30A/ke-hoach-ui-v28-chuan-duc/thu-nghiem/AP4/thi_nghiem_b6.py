# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B6 = AP4G bỏ khoá liên động {Link2}1@B6.

Panel thật: Mixer (W40004) / Cooling fan (W40005) khoá theo coil board B6 -> chạm không ăn, trong khi Afterburner (không khoá)
ăn bình thường. Firmware hiện ép B6 = 0 mỗi vòng và không chỗ nào đặt 1 -> khoá này không có tác dụng bảo vệ, chỉ chặn nút.
Bản thử chỉ để chủ máy điều khiển board IO (relay 1 drum/fan, relay 2 mixer); KHÔNG phải bản phát hành.

    python thi_nghiem_b6.py      # -> nap/T-B6_nap.dpa
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1006-v28-AP4G.dpa'
OUT = HERE + '/nap/T-B6_nap.dpa'
KHOA = '{Link2}1@B6'


def main():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    doi = []
    for sid in [str(s) for s in W.screen_ids(k.ini)]:
        items, co = [], False
        for el, sts in W.elements_of(k.ini, sid):
            el = bytes(el)
            if W.getk(el, 'InterLockVar') == KHOA:
                doi.append((sid, W.getk(el, 'WriteVar'), W.getk(el, 'X'), W.getk(el, 'Y')))
                el = W.setk(el, 'InterLockVar', 'None')
                co = True
            items.append((el, [bytes(s) for s in sts]))
        if co:
            k.ini = W._rebuild_screen(k.ini, sid, items)
    for d in doi:
        print('  màn %s  ghi %-18s  x=%s y=%s  -> bỏ khoá B6' % d)
    o, h = k.save(OUT)
    print('%d khoá B6 đã bỏ -> %s %s' % (len(doi), os.path.basename(o), h))


if __name__ == '__main__':
    main()
