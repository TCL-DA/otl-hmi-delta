# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy: "tự rang đi, rồi quay lại toàn bộ quá trình… frame 1 s/lần, xem cho kỹ".
Chụp màn panel thật qua VNC mỗi 1 s (JPEG, tên = giờ:phút:giây) tới khi có file <thư mục>/DUNG hoặc hết giờ.
    python quay_1s.py <thư mục khung> [phút tối đa]"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4')
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402
from PIL import Image  # noqa: E402

IP = '169.254.116.153'
ra = sys.argv[1]
het = time.time() + 60 * float(sys.argv[2] if len(sys.argv) > 2 else 40)
os.makedirs(ra, exist_ok=True)
c, n, loi = None, 0, 0
tmp = os.path.join(ra, '_tmp.png')
while time.time() < het and not os.path.exists(os.path.join(ra, 'DUNG')):
    t0 = time.time()
    try:
        c = c or api.connect('%s::5900' % IP, password=MK)
        c.captureScreen(tmp)
        Image.open(tmp).convert('RGB').save(os.path.join(ra, '%06d_%s.jpg' % (n, time.strftime('%H%M%S'))), quality=85)
        n += 1
    except Exception as ex:  # noqa: BLE001
        loi += 1
        print('loi chup', time.strftime('%H:%M:%S'), ex, flush=True)
        try:
            c and c.disconnect()
        except Exception:  # noqa: BLE001
            pass
        c = None
    time.sleep(max(0.0, 1.0 - (time.time() - t0)))
print('xong: %d khung, %d loi' % (n, loi), flush=True)
