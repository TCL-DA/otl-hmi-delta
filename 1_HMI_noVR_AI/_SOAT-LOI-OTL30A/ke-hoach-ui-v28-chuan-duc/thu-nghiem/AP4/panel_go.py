# -*- coding: utf-8 -*-
"""Gõ chuỗi trên bàn phím chữ của hộp Login Delta (panel thật qua VNC, 0,25 s / phím) rồi ENT.
    python panel_go.py ADMIN"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = os.environ.get('OTL_PANEL_IP', '169.254.116.153')
HANG = [('1234567890-=', 248, 67), ('QWERTYUIOP[]', 321, 67), ("ASDFGHJKL;'`", 393, 67), ('ZXCVBNM,./\\', 466, 67)]
BUOC = 68.3                       # khoảng cách phím (đo ảnh 08/10: 67 … 818 cho 12 phím)
PHIM = {ch: (round(x0 + i * BUOC), y) for chuoi, y, x0 in HANG for i, ch in enumerate(chuoi)}
ENT = (921, 466)

c = api.connect('%s::5900' % IP, password=MK)
try:
    for ch in sys.argv[1].upper():
        x, y = PHIM[ch]
        c.mouseMove(x, y)
        c.mousePress(1)
        time.sleep(0.25)
    c.mouseMove(*ENT)
    c.mousePress(1)
finally:
    c.disconnect()
print('đã gõ %d phím + ENT' % len(sys.argv[1]))
