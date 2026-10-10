# -*- coding: utf-8 -*-
"""09/10/2026 — đăng nhập trên PANEL THẬT qua VNC bằng hộp Login của Delta (đo 08/10 + 09/10): chạm nút có cấp (mặc định
'Touch to log in' màn 15), gõ tài khoản + mật khẩu trên bàn phím ảo (0,25 s / phím), OK. In cờ Z15 đọc qua TCP, chụp màn.
    python dang_nhap_panel.py <thư mục ảnh> <tài khoản> <mật khẩu> [x,y nút mở hộp]
Mật khẩu chỉ là tài khoản THỬ đã biết của máy (bộ nhớ riêng), không in ra màn."""
import os
import sys
import time
import warnings

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from panel_mk import MK  # noqa: E402
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402
from vncdotool import api  # noqa: E402

IP = '169.254.116.153'
HANG = [('1234567890-=', 248, 67), ('QWERTYUIOP[]', 321, 67), ("ASDFGHJKL;'`", 393, 67), ('ZXCVBNM,./\\', 466, 67)]
PHIM = {ch: (round(x0 + i * 68.3), y) for chuoi, y, x0 in HANG for i, ch in enumerate(chuoi)}
ENT, CLR = (921, 466), (921, 393)
O_TK, O_MK, OK = (630, 313), (630, 363), (698, 411)


def co():
    m = Mb(IP)
    v = m.doc(3, 950, 5)
    return {'da_dang_nhap': v[0], 'chu_xuong': v[1], 'cong_nhan': m.doc(3, 926, 1)[0], 'khoa_che_do': m.doc(3, 927, 1)[0],
            'status_cap': m.doc(3, 958, 1)[0], 'ten': ''.join(chr(x & 0xFF) + chr(x >> 8) for x in m.doc(3, 630, 12)).strip('\x00 ')}


def main():
    ra, tk, mk = sys.argv[1], sys.argv[2], sys.argv[3]
    mo = tuple(int(v) for v in sys.argv[4].split(',')) if len(sys.argv) > 4 else (512, 325)
    os.makedirs(ra, exist_ok=True)
    c = api.connect('%s::5900' % IP, password=MK)

    def cham(xy, cho):
        c.mouseMove(*xy)
        c.mousePress(1)
        time.sleep(cho)

    def go(chuoi):
        cham(CLR, 0.3)
        for ch in chuoi.upper():
            cham(PHIM[ch], 0.25)
        cham(ENT, 2.5)

    try:
        cham(mo, 4.5)                       # hộp Login bật TRỄ (> 2,5 s, đo 09/10)
        c.captureScreen('%s/%s_1_hop.png' % (ra, time.strftime('%H%M%S')))
        cham(O_TK, 2.5)
        go(tk)
        cham(O_MK, 2.5)
        go(mk)
        cham(OK, 5.0)
        c.captureScreen('%s/%s_2_sau-ok_%s.png' % (ra, time.strftime('%H%M%S'), tk))
    finally:
        c.disconnect()
    print('dang nhap %s -> %s' % (tk, co()), flush=True)


if __name__ == '__main__':
    main()
