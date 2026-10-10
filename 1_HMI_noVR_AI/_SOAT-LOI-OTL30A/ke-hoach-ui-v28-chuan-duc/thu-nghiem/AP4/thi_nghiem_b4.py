# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B4 = T-B3 + số liệu cho web PC + dòng RoR max trên đồ thị.

Chủ máy: xuất Excel từ web server (hướng B: PC đọc HMI qua Modbus TCP 502). Cổng 502 chỉ phơi $0..$1023, KHÔNG phơi
vùng Link2 W4xxxx do board ghi -> macro đồng hồ chép mỗi giây sang dải trống $600..$615:
    $600..$609 <- W40060..W40069  (tín hiệu lửa, BT, ET, RoR BT, RoR ET, gió %, trống %, gas %, phút, giây; ×10 như cũ)
    $610..$614 <- W40044..W40048  (max RoR TP->FCs, giây TP->max, đánh dấu BT, đánh dấu RoR, mã mốc 1..5)
    $615       <- W40058          (cờ đang ghi đồ thị)
Firmware: roastMarkTask() (Program.h). Không đụng hồ sơ SD.

    python thi_nghiem_b4.py      # -> nap/T-B4_buoc1.dpa (macro); phần chữ RoR max thêm bằng công cụ dpa
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402

SRC = HERE + '/nap/T-B3_nap.dpa'
OUT = HERE + '/nap/T-B4_buoc1.dpa'
CHEP = [(600 + i, 40060 + i) for i in range(10)] + [(610 + i, 40044 + i) for i in range(5)] + [(615, 40058)]
MACRO = '#07/10 T-B4: chep so lieu board sang $600..$615 cho web PC (Modbus TCP 502 chi phoi $0..$1023)\n' + \
        ''.join('$%d = {Link2}1@W%d\n' % (d, w) for d, w in CHEP)


def main():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO)
    o, h = k.save(OUT)
    print('macro đồng hồ +%d dòng -> %s %s' % (n, os.path.basename(o), h))


if __name__ == '__main__':
    main()
