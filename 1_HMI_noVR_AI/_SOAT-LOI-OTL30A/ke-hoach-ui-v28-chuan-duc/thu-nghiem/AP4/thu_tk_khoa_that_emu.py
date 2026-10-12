# -*- coding: utf-8 -*-
"""09/10/2026 — hai chỗ bộ thu_tai_khoan_emu.py chỉ kiểm gián tiếp: (1) khoá 5 lần sai TỰ MỞ sau đúng thời gian khoá (Lua đếm
thật, không giả lập $857); (2) sự kiện 'bấm Start mẻ' ghi đúng người.   python thu_tk_khoa_that_emu.py <build>
10/10/2026: thời gian khoá đọc từ hằng TK_KHOA_S của lua_tai_khoan.lua — bài này còn ghi cứng 300 s trong khi Z34 đã hạ xuống
30 s (chủ máy: "máy rang mà khoá 5 phút là ngu lắm") nên K2 / K3 báo lỗi giả."""
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

KQ = []
KHOA_S = int(re.search(r'local TK_KHOA_S = (\d+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lua_tai_khoan.lua'),
                                                         encoding='utf-8').read()).group(1))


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
    kiem('S1 bấm Start khi người 2 đăng nhập -> sự kiện 9000 + 10×16 + 2', rd(861) == 9162, rd(861))
    E.emu_write('W40001', [0])
    time.sleep(2)
    wr(958, 1)
    time.sleep(5)
    for _ in range(5):
        wr(955, 7777)
        time.sleep(2.5)
    t0 = time.time()
    kiem('K1 sai 5 lần -> khoá', rd(957) >= 5 and rd(959) == 2, (rd(957), rd(959)))
    time.sleep(KHOA_S * 0.4)
    con = rd(859)
    kiem('K2 giữa chừng (%d s) còn khoá, đồng hồ đếm lùi đúng' % round(KHOA_S * 0.4),
         rd(957) >= 5 and KHOA_S * 0.3 <= con <= KHOA_S * 0.7, con)
    wr(955, 2026)
    time.sleep(4)
    kiem('K3 giữa chừng PIN đúng vẫn bị chặn', rd(950) == 0, rd(950))
    while time.time() - t0 < KHOA_S + 8:
        time.sleep(2)
    kiem('K4 hết %d s: Lua tự mở khoá (bộ đếm 0, hết báo)' % KHOA_S, rd(957) == 0 and rd(959) == 0,
         (rd(957), rd(959), round(time.time() - t0)))
    wr(955, 2026)
    time.sleep(5)
    kiem('K5 sau khi tự mở: PIN đúng vào được', rd(950) == 1 and rd(952) == 1, (rd(950), rd(952)))
finally:
    E.emu_stop()
    print('KET QUA khoa that: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)
