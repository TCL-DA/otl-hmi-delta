# -*- coding: utf-8 -*-
"""07/10/2026: mẻ NGẮN ~90 s để thử bộ ghi lưu USB (T-B6U): Start -> Charge -> BT tụt/lên -> Drop, chụp đồ thị.
Đặt nhiệt nạp $M23 = 0 để Start đi thẳng tới chờ Charge (bấm tay)."""
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
import kiem_panel_g as k  # noqa: E402
import me_rang_that as M  # noqa: E402

bt = M.BT()
p = k.Panel()


def cham(ten):
    x, y = k.tam(M.NUT[ten])
    p.c.mouseMove(x, y)
    time.sleep(0.2)
    p.c.mouseDown(1)
    time.sleep(0.3)
    p.c.mouseUp(1)
    print(time.strftime('%H:%M:%S'), 'CHẠM', ten, flush=True)


M.ghi_m(23, 0)
while abs(bt.cur - 190) > 0.05:
    bt.toi(190)
cham('start')
time.sleep(6)
cham('charge')
duong = [(0, 190), (25, 120), (40, 110), (90, 140)]
t0 = time.time()
while time.time() - t0 < 90:
    t = time.time() - t0
    for (a, x), (b, y) in zip(duong, duong[1:]):
        if t <= b:
            bt.toi(x + (y - x) * (t - a) / (b - a))
            break
    time.sleep(0.3)
p.chup('ngan_truoc_drop')
cham('drop')
time.sleep(15)
p.chup('ngan_sau_drop')
print(time.strftime('%H:%M:%S'), 'XONG $600..$616 =', k.doc(600, 17), flush=True)
p.tat()
