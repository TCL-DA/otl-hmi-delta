# -*- coding: utf-8 -*-
"""R0 mục 7.2 (14/10/2026) — 5 CẤU HÌNH ĐẠI DIỆN trên PANEL + BOARD THẬT (bàn thử, không tải). HMI LO89 + firmware MachineOpt.h.
Pha A (bài này): ghi $M62 từng cấu hình (máy đứng yên, đăng nhập Chuyên gia), kiểm board CHỐT + gương $461 đúng bit + không mã 423,
chụp màn 2 / bảng Phụ trợ / màn 36. Cấu hình có thiết bị RS485 bàn thử KHÔNG có (biến tần gió ID 5, relay ngoài ID 7): bấm gas
10 s, ghi lại mã board trả — chỉ để biết, không tính đạt / lỗi (bàn thử thiếu thiết bị, máy thật thì có).
Cuối bài trả về cấu hình bàn thử 34496 (30 kg + đốt khói + tách đá).
    python thu_5_cau_hinh.py <thư mục ảnh>"""
import sys
import time

import thu_cau_hinh_that as T

S30 = 0x8000 | (3 << 6)
CAU_HINH = [  # tên, $M62, có thiết bị RS485 bàn thử không có
    ('C1_tat_ca_tat', S30, False),
    ('C2_tat_ca_bat_VR3', S30 | 0x0001 | 0x0002 | 0x0004 | 0x0008 | 0x0010 | 0x0020 | 0x0200 | 0x0400 | 0x0800, True),
    ('C3_VR2', S30 | 0x0001, False),
    ('C4_loader_khong_can', S30 | 0x0008, False),
    ('C5_loader_can_relay', S30 | 0x0008 | 0x0010 | 0x0020, True),
]


def b(v, n):
    return (v >> n) & 1


def guong(m):
    """Cùng công thức Lua cauHinh() ($461)."""
    cf = b(m, 15)
    co = lambda n: cf * b(m, n)  # noqa: E731
    return (cf + 2 * co(2) + 4 * co(3) + 8 * co(4) + 16 * co(0) + 32 * co(0) * co(1) + 64 * co(9) + 128 * co(10)
            + 256 * co(11) + 512 * co(5))


def main():
    print('Trước bài: $M62 =', T.M(62), '| W40041 =', T.doc(40), '| START =', T.doc(0), '| gas =', T.doc(1), flush=True)
    if T.doc(0) != 0 or T.doc(1) != 0:
        raise SystemExit('máy KHÔNG rảnh (START / gas đang bật) — dừng, không thử')
    T.ghi(955, 2026)                                   # đăng nhập Chuyên gia (PIN mặc định bàn thử)
    time.sleep(5)
    try:
        for ten, v, thieu in CAU_HINH:
            T.ghi_M(62, v)
            ok = T.cho_dk(lambda: T.doc(461) == guong(v), 8)
            T.kiem('%s: $M62 = %d, gương $461 = %d' % (ten, v, guong(v)), ok and T.M(62) == v, (T.M(62), T.doc(461)))
            T.kiem('%s: board không từ chối (W40041 != 423)' % ten, T.doc(40) != 423, T.doc(40))
            T.kiem('%s: khoá gộp gas $464 = %d (núm gas + gió)' % (ten, b(v, 0)), T.doc(464) == b(v, 0), T.doc(464))
            T.kiem('%s: khoá gộp trống $466 = %d (núm trống)' % (ten, b(v, 0) & b(v, 1)), T.doc(466) == (b(v, 0) & b(v, 1)),
                   T.doc(466))
            T.man(2)
            T.chup(ten + '_man2')
            T.cham(T.NHOM_PT, 2)
            T.chup(ten + '_phu_tro')
            T.cham(T.NHOM_PT, 2)
            T.man(36)
            T.chup(ten + '_man36')
            T.man(2)
            if thieu:
                T.ghi(1, 1)
                time.sleep(10)
                print('   (bàn thử thiếu thiết bị RS485) bấm gas 10 s: gas $1 = %s, W40041 = %s' % (T.doc(1), T.doc(40)),
                      flush=True)
                T.ghi(1, 0)
                time.sleep(3)
    finally:
        T.ghi(1, 0)
        T.ghi_M(63, 0)
        T.ghi_M(62, T.BAN_THU)
        time.sleep(4)
        print('Sau bài: $M62 =', T.M(62), '| $461 =', T.doc(461), '| W40041 =', T.doc(40), flush=True)
    print('KET QUA thu_5_cau_hinh pha A: %d/%d dat' % (sum(T.KQ), len(T.KQ)), flush=True)


if __name__ == '__main__':
    main()
