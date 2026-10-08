# -*- coding: utf-8 -*-
"""08/10/2026 — GĐ0 kế hoạch tài khoản (T-ACC-01): đăng nhập được trên HMIApp bằng hộp Login của Delta không? CHỈ ĐO, bản AP4I gốc.
Lượt 'phim': mở hộp Login (chạm 15:4), chạm ô Password -> chụp bàn phím ảo để lấy toạ độ phím.
Lượt 'thu' <x,y;...> : gõ theo danh sách toạ độ, bấm OK, rồi chạm 6:140 "Xoá hồ sơ" (cấp 2) -> W40022 = 8 nghĩa là đã đủ cấp.
    python thi_nghiem_acc1_dang_nhap.py phim
    python thi_nghiem_acc1_dang_nhap.py thu "x,y;x,y;..." "okx,oky" """
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402

RA = HERE + '/kiem-H/acc1'
BAN = json.load(open(HERE + '/dung_AP4I.json', encoding='utf-8'))['ban']
CHO_PHIM = 0.25                                      # giây / phím bàn phím ảo — chủ máy 08/10: gõ nhanh gấp đôi (cũ 0,5 s)
O_MK = (630, 363)                                    # ô Password của hộp Login (đo trên ảnh T-ACC-00)


def mo(KB, C):
    b = KB.t_exact.dpa_build(BAN)
    C.STATE = KB.T3.STATE
    C.bat(b['build'])
    KB.man(15, 2.5)
    C.cham(512, 325, cho=2.0)                        # 15:4 Chạm để đăng nhập (cấp 1) -> hộp Login


def phim():
    C = KB.C
    os.makedirs(RA, exist_ok=True)
    try:
        mo(KB, C)
        C.chup(RA, '1_hop_login')
        C.cham(*O_MK, cho=2.0)
        C.chup(RA, '2_ban_phim')
    finally:
        C.tat()


def thu(phims, ok, truoc='', ten='thu'):
    """truoc: các chạm trên hộp Login TRƯỚC khi mở bàn phím ô Password (vd ô 'Security Login')."""
    C = KB.C
    os.makedirs(RA, exist_ok=True)
    kq = {'lan': ten, 'truoc': truoc}
    try:
        mo(KB, C)
        for p in [q for q in truoc.split(';') if q]:
            x, y = (int(v) for v in p.split(','))
            C.cham(x, y, cho=1.0)
        C.chup(RA, '%s_2_truoc_mk' % ten)
        C.cham(*O_MK, cho=2.0)
        for p in phims.split(';'):
            x, y = (int(v) for v in p.split(','))
            C.cham(x, y, cho=CHO_PHIM)
        C.chup(RA, '%s_3_da_go' % ten)
        x, y = (int(v) for v in ok.split(','))
        C.cham(x, y, cho=2.0)
        C.chup(RA, '%s_4_sau_ok' % ten)
        KB.man(6, 2.5)
        C.cham(873, 449, cho=2.0)                    # 6:140 Xoá hồ sơ, cấp 2
        kq['w22_sau_cham_xoa'] = KB.w22()
        C.chup(RA, '%s_5_cham_xoa' % ten)
    finally:
        C.tat()
    kq['dang_nhap_du_cap_2'] = kq.get('w22_sau_cham_xoa') == 8
    json.dump(kq, open(RA + '/ket-qua_%s.json' % ten, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    if sys.argv[1] == 'phim':
        phim()
    else:
        thu(*sys.argv[2:])
