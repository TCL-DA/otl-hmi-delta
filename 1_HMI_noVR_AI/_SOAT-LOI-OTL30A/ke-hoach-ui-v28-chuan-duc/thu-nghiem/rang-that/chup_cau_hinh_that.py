# -*- coding: utf-8 -*-
"""Z55 — CHỤP MÀN PANEL THẬT ở mọi trạng thái của cấu hình máy để soi icon / bố cục (mỗi ảnh một kết nối VNC mới — E1).
    python chup_cau_hinh_that.py <thư mục ảnh> [vi|en]"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thu_cau_hinh_that as T  # noqa: E402

RA = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'vi'
os.makedirs(RA, exist_ok=True)
T.RA = RA


def anh(ten):
    time.sleep(1.5)
    T.chup('%s_%s' % (LANG, ten))
    print('chụp', ten, flush=True)


def main():
    if T.doc(0) != 0 or T.doc(1) != 0 or T.doc(59) != 0:
        raise SystemExit('máy không rảnh / đang có lửa — dừng')
    T.ghi(56, 1 if LANG == 'vi' else 0)                     # byte thấp W40057 = ngôn ngữ
    time.sleep(2)
    goc = T.M(62)
    try:
        T.ghi(955, 2026)
        time.sleep(5)
        # 1) chưa cấu hình: màn 2 dải đỏ + cảnh báo
        T.ghi_M(62, 0)
        time.sleep(3)
        T.man(2); anh('01_man2_chua_cau_hinh')
        T.ghi(1, 1); time.sleep(4); anh('02_man2_bao_422')
        # 2) màn 9 có ô Cấu hình, màn 36 các trạng thái
        T.man(9); anh('03_man9')
        T.cham(T.O_MO, 3); anh('04_man36_chua_cau_hinh')
        T.cham(T.CT['khoi'], 1.5); T.cham(T.CT['da'], 1.5); anh('05_man36_nhap')
        T.cham(T.O_MO, 2); anh('06_hop_xac_nhan')
        T.cham(T.YES, 3); anh('07_man36_da_luu')
        T.cham(T.CT['tron'], 1.5); T.cham(T.O_MO, 2); T.cham(T.YES, 3); anh('08_man36_tu_choi')
        T.cham(T.CT['tron'], 1.5)
        # 3) màn 2: bảng Phụ trợ có thiết bị khoá, nhóm gas khoá theo núm
        T.man(2); T.cham(T.NHOM_PT, 2); anh('09_phu_tro_khoa')
        T.cham(T.NHOM_PT, 2)
        T.ghi_M(62, T.BAN_THU | 1); time.sleep(3); anh('10_man2_num_khoa_gas')
        T.ghi_M(62, T.BAN_THU)
        # 4) công tắc I/O vẽ lại: màn 25 (vacuum), màn 1 (chọn), màn 9
        for s in (25, 1):
            T.man(s); anh('11_man%d_cong_tac' % s)
        # 5) công nhân: màn 9 không có ô Cấu hình
        T.ghi(955, 1111); time.sleep(5)
        T.man(9); anh('12_man9_cong_nhan')
    finally:
        T.ghi(1, 0)
        T.ghi_M(62, goc if goc else T.BAN_THU)
        T.ghi(955, 2026)
        time.sleep(3)
        T.man(2)


if __name__ == '__main__':
    main()
