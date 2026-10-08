# -*- coding: utf-8 -*-
"""08/10/2026 — R0: tìm ô $M giữ được giá trị cho Khoá web ($M1020 bị ghi đè về 0 — nghi vùng công thức tăng cường $M100..).
Bản đo = T-R0 + dòng TCP 5..12, mỗi dòng 1 word ứng viên (thanh ghi 4001..4008). Ghi 1, chờ, đọc lại; tắt / bật HMIApp, đọc lại
(giữ khi mất điện). CHỈ ĐỂ ĐO, không phát hành."""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

RA = HERE + '/kiem-H/r0c'
BAN = HERE + '/nap/T-R0c.dpa'
UNG_VIEN = ['$M70', '$M90', '$M99', '$M1020', '$M1500', '$M2000', '$M3000', '$M4000']


def dung():
    import ui_kit_v28 as K
    from ui_kit_v28 import W
    kit = K.Kit28(src=HERE + '/nap/T-R0.dpa', kiem_nguon=False)
    kit.flush()
    a, b = W._sec(kit.ini, 'Modbus_TCP_Server')
    sec = kit.ini[a:b]
    for i, o in enumerate(UNG_VIEN):
        s = '%03d' % (5 + i)
        for khoa, v in (('DataMode', 4), ('StartAddr', 4001 + i), ('Length', 1), ('MemAddr', o)):
            sec = W.setk(sec, khoa + s, v)
    kit.ini = kit.ini[:a] + sec + kit.ini[b:]
    return kit.save(BAN)


def doc_het(m):
    return {o: m.doc(3, 4000 + i, 1) for i, o in enumerate(UNG_VIEN)}


def main():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    o, h = dung()
    b = KB.t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    C.STATE = T3.STATE
    kq = {}
    C.bat(b['build'])
    try:
        time.sleep(3.0)
        m = Mb()
        kq['dau'] = doc_het(m)
        kq['ghi'] = {o: m.ghi(4000 + i, [1]) for i, o in enumerate(UNG_VIEN)}
        time.sleep(0.3)
        kq['ngay_sau'] = doc_het(m)
        time.sleep(3.0)
        kq['sau_3s'] = doc_het(m)
        m.s.close()
    finally:
        C.tat()
    time.sleep(2)
    C.bat(b['build'])
    try:
        time.sleep(4.0)
        kq['sau_bat_lai'] = doc_het(Mb())
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(kq, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
