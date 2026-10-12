# -*- coding: utf-8 -*-
"""Z35 — chụp màn Làm nóng (14) ở 5 trạng thái trên HMIApp: ghi giả W40040 (đang làm nóng), W40060 (có lửa), W40125 (%),
$849 (mồi lửa hỏng) rồi đọc lại $894 / $895 do macro tính.
    python chup_lam_nong_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
# (W40040 làm nóng, W40060 lửa, W40061 BT ×10, $849 hỏng, ảnh, $895 mong, $894 mong) — đích $M52 = 210: % = (BT-30)/(180)
CA = ((0, 0, 300, 0, 'b0_dung', 0, 0), (1, 0, 400, 0, 'b1_moi-lua', 1, 0), (1, 1, 1560, 0, 'b2_lam-nong', 2, 7),
      (1, 1, 2100, 0, 'b3_dat', 3, 10), (0, 0, 300, 1, 'b4_moi-hong', 4, 0))


def main():
    E.emu_start(build=BUILD, state='_chup_lam_nong', fresh_state=True, m_profile=True)
    time.sleep(22)
    dat = 0
    try:
        E.emu_write('$955', [2026])
        time.sleep(4.5)
        E.emu_tap(51, 557)
        time.sleep(2.2)
        E.emu_tap(173, 158)                      # Open preheat
        time.sleep(2.5)
        for lam, lua, pt, hong, ten, b_mong, o_mong in CA:
            E.emu_write('W40040', [lam])
            E.emu_write('W40060', [lua])
            E.emu_write('W40061', [pt])
            E.emu_write('$M52', [210])
            E.emu_write('$849', [hong])
            time.sleep(2.5)
            b, o = E.emu_read('$895', 1)['values'][0], E.emu_read('$894', 1)['values'][0]
            E.emu_shot('%s/%s.png' % (RA, ten))
            ok = (b, o) == (b_mong, o_mong)
            dat += ok
            print('%s %s: $895=%d $894=%d (mong %d / %d)' % ('DAT' if ok else 'LOI', ten, b, o, b_mong, o_mong), flush=True)
    finally:
        E.emu_stop()
        print('KET QUA lam nong: %d/%d dat' % (dat, len(CA)), flush=True)


if __name__ == '__main__':
    main()
