# -*- coding: utf-8 -*-
"""09/10/2026 đêm — chủ máy: "người master nhập mật khẩu mà người kế bên đứng xem được thì sao". Soát các đường LỘ PIN trên HMI
(Z18: PIN trong bảng che '*', số thật chỉ hiện khi chủ xưởng bấm 'Show PINs', tự che lại sau 10 s):
  L1 bàn phím lúc gõ PIN đăng nhập · L3 bảng Accounts mở ra phải che · L4 bàn phím ô PIN trong bảng không hiện PIN cũ
  L5 Show PINs: bật -> hiện, 12 s sau tự che · L6 công nhân không bật được Show PINs · L2 nhật ký thao tác sau khi SỬA PIN trong bảng
    python thu_tk_lo_pin_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), 'ENT': (662, 460), 'CLR': (662, 390)}
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read('$%d' % a, 1)['values'][0]


def cham(x, y, cho=1.0):
    E.emu_tap(x, y)
    time.sleep(cho)


def chup(ten):
    E.emu_shot('%s/%s.png' % (RA, ten))


def go(so, cho=4.0):
    cham(*PHIM['CLR'], cho=0.3)
    for ch in so:
        cham(*PHIM[ch], cho=0.3)
    cham(*PHIM['ENT'], cho=cho)


E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    cham(692, 325, cho=1.5)                      # ô PIN màn Login (Z19: dời phải 180 px)
    cham(*PHIM['CLR'], cho=0.3)
    for ch in '202':
        cham(*PHIM[ch], cho=0.3)
    chup('L1_dang-go-pin')
    cham(*PHIM['6'], cho=0.3)
    cham(*PHIM['ENT'], cho=5.0)
    kiem('L1 đăng nhập chủ xưởng bằng bàn phím', rd(951) == 1, rd(952))
    cham(51, 557, cho=2.2)                       # Settings
    cham(475, 43, cho=2.2)                       # Account
    chup('L3_accounts-mo-ra')
    kiem('L3 mở Accounts: PIN đang CHE ($860 = 1)', rd(860) == 1, rd(860))
    cham(243, 326, cho=1.5)                      # ô PIN người 2 (đang che)
    chup('L4_ban-phim-o-pin-nguoi-2')
    go('3333')                                   # chủ xưởng đổi PIN người 2 -> 3333
    chup('L4_sau-doi-pin-nguoi-2')
    # ($M1511 nằm ngoài bảng Modbus TCP của bản thử — kết quả sửa kiểm gián tiếp ở L6: PIN cũ bị từ chối, PIN mới vào được)
    cham(780, 476, cho=2.0)                      # Show PINs
    chup('L5_show-pins-bat')
    kiem('L5 bấm Show PINs -> hiện số ($860 = 2)', rd(860) == 2, rd(860))
    time.sleep(12)
    chup('L5_sau-12s-tu-che')
    kiem('L5 sau 12 s tự che lại ($873 = 0, $860 = 1)', rd(873) == 0 and rd(860) == 1, (rd(873), rd(860)))
    cham(640, 43, cho=5.0)                       # Log out
    chup('L6_sau-log-out')
    kiem('L6 Log out -> về màn khoá', rd(950) == 0, rd(950))
    E.emu_write('$955', [1111])                  # PIN cũ của người 2 không còn dùng được
    time.sleep(4)
    kiem('L6 PIN cũ người 2 bị từ chối', rd(950) == 0, rd(950))
    E.emu_write('$955', [3333])
    time.sleep(5)
    kiem('L6 người 2 vào bằng PIN mới (công nhân)', rd(952) == 2 and rd(951) == 0, (rd(952), rd(951)))
    E.emu_write('$873', [1])                     # công nhân cố bật Show PINs (ghi thẳng ô nhớ)
    time.sleep(3)
    kiem('L6 công nhân bật $873 -> bị xoá, bảng vẫn đóng ($860 = 0)', rd(873) == 0 and rd(860) == 0, (rd(873), rd(860)))
    chup('L6_cong-nhan-man-rang')
    cham(51, 557, cho=2.2)
    cham(475, 43, cho=2.2)
    chup('L6_cong-nhan-accounts')
    cham(51, 43, cho=2.5)                        # Operate
    cham(251, 557, cho=2.5)                      # Alarms
    cham(647, 43, cho=2.5)                       # tab Operations (597..697) = nhật ký thao tác Delta
    chup('L2_nhat-ky-thao-tac')
    cham(51, 43, cho=2.0)
    E.emu_write('$958', [1])
    time.sleep(4)
    for _ in range(5):                           # khoá 5 lần sai -> đồng hồ đếm lùi
        E.emu_write('$955', [7777])
        time.sleep(2.5)
    time.sleep(3)
    chup('L7_khoa-dem-lui')
    kiem('L7 khoá: đồng hồ đếm lùi chạy (khoá 30 s, Z34)', 1 <= rd(859) <= 30, rd(859))
    cham(940, 562, cho=3.0)                      # OTL code
    chup('L7_ma-otl')
finally:
    E.emu_stop()
    print('KET QUA lo PIN: %d/%d dat — anh: %s' % (sum(KQ), len(KQ), RA), flush=True)
