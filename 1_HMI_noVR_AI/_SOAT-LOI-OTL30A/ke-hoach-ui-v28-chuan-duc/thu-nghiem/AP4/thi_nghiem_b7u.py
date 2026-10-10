# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B7U = T-B5b + BỘ GHI 2 riêng lưu USB (mỗi mẻ một file).

Đo T-B6U trên panel thật: đặt bộ ghi 1 lưu USB thì đồ thị màn 2 TRỐNG (bộ ghi không lấy mẫu khi chưa có USB). Đồ thị
không được phụ thuộc USB -> bộ ghi 1 giữ nguyên trong HMI (như T-B5b), thêm bộ ghi 2:
    đọc $600 x17 (tên cột như T-B6U), 9 s/mẫu, HoldPlace02 = 2 (USB; 1 = thẻ SMC — DIAScreen báo không hỗ trợ),
    nhiều file 'OTL30A_' + ngày giờ, cắt file theo $617.0 (macro: 1 nhịp khi cờ ghi đồ thị $615 về 0 = Drop).
Khuôn nhiều bộ ghi lấy từ F:/HMI/2025/1_Sang/HMI_AThanh.dpa: mỗi bộ ghi = khối khoá đuôi NN + danh sách cột
riêng đánh số lại từ ColumnLen01; HistoryCount = số bộ ghi.

    python thi_nghiem_b7u.py [chu_ky_ms] [ra.dpa]
"""
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import thi_nghiem_b6u as B6  # noqa: E402

SRC = HERE + '/nap/T-B5b_nap.dpa'


def khoi_bo_ghi_1(ini):
    a = ini.index(b'[History]')
    b = ini.index(b'\r\n[', a + 5) + 2
    i = ini.index(b'ReadLink01=', a)
    return a, b, i


def main():
    chu_ky = sys.argv[1] if len(sys.argv) > 1 else '9000'
    out = sys.argv[2] if len(sys.argv) > 2 else HERE + '/nap/T-B7U_nap.dpa'
    tam = HERE + '/style/_b6u_mau.dpa'
    env = dict(os.environ, OTL_USB_PLACE='2')
    subprocess.run([sys.executable, HERE + '/thi_nghiem_b6u.py', chu_ky, tam], check=True, env=env,
                   stdout=subprocess.DEVNULL)
    mau = K.Kit28(src=tam, kiem_nguon=False)
    mau.flush()
    a, b, i = khoi_bo_ghi_1(mau.ini)
    khoi = mau.ini[i:b]
    # khoá cấp bộ ghi: đuôi 01 -> 02 (cột ColumnXxxNN giữ nguyên: mỗi bộ ghi đánh số cột riêng)
    dong = []
    for x in khoi.split(b'\r\n'):
        if b'=' in x and not x.startswith(b'Column'):
            kk, v = x.split(b'=', 1)
            kk = re.sub(rb'^([A-Za-z]+)01$', rb'\g<1>02', kk)
            kk = re.sub(rb'^(Str(?:Date|Time)Fmt\d\d)-01$', rb'\1-02', kk)
            if kk == b'Title02':
                v = b'H0002'
            x = kk + b'=' + v
        dong.append(x)
    khoi2 = b'\r\n'.join(dong)

    k = K.Kit28(src=SRC, kiem_nguon=False)
    G3.noi_cuoi_macro(k, 'ClockMacro', B6.MACRO)
    k.flush()
    a, b, i = khoi_bo_ghi_1(k.ini)
    sec = k.ini[a:b]
    if b'HistoryCount=1\r\n' not in sec:
        raise SystemExit('nguồn không phải 1 bộ ghi')
    sec = sec.replace(b'HistoryCount=1\r\n', b'HistoryCount=2\r\n')
    if not sec.endswith(b'\r\n'):
        sec += b'\r\n'
    sec = sec + khoi2
    if not sec.endswith(b'\r\n'):
        sec += b'\r\n'
    k.ini = k.ini[:a] + sec + k.ini[b:]
    o, h = k.save(out)
    print('T-B7U: bộ ghi 1 giữ HMI (đồ thị), bộ ghi 2 USB $600x17 %s ms, nhiều file -> %s %s'
          % (chu_ky, os.path.basename(o), h))


if __name__ == '__main__':
    main()
