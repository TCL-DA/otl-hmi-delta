# -*- coding: utf-8 -*-
"""08/10/2026 — thử gói R0 trên PANEL THẬT (chủ máy chuẩn bị board + panel, máy không tải): chạm qua VNC (vncdotool), đọc $627
qua Modbus TCP 502 (chỉ đọc). Từng bước, mỗi bước chụp màn -> panel-R0/<giờ>_<tên>.png.
    python panel_r0.py chup <ten>
    python panel_r0.py cham <x> <y> <ten>      # chạm rồi chụp sau 1,5 s, in $627
    python panel_r0.py doc                    # in $627 (khoá web) và vài ô số liệu
    python panel_r0.py ghi_thu                # ghi $M1500 / $M28 qua TCP -> PHẢI bị từ chối (ngoại lệ 2)"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from panel_mk import MK  # noqa: E402
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

IP = os.environ.get('OTL_PANEL_IP', '169.254.116.153')
RA = os.path.join(HERE, 'panel-R0')


def chup(ten):
    from vncdotool import api
    os.makedirs(RA, exist_ok=True)
    c = api.connect('%s::5900' % IP, password=MK)
    try:
        p = os.path.join(RA, '%s_%s.png' % (time.strftime('%H%M%S'), ten))
        c.captureScreen(p)
        print('ảnh', p)
    finally:
        c.disconnect()


def cham(x, y, ten):
    from vncdotool import api
    c = api.connect('%s::5900' % IP, password=MK)
    try:
        c.mouseMove(x, y)
        c.mousePress(1)
    finally:
        c.disconnect()
    time.sleep(1.5)
    chup(ten)
    doc()


def doc():
    m = Mb(IP)
    v = m.doc(3, 600, 28)
    print('$627 khoá web =', v[27] if isinstance(v, list) else v, '| BT', v[1] if isinstance(v, list) else '-')


def ghi_thu():
    m = Mb(IP)
    print('ghi $M1500 = 0 :', m.ghi(3500, [0]))
    print('đọc $M28 trước:', m.doc(3, 2028, 1))


if __name__ == '__main__':
    l = sys.argv[1]
    if l == 'chup':
        chup(sys.argv[2])
    elif l == 'cham':
        cham(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif l == 'doc':
        doc()
    elif l == 'ghi_thu':
        ghi_thu()
