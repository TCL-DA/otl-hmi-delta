# -*- coding: utf-8 -*-
"""07/10/2026: chạy T-B6U_thu1s trên HMIApp — bộ ghi 1 lưu USB (HoldPlace01=2) + cắt file theo $617 ghi ra đâu?"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
from otl_emu import Emu, LinkClient  # noqa: E402

BUILD = sys.argv[1] if len(sys.argv) > 1 else 'F:/Project/112_Quanly/mcp-dpa/emu/builds/T-B6U_thu1s'


def anh_chup_thu_muc(goc):
    ra = {}
    for d, _, fs in os.walk(goc):
        for f in fs:
            p = os.path.join(d, f)
            try:
                ra[p] = (os.path.getsize(p), os.path.getmtime(p))
            except OSError:
                pass
    return ra


emu = Emu()
emu.prepare(BUILD, model='DOP-110WS')
goc = emu.work
print('work:', getattr(emu, 'work', '?'))
truoc = anh_chup_thu_muc(goc)
emu.start()
time.sleep(12)
lc = LinkClient().open()
lc.write_words(40060, [1, 1800, 2500, 1500, 0, 300, 800, 600, 1, 2])
lc.write_words(40044, [2050, 107, 0, 0, 0])
lc.write_words(40058, [1])
for i in range(12):
    lc.write_words(40061, [1800 + 10 * i])
    time.sleep(1)
lc.write_words(40058, [0])
time.sleep(6)
emu.shot('F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4/style/usb_emu.png')
emu.stop()
time.sleep(2)
sau = anh_chup_thu_muc(goc)
for p in sorted(sau):
    if p not in truoc or sau[p] != truoc[p]:
        print('MỚI/ĐỔI', p, sau[p][0])
