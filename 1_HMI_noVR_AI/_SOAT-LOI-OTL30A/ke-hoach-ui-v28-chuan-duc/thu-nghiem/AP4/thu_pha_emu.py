# -*- coding: utf-8 -*-
"""Z38 — thẻ tiến trình mẻ (mốc + thanh giai đoạn) trên HMIApp: tính đúng khi đang rang, GIỮ số mẻ vừa rang sau khi xả (rang thật
LO47 10/10: 36 s sau xả, lúc đóng cửa xả, số bị xoá), không xoá khi cờ làm nóng bật / START nháy < 2 s, mẻ mới thật thì tính lại.
    python thu_pha_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []


def kiem(ten, dk, tt=''):
    KQ.append(bool(dk))
    print('%s %s — %s' % ('DAT' if dk else 'LOI', ten, tt), flush=True)


def W(a, v):
    E.emu_write('W%d' % a, [v])


def ra():
    return E.emu_read('$900', 11)['values']


def gio(T, de=(0, 0), fc=(0, 0), dev=(0, 0, 0)):
    for a, v in ((40068, T // 60), (40069, T % 60), (40074, de[0]), (40075, de[1]), (40077, fc[0]), (40078, fc[1]),
                 (40080, dev[0]), (40081, dev[1]), (40079, dev[2])):
        W(a, v)


def main():
    E.emu_start(build=BUILD, state='_thu_pha', fresh_state=True, m_profile=True)
    time.sleep(22)
    try:
        E.emu_write('$955', [2026])
        time.sleep(4.5)
        W(40001, 1)
        time.sleep(3.5)                                   # > 2 s: mẻ mới
        gio(150)
        time.sleep(2.5)
        v = ra()
        kiem('P1 đang Sấy 02:30: thanh 8 bước, Sấy 100 %', v[0:3] == [8, 8, 8] and v[5] == 100, v)
        E.emu_shot(RA + '/p1_say.png')
        gio(400, de=(4, 10))
        time.sleep(2.5)
        v = ra()
        kiem('P2 Maillard: Sấy 63 %, Maillard 02:30 · 38 %', v[5] == 63 and v[6:9] == [2, 30, 38], v)
        gio(620, de=(4, 10), fc=(8, 5), dev=(2, 15, 218))
        time.sleep(2.5)
        v3 = ra()
        kiem('P3 Phát triển: thanh 31 / 24 / 13, Sấy 40 %, Maillard 03:55 · 38 %', v3[0:3] == [31, 24, 13] and v3[5] == 40 and v3[6:9] == [3, 55, 38], v3)
        E.emu_shot(RA + '/p3_phat-trien.png')
        W(40001, 0)                                       # xả
        time.sleep(2.5)
        kiem('P4 sau xả: giữ nguyên số mẻ', ra() == v3, ra())
        E.emu_write('$680', [0] * 20)                     # board nạp lại ngày giờ hồ sơ: ghi đè $600..$809 (khe 12..15 trống = 0)
        time.sleep(2.5)
        kiem('P4b board ghi đè $680..$699 (đóng cửa xả / Làm mới hồ sơ): số mẻ vẫn giữ', ra() == v3, ra())
        W(40040, 1)                                       # cờ làm nóng bật + board ghi giờ làm nóng vào ô giờ rang
        gio(45, de=(4, 10), fc=(8, 5), dev=(2, 15, 218))
        time.sleep(2.5)
        kiem('P5 làm nóng sau mẻ: vẫn giữ số mẻ vừa rang', ra() == v3, ra())
        W(40040, 0)
        gio(0)
        W(40001, 1)                                       # START nháy 1 s rồi tắt
        time.sleep(1.0)
        W(40001, 0)
        time.sleep(2.0)
        kiem('P6 START nháy 1 s (giờ = 0): không xoá', ra() == v3, ra())
        E.emu_shot(RA + '/p6_giu-sau-xa.png')
        W(40001, 1)                                       # mẻ mới thật
        time.sleep(3.5)
        kiem('P7 mẻ mới (START ≥ 2 s, chưa nạp): số mẻ cũ đã xoá', ra() == [0] * 11, ra())
        gio(30)
        time.sleep(2.5)
        v = ra()
        kiem('P8 mẻ mới 00:30: thanh 2 bước, Sấy 100 %', v[0:3] == [2, 2, 2] and v[5] == 100, v)
        E.emu_shot(RA + '/p8_me-moi.png')
    finally:
        E.emu_stop()
        print('KET QUA the tien trinh: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
