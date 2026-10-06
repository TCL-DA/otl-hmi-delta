# -*- coding: utf-8 -*-
"""L44: lặp lại lỗi Sig 11 trên panel thật (màn phụ 19 mở trên màn hồ sơ). Chạm qua VNC.
    python lap_sig11.py <nhan> <nen: 6|12|2> [giay_cho]"""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import sys, time, warnings, os
warnings.filterwarnings('ignore')
from vncdotool import api

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
nhan, nen = sys.argv[1], sys.argv[2]
cho = float(sys.argv[3]) if len(sys.argv) > 3 else 12
c = api.connect('169.254.116.153::5900', password=MK)


def cham(x, y, t=2.5):
    c.mouseMove(x, y)
    c.mousePress(1)
    time.sleep(t)


def chup(t):
    p = '%s/panel/%s_%s.png' % (HERE, nhan, t)
    c.captureScreen(p)
    print('chụp', p, flush=True)


try:
    cham(151, 557, 3)                     # Hồ sơ -> 6
    if nen == '12':
        cham(683, 43, 3)                  # Sau -> 12
    chup('nen')
    cham(774, 449, 0.5)                   # So sánh -> 19
    t0 = time.time()
    while time.time() - t0 < cho:
        time.sleep(3)
        chup('19_%02d' % int(time.time() - t0))
except Exception as e:
    print('LỖI kết nối / chụp:', repr(e))
finally:
    try:
        c.disconnect()
    except Exception:
        pass
