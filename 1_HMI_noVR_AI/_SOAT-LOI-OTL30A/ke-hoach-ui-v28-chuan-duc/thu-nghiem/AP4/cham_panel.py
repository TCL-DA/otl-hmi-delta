# -*- coding: utf-8 -*-
"""Chạm panel thật qua VNC (vncdotool) theo chuỗi, chụp ảnh cuối. Bàn thử 10/10, bản LO31.
    python cham_panel.py <ten_anh> x,y[,cho] x,y[,cho] ...        # cho = giây chờ sau chạm (mặc định 0.6)
    python cham_panel.py <ten_anh> pin:2026                          # chạm ô PIN, gõ phím ảo, ENT
Ảnh -> AP4/panel-LO41/<giờ>_<ten>.png"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = '169.254.116.153::5900'
RA = AP4 + '/panel-thu'
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), 'ENT': (662, 460), 'CLR': (662, 390)}
O_PIN = (684, 383)


def cham(c, x, y, cho):
    c.mouseMove(x, y)
    c.mousePress(1)
    time.sleep(cho)


def main():
    ten, buoc = sys.argv[1], sys.argv[2:]
    os.makedirs(RA, exist_ok=True)
    c = api.connect(IP, password=MK)
    try:
        for b in buoc:
            if b.startswith('pin:'):
                cham(c, *O_PIN, 2.0)
                cham(c, *PHIM['CLR'], 0.5)
                for ch in b[4:]:
                    cham(c, *PHIM[ch], 0.5)
                cham(c, *PHIM['ENT'], 3.0)
            else:
                p = [float(v) for v in b.split(',')]
                cham(c, int(p[0]), int(p[1]), p[2] if len(p) > 2 else 0.6)
        anh = '%s/%s_%s.png' % (RA, time.strftime('%H%M%S'), ten)
        c.captureScreen(anh)
        print('anh', anh)
    finally:
        c.disconnect()


if __name__ == '__main__':
    main()
