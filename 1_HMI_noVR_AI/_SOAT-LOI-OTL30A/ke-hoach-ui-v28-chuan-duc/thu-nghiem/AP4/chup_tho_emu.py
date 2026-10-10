# -*- coding: utf-8 -*-
"""09/10/2026 đêm — Z19: chụp + kiểm MÀN THỢ (giai đoạn + mức 0..5) và màn đăng nhập đỏ–đen trên bộ mô phỏng HMIApp.
Giả lập board bằng cách ghi thẳng word Modbus (W40001 START, W40094..96 cờ giai đoạn, W40005 quạt nguội, W40083 BT lúc xả,
W40061 BT ×10, W40065 / 66 / 67 gió / trống / gas % ×10).
    python chup_tho_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a, n=1):
    v = E.emu_read('$%d' % a, n)['values']
    return v[0] if n == 1 else v


def wr(a, v):
    E.emu_write('$%d' % a, [v])


def board(**kw):
    """START, dry, mail, dev, quat, xa, bt, gas, gio, trong, hoso (None = giữ nguyên)."""
    o = {'START': 'W40001', 'dry': 'W40094', 'mail': 'W40095', 'dev': 'W40096', 'quat': 'W40005', 'xa': 'W40083', 'bt': 'W40061',
         'gas': 'W40067', 'gio': 'W40065', 'trong': 'W40066', 'hoso': 'W40119', 'lua': 'W40060', 'ga': 'W40002', 'dao': 'W40004'}
    for k_, v in kw.items():
        E.emu_write(o[k_], [v])


def chup(ten):
    E.emu_shot('%s/%s.png' % (RA, ten))


def trang_thai():
    return dict(gd=rd(664), kinh=rd(665), cham=rd(666), cau=rd(667), muc=rd(670, 4))


E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    chup('d1_dang-nhap')
    wr(955, 7777)
    time.sleep(3)
    chup('d2_sai-pin')
    E.emu_tap(940, 562)                              # OTL code
    time.sleep(3)
    chup('d3_ma-otl')
    E.emu_tap(940, 562)                              # Back
    time.sleep(2)
    # ---- thợ (người 2)
    board(START=0, dry=0, mail=0, dev=0, quat=0, xa=0, bt=320, gas=0, gio=0, trong=0, hoso=0)
    wr(955, 1111)
    time.sleep(5)
    kiem('T0 thợ đăng nhập, chưa có hồ sơ -> câu 7, giai đoạn 0', rd(926) == 1 and rd(664) == 0 and rd(667) == 7, trang_thai())
    chup('t0_chua-co-ho-so')
    board(hoso=1)
    time.sleep(3)
    kiem('T1 có hồ sơ -> câu 0 (Ready), mức nhiệt 1', rd(667) == 0 and rd(670) == 1, trang_thai())
    chup('t1_san-sang')
    board(START=1, bt=1480, gas=600, gio=400, trong=600)
    time.sleep(3)
    s = trang_thai()
    kiem('T2 bấm Start -> giai đoạn 1 (làm nóng); gas 60 % = mức 3, gió 40 % = 2, trống 60 % = 3, BT 148 °C = mức 3',
         s['gd'] == 1 and 1 <= s['kinh'] <= 3 and s['muc'] == [3, 3, 2, 3], s)
    chup('t2_lam-nong')
    board(dry=1, bt=1310, gas=810, ga=1, lua=1, dao=1)               # dock: lệnh gas BẬT + có lửa, tay đảo BẬT
    time.sleep(3)
    s = trang_thai()
    kiem('T3 cờ Dry -> giai đoạn 2; gas 81 % = mức 5', s['gd'] == 2 and 4 <= s['kinh'] <= 6 and s['muc'][1] == 5, s)
    chup('t3_lam-kho')
    board(mail=1, bt=1760, gas=500, gio=600)
    time.sleep(3)
    s = trang_thai()
    kiem('T4 cờ Maillard -> giai đoạn 3; BT 176 °C = mức 4', s['gd'] == 3 and 7 <= s['kinh'] <= 9 and s['muc'][0] == 4, s)
    chup('t4_chuyen-nau_a')
    k1 = rd(665)
    time.sleep(0.6)
    chup('t4_chuyen-nau_b')
    k2 = rd(665)
    time.sleep(0.6)
    k3 = rd(665)
    kiem('T4b ô kính đổi khung (hạt xoay)', len({k1, k2, k3}) >= 2, (k1, k2, k3))
    board(dev=1, bt=2030, gas=300, gio=900)
    time.sleep(3)
    s = trang_thai()
    kiem('T5 cờ DEV -> giai đoạn 4; BT 203 °C = mức 5; gió 90 % = mức 5; gas 30 % = mức 2',
         s['gd'] == 4 and s['muc'] == [5, 2, 5, 3], s)
    chup('t5_phat-trien')
    board(START=0, dry=0, mail=0, dev=0, xa=2105, quat=1, gas=0, bt=1900, ga=0, lua=0)
    time.sleep(3)
    s = trang_thai()
    kiem('T6 xả + quạt nguội -> giai đoạn 5; gas 0 = mức 0', s['gd'] == 5 and 13 <= s['kinh'] <= 15 and s['muc'][1] == 0, s)
    chup('t6_lam-nguoi')
    board(quat=0, bt=900)
    time.sleep(3)
    s = trang_thai()
    kiem('T7 tắt quạt -> xong mẻ (6), ô kính đứng yên (16), chấm tắt', s['gd'] == 6 and s['kinh'] == 16 and s['cham'] == 0, s)
    chup('t7_xong-me')
    E.emu_tap(151, 557)                              # thợ mở Hồ sơ: phải thấy tấm che + ổ khoá, không thấy số
    time.sleep(2.5)
    chup('p1_ho-so-tho')
    E.emu_tap(51, 43)
    time.sleep(2.5)
    # Z26: ngôn ngữ do $M1535 giữ (macro trả W40057 về theo nó) -> đổi bằng CÔNG TẮC ở màn Cài đặt như người dùng thật
    E.emu_tap(51, 557)
    time.sleep(2.5)
    E.emu_tap(328, 43)                               # VI
    time.sleep(2.5)
    E.emu_tap(51, 43)
    time.sleep(2.5)
    chup('t7_xong-me_vi')
    board(START=1, xa=0, mail=1, dry=1, bt=1700, gas=550, gio=650, trong=600)
    time.sleep(3)
    chup('t4_chuyen-nau_vi')
    E.emu_tap(51, 557)
    time.sleep(2.5)
    E.emu_tap(392, 43)                               # EN
    time.sleep(2.5)
    E.emu_tap(51, 43)
    time.sleep(2.5)
    # ---- chủ xưởng: màn rang phải nguyên như cũ (không dính phần tử của thợ)
    board(START=0, dry=0, mail=0, dev=0)
    wr(958, 1)
    time.sleep(4)
    chup('d4_sau-dang-xuat')
    wr(955, 2026)
    time.sleep(5)
    kiem('M1 chủ xưởng vào: cờ thợ $926 = 0', rd(926) == 0 and rd(951) == 1, (rd(926), rd(951)))
    chup('m1_chu-xuong-man-rang')
    E.emu_tap(151, 557)                              # chủ xưởng mở Hồ sơ: phải đủ nút Xoá / So sánh, không tấm che
    time.sleep(2.5)
    chup('p2_ho-so-chu-xuong')
    E.emu_tap(51, 43)
    time.sleep(2.5)
    E.emu_tap(51, 557)
    time.sleep(2.2)
    E.emu_tap(475, 43)
    time.sleep(2.2)
    chup('m2_accounts')
    E.emu_tap(780, 476)                              # Show PINs
    time.sleep(2)
    chup('m3_accounts-show-pins')
finally:
    E.emu_stop()
    print('KET QUA man tho: %d/%d dat — anh: %s' % (sum(KQ), len(KQ), RA), flush=True)
