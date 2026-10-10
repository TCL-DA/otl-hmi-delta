# -*- coding: utf-8 -*-
"""10/10/2026 (Z26) — công tắc ngôn ngữ: chạm Tiếng Việt / English ở màn đăng nhập và màn Cài đặt; TẮT / BẬT LẠI vẫn nhớ.
W40057 (ô điều khiển hệ thống, byte thấp = ngôn ngữ) là RAM -> sau khi bật lại bài thử còn ghi đè W40057 = 0 (giả lập panel quên)
để chứng minh macro tự trả về theo $M1535.
    python thu_ngon_ngu_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []
VI_DN, EN_DN = (823, 70), (949, 70)          # màn đăng nhập: công tắc (760, 44, 1012, 96)
VI_CD, EN_CD = (328, 43), (392, 43)          # màn Cài đặt: công tắc gọn (296, 15, 424, 71)


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def nn():
    return E.emu_read('W40057', 1)['values'][0] & 255


def cham(xy, cho=2.5):
    E.emu_tap(*xy)
    time.sleep(cho)


def chup(ten):
    E.emu_shot('%s/%s.png' % (RA, ten))


E.emu_start(build=BUILD, state='_thu_ngon_ngu', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    kiem('N0 máy mới: English (W40057 = 0)', nn() == 0, nn())
    chup('n0_dang-nhap-en')
    cham(VI_DN)
    kiem('N1 đăng nhập: chạm Tiếng Việt -> W40057 = 1', nn() == 1, nn())
    chup('n1_dang-nhap-vi')
    cham(VI_DN)
    kiem('N2 chạm lại Tiếng Việt: KHÔNG đảo về English', nn() == 1, nn())
    E.emu_stop()
    time.sleep(3)
    E.emu_start(build=BUILD, state='_thu_ngon_ngu', fresh_state=False, m_profile=False)
    time.sleep(22)
    kiem('N3 tắt / bật lại: vẫn Tiếng Việt', nn() == 1, nn())
    E.emu_write('W40057', [0])                   # giả lập ô RAM của panel bị xoá
    time.sleep(4)
    kiem('N3b ô RAM bị xoá -> macro trả lại Tiếng Việt từ $M1535', nn() == 1, nn())
    chup('n3_sau-mat-dien')
    E.emu_write('$955', [2026])                  # chủ xưởng
    time.sleep(5)
    cham((51, 557))                              # Cài đặt
    chup('n4_cai-dat-vi')
    cham(EN_CD)
    kiem('N4 Cài đặt: chạm EN -> W40057 = 0', nn() == 0, nn())
    chup('n5_cai-dat-en')
    cham(VI_CD)
    kiem('N5 Cài đặt: chạm VI -> W40057 = 1', nn() == 1, nn())
    chup('n6_cai-dat-vi-lai')
finally:
    E.emu_stop()
    print('KET QUA ngon ngu: %d/%d dat — anh: %s' % (sum(KQ), len(KQ), RA), flush=True)
