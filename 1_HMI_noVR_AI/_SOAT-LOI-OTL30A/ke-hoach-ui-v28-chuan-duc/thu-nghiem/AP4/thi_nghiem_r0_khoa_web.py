# -*- coding: utf-8 -*-
"""08/10/2026 — gói R0 trên HMIApp (bản dựng ui_r0.py): ACC-03 vùng Modbus TCP hẹp, ACC-38 nút Khoá web.
  1. TCP: web đọc đủ $600×28 / $300 / $506 / $M32, ghi $500..$503; ghi $M28, $M22, coil, đọc $M0.. -> bị từ chối
  2. màn 9: chụp; chạm nút Khoá web -> $627 = 1 (macro đồng hồ chép $M1020); chụp mặt đỏ; chạm lại -> $627 = 0
  3. giữ khi mất điện: khoá -> tắt HMIApp -> bật lại -> $627 vẫn = 1 (HMIApp có giữ $M không thì ghi đúng như đo)
    python thi_nghiem_r0_khoa_web.py <ban.dpa>"""
import json
import os
import shutil
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

RA = HERE + '/kiem-H/r0'
BAN = HERE + '/nap/T-R0.dpa'
NUT = (683, 43)                      # tâm nút Khoá web màn 9 (648..718 × 8..78)


def doc627(m, cho=2.5):
    time.sleep(cho)
    return m.doc(3, 627, 1)


def main(src):
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    shutil.copyfile(src, BAN)
    b = KB.t_exact.dpa_build(BAN)
    kq = {'ban': os.path.basename(src)}
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:400])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        time.sleep(3.0)
        m = Mb()
        kq['tcp_web_can'] = {'doc $600x28': m.doc(3, 600, 28) is not None and not isinstance(m.doc(3, 600, 28), tuple),
                             'doc $300x10': m.doc(3, 300, 10), 'doc $506x9': m.doc(3, 506, 9), 'doc $M32': m.doc(3, 2032, 1),
                             'ghi $501..$503': m.ghi(501, [0, 0, 1])}
        kq['tcp_phai_chan'] = {'ghi $M28': m.ghi(2028, [100]), 'ghi $M22': m.ghi(2022, [1]), 'ghi $M1500 (khoa web)': m.ghi(3500, [0]),
                               'doc $M0x40': m.doc(3, 2000, 40), 'doc $0x10': m.doc(3, 0, 10),
                               'ghi coil 1': m.ghi_coil(0, True), 'ghi coil 1025': m.ghi_coil(1024, True)}
        KB.man(9, 2.5)
        kq['627_dau'] = doc627(m, 0.5)
        C.chup(RA, '0_man9_mo')
        C.cham(*NUT, cho=1.0)
        kq['627_sau_cham_1'] = doc627(m)
        C.chup(RA, '1_man9_khoa')
        C.cham(*NUT, cho=1.0)
        kq['627_sau_cham_2'] = doc627(m)
        C.chup(RA, '2_man9_mo_lai')
        C.cham(*NUT, cho=1.0)                                   # khoá lại rồi tắt / bật
        kq['627_truoc_tat'] = doc627(m)
        m.s.close()
    finally:
        C.tat()
    time.sleep(2)
    C.bat(b['build'])
    try:
        time.sleep(4.0)
        m = Mb()
        kq['627_sau_bat_lai'] = doc627(m, 1.0)
        KB.man(9, 2.5)
        C.chup(RA, '3_man9_sau_bat_lai')
        if kq['627_sau_bat_lai'] == [1]:
            C.cham(*NUT, cho=1.0)                               # trả về mở cho lần sau
            kq['627_tra_ve'] = doc627(m)
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(kq, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main(sys.argv[1])
