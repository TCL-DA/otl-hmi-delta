# -*- coding: utf-8 -*-
"""10/10/2026 — chụp các màn Cài đặt / Preheat / vận hành (chủ xưởng) để soát thiết kế.
    python chup_cai_dat_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)


def cham(x, y, cho=2.5):
    E.emu_tap(x, y)
    time.sleep(cho)


def chup(ten):
    E.emu_shot('%s/%s.png' % (RA, ten))


E.emu_start(build=BUILD, state='_thu_cai_dat', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    E.emu_write('$955', [2026])                  # chủ xưởng
    time.sleep(5)
    E.emu_write('W40023', [0])                   # rang thường
    E.emu_write('W40001', [0])
    time.sleep(2)
    chup('v1_van-hanh')
    cham(51, 557)                                # Cài đặt
    chup('c1_cai-dat')
    cham(171, 158, cho=3.0)                      # Open preheat
    chup('p1_preheat')
    E.emu_write('W40040', [1])                   # đang làm nóng
    time.sleep(3)
    chup('p2_preheat-dang-chay')
    E.emu_write('W40040', [0])
    cham(51, 43)
    cham(51, 557)
    cham(475, 43)                                # Tài khoản
    chup('a1_tai-khoan')
finally:
    E.emu_stop()
    print('xong', RA)
