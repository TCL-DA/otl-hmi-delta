# -*- coding: utf-8 -*-
"""Theo dõi đồ thị tự giãn trên panel thật: đọc ô Lua $700..$704 mỗi 5 s, in khi cấp khung / trạng thái ghi lại đổi;
mỗi lần đổi cấp chụp màn qua VNC (chỉ đọc + chụp). python theo_doi_do_thi.py <phiên> [phút]"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4')
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = '169.254.116.153'
KHUNG = {1: 5, 2: 10, 3: 15, 4: 20, 5: 30, 6: 35}
phien = sys.argv[1]
het = time.time() + 60 * float(sys.argv[2] if len(sys.argv) > 2 else 25)
cu = None
while time.time() < het:
    try:
        v = Mb(IP).doc(3, 700, 5)
    except Exception as ex:  # noqa: BLE001
        print('loi doc', ex, flush=True)
        time.sleep(5)
        continue
    if isinstance(v, list):
        k = (v[0], v[2])
        if k != cu:
            cu = k
            print('%s  cấp %s (khung %s phút) · %s điểm · đang ghi lại %s · lần ghi lại %s · %s s' % (
                time.strftime('%H:%M:%S'), v[0], KHUNG.get(v[0], '?'), v[1], v[2], v[3], v[4]), flush=True)
            if v[2] == 0:
                time.sleep(3)
                c = api.connect('%s::5900' % IP, password=MK)
                try:
                    c.captureScreen('%s/%s_do-thi_cap%s.png' % (phien, time.strftime('%H%M%S'), v[0]))
                finally:
                    c.disconnect()
    time.sleep(5)
