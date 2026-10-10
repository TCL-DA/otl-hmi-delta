# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B1 = T-B6 + đồ thị bật/tắt theo firmware.

Panel thật: History H0001 (đồ thị màn 2) có điều kiện ghi {Link2}1@B1 (coil SAMPLE do board ghi) nhưng vẫn vẽ liên tục khi
máy rảnh, B1 = 0 -> panel không đọc đúng coil Link2 (như L46). Firmware từ nay ghi thêm word W40058 = 1/0 cùng lúc với B1
(setTrendSample). Bản thử: macro đồng hồ chép W40058 -> $942, điều kiện ghi History = $942.0.

    python thi_nghiem_b1.py      # -> nap/T-B1_nap.dpa
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402

SRC = HERE + '/nap/T-B6_nap.dpa'
OUT = HERE + '/nap/T-B1_nap.dpa'
MACRO = '''#07/10 T-B1: co ghi do thi tu word W40058 (firmware setTrendSample), panel that khong doc dung coil Link2 B1
IF {Link2}1@W40058 == 1
	$942 = 1
ELSE
	$942 = 0
ENDIF
'''
CU, MOI = b'InterlockVar01={Link2}1@B1\r\n', b'InterlockVar01=$942.0\r\n'


def main():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO)
    if k.ini.count(CU) != 1:
        raise SystemExit('không thấy đúng 1 dòng %r' % CU)
    k.ini = k.ini.replace(CU, MOI)
    o, h = k.save(OUT)
    print('macro đồng hồ +%d dòng; History InterlockVar01 -> $942.0 -> %s %s' % (n, os.path.basename(o), h))


if __name__ == '__main__':
    main()
