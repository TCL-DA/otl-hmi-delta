# -*- coding: utf-8 -*-
"""08/10/2026 — chẩn đoán R0: chạm nút Khoá web không đổi $627. Bản chẩn đoán = T-R0 + dòng TCP 5 đọc thẳng $M1020 (thanh ghi
3021) — CHỈ ĐỂ ĐO, không phát hành. Chạm nút Khoá web ở 3 điểm, chụp ngay; đọc $M1020 và $627 sau mỗi lần."""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

RA = HERE + '/kiem-H/r0b'
BAN = HERE + '/nap/T-R0b.dpa'


def dung():
    import ui_kit_v28 as K
    from ui_kit_v28 import W
    kit = K.Kit28(src=HERE + '/nap/T-R0.dpa', kiem_nguon=False)
    kit.flush()
    a, b = W._sec(kit.ini, 'Modbus_TCP_Server')
    sec = kit.ini[a:b]
    for khoa, v in (('DataMode', 4), ('StartAddr', 3021), ('Length', 1), ('MemAddr', '$M1020')):
        sec = W.setk(sec, khoa + '005', v)
    kit.ini = kit.ini[:a] + sec + kit.ini[b:]
    return kit.save(BAN)


def main():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    o, h = dung()
    b = KB.t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = {}
    try:
        time.sleep(3.0)
        m = Mb()
        KB.man(9, 2.5)
        kq['dau'] = (m.doc(3, 3020, 1), m.doc(3, 627, 1))
        kq['ghi_tcp_3020'] = m.ghi(3020, [1])                       # ghi thẳng: ô có ghi được không, mặt nút có đổi không
        time.sleep(2.5)
        kq['sau_ghi_tcp'] = (m.doc(3, 3020, 1), m.doc(3, 627, 1))
        C.chup(RA, '1_sau_ghi_tcp_1')
        m.ghi(3020, [0])
        time.sleep(2.0)
        for i, (x, y) in enumerate(((683, 30), (683, 62), (660, 20))):
            C.cham(x, y, cho=0.3)
            C.chup(RA, '2_cham_%d' % i)
            time.sleep(2.2)
            kq['cham_%d_%d_%d' % (i, x, y)] = (m.doc(3, 3020, 1), m.doc(3, 627, 1))
        kq['w22'] = KB.w22()
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(kq, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
