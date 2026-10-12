# -*- coding: utf-8 -*-
"""Z40 (10/10/2026) — khối ô nội bộ đã dời $600..$699 -> $820..$919, kiểm trên HMIApp:
  K1 ô đánh dấu $819 = 820 (web 6081 / lò ảo / công cụ đọc TCP dựa vào ô này để chọn khối)
  K2 macro đồng hồ chép số liệu board vào KHỐI MỚI ($821 = BT W40061, $822 = ET W40062, $848 = START W40001)
  K3 board ghi đè vùng cũ $600..$699 (bảng ngày giờ 30 hồ sơ): khối mới KHÔNG đổi; và HMI không còn ghi gì vào vùng cũ
     (giá trị board ghi còn nguyên sau 3 s -> màn Hồ sơ hết ngày giờ rác)
  K4 người đang đăng nhập nằm ở $839 (web đọc), không còn ở $619
    python thu_khoi_820_emu.py <build> <thư mục ảnh>"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []
RAC = 7777


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a, n=1):
    v = E.emu_read('$%d' % a, n)['values']
    return v[0] if n == 1 else v


def main():
    E.emu_start(build=BUILD, state='_thu_khoi_820', fresh_state=True, m_profile=True)
    time.sleep(22)
    try:
        kiem('K1 ô đánh dấu $819 = 820', rd(819) == 820, rd(819))
        E.emu_write('$955', [2026])                       # chủ xưởng (người 1)
        time.sleep(4.5)
        E.emu_write('W40061', [1557])
        E.emu_write('W40062', [2011])
        E.emu_write('W40001', [0])
        time.sleep(2.5)
        v = (rd(821), rd(822), rd(848))
        kiem('K2 macro chép số liệu board vào khối mới: $821 = BT 1557, $822 = ET 2011, $848 = START 0', v == (1557, 2011, 0), v)
        truoc = rd(820, 28)
        E.emu_write('$600', [RAC] * 100)                  # board nạp bảng ngày giờ 30 hồ sơ đè lên $600..$699
        time.sleep(3.0)
        sau, cu = rd(820, 28), rd(600, 100)
        kiem('K3a board ghi đè $600..$699: khối mới $820..$847 không đổi', sau == truoc and sau[1] == 1557, (truoc[:4], sau[:4]))
        kiem('K3b HMI không còn ghi gì vào vùng cũ: 100 ô $600..$699 còn nguyên giá trị board ghi sau 3 s',
             cu == [RAC] * 100, [(600 + i, x) for i, x in enumerate(cu) if x != RAC][:8])
        kiem('K4 người đang đăng nhập ở $839 = 1 (chủ xưởng)', rd(839) == 1, rd(839))
        E.emu_tap(151, 557)                               # màn Hồ sơ (chụp để soi)
        time.sleep(2.5)
        E.emu_shot(RA + '/k5_ho-so.png')
    finally:
        try:
            E.emu_stop()
        except Exception:  # noqa: BLE001
            pass
        json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA khoi 820: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
