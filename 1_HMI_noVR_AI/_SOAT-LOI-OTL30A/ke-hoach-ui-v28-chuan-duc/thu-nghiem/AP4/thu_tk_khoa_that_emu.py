# -*- coding: utf-8 -*-
"""09/10/2026 — hai chỗ bộ thu_tai_khoan_emu.py chỉ kiểm gián tiếp: (1) khoá 5 lần sai TỰ MỞ sau đúng 300 s (Lua đếm thật, không
giả lập $637); (2) sự kiện 'bấm Start mẻ' ghi đúng người.   python thu_tk_khoa_that_emu.py <build>"""
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read('$%d' % a, 1)['values'][0]


def wr(a, v):
    E.emu_write('$%d' % a, [v])


E.emu_start(build=sys.argv[1], state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    wr(955, 1111)
    time.sleep(5)
    E.emu_write('W40001', [1])                   # công nhân người 2 bấm Start (board đặt W40001 = 1)
    time.sleep(3)
    kiem('S1 bấm Start khi người 2 đăng nhập -> sự kiện 9000 + 10×16 + 2', rd(641) == 9162, rd(641))
    E.emu_write('W40001', [0])
    time.sleep(2)
    wr(958, 1)
    time.sleep(5)
    for _ in range(5):
        wr(955, 7777)
        time.sleep(2.5)
    t0 = time.time()
    kiem('K1 sai 5 lần -> khoá', rd(957) >= 5 and rd(959) == 2, (rd(957), rd(959)))
    time.sleep(150)
    con = rd(639)
    kiem('K2 sau 150 s còn khoá, đồng hồ còn ~150 s', rd(957) >= 5 and 120 <= con <= 160, con)
    wr(955, 2026)
    time.sleep(4)
    kiem('K3 giữa chừng PIN đúng vẫn bị chặn', rd(950) == 0, rd(950))
    while time.time() - t0 < 312:
        time.sleep(2)
    kiem('K4 hết 300 s: Lua tự mở khoá (bộ đếm 0, hết báo)', rd(957) == 0 and rd(959) == 0, (rd(957), rd(959), round(time.time() - t0)))
    wr(955, 2026)
    time.sleep(5)
    kiem('K5 sau khi tự mở: PIN đúng vào được', rd(950) == 1 and rd(952) == 1, (rd(950), rd(952)))
finally:
    E.emu_stop()
    print('KET QUA khoa that: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)
