# -*- coding: utf-8 -*-
"""Giữ chạm (panel thật qua VNC) rồi chụp — mở danh mục hệ thống Delta: giữ chỗ trống > 3 s (DOPSoft UM A.1).
    python panel_giu.py <x> <y> <giay> <ten>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = os.environ.get('OTL_PANEL_IP', '169.254.116.153')
x, y, giay, ten = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
c = api.connect('%s::5900' % IP, password=MK)
try:
    c.mouseMove(x, y)
    c.mouseDown(1)
    time.sleep(giay)
    c.mouseUp(1)
    time.sleep(1.5)
    p = os.path.join(HERE, 'panel-R0', '%s_%s.png' % (time.strftime('%H%M%S'), ten))
    c.captureScreen(p)
    print('ảnh', p)
finally:
    c.disconnect()
