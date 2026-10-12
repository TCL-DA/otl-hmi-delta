# -*- coding: utf-8 -*-
"""10/10/2026 — Z33 màn phông 26 dưới Cài đặt: kiểm điều hướng trên HMIApp bằng chạm thật.
Dấu nhận màn (ảnh chụp): điểm (150, 15) trắng = màn vận hành 2 (thẻ đầu màn), xám = Cài đặt / Tài khoản; ô Cài đặt của dock
(51, 530) sáng = mục Cài đặt đang mở.
    python thu_phong_emu.py <build> <thư mục ảnh>"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402
from PIL import Image  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read('$%d' % a, 1)['values'][0]


def wr(a, v):
    E.emu_write('$%d' % a, [v])


def cham(x, y, cho=2.2):
    E.emu_tap(x, y)
    time.sleep(cho)


def man(ten):
    """('van-hanh' | 'xam' | 'khac', ô Cài đặt dock đang mở?). Z43 V7 (11/10): đã BỎ vạch đỏ tiêu đề thẻ (chủ máy cấm) và mục dock
    đang mở = ĐẢO MÀU than đá -> 'xam' (Cài đặt / Tài khoản) = ô Cài đặt dock đang mở; nền ô lấy ở góc dưới trái (14, 586), tránh icon."""
    p = '%s/%s.png' % (RA, ten)
    E.emu_shot(p)
    im = Image.open(p).convert('RGB')
    a = im.getpixel((150, 15))
    o = im.getpixel((14, 586))
    mo = max(o) < 120
    loai = 'xam' if mo else ('van-hanh' if min(a) >= 245 else 'khac')
    return loai, mo


def dang_nhap(pin):
    wr(955, pin)
    time.sleep(4.5)


def main():
    E.emu_start(build=BUILD, state='_thu_phong', fresh_state=True, m_profile=True)
    time.sleep(22)
    try:
        dang_nhap(2026)
        kiem('N0 chủ xưởng vào -> màn vận hành', man('n0_van-hanh') == ('van-hanh', False), man('n0b'))
        cham(51, 557)
        kiem('N1 bấm Cài đặt -> mở Cài đặt ($10 = 1), ô Cài đặt dock đảo màu (đang mở)', rd(10) == 1 and man('n1_cai-dat') == ('xam', True),
             (rd(10), man('n1b')))
        cham(475, 43)
        kiem('N2 bấm Tài khoản -> màn Tài khoản (vẫn trên phông)', man('n2_tai-khoan')[0] == 'xam', man('n2b'))
        cham(51, 43)
        kiem('N3 bấm Vận hành -> về màn 2, $10 = 0', rd(10) == 0 and man('n3_ve')[0] == 'van-hanh', (rd(10), man('n3b')))
        cham(51, 557)
        cham(51, 557)
        kiem('N4 bấm Cài đặt 2 lần (mở rồi tắt) -> về màn 2, $10 = 0', rd(10) == 0 and man('n4_tat')[0] == 'van-hanh',
             (rd(10), man('n4b')))
        cham(51, 557)
        cham(151, 557)
        kiem('N5 đang Cài đặt bấm Hồ sơ -> sang Hồ sơ, $10 = 0', rd(10) == 0 and man('n5_ho-so')[0] != 'xam', (rd(10), man('n5b')))
        cham(51, 557)
        kiem('N6 từ Hồ sơ bấm Cài đặt MỘT lần -> mở ngay', rd(10) == 1 and man('n6_cai-dat')[0] == 'xam', (rd(10), man('n6b')))
        cham(251, 557)
        kiem('N7 đang Cài đặt bấm Cảnh báo -> sang màn cảnh báo, $10 = 0', rd(10) == 0 and man('n7_canh-bao')[0] != 'xam',
             (rd(10), man('n7b')))
        cham(51, 557)
        cham(51, 43)
        kiem('N8 Cảnh báo -> Cài đặt -> Vận hành: về màn 2', man('n8_ve')[0] == 'van-hanh', man('n8b'))
        cham(51, 557)
        cham(475, 43)
        cham(640, 43, cho=4.5)                    # Đăng xuất trên màn Tài khoản
        kiem('N9 đăng xuất từ Tài khoản (trên phông) -> màn đăng nhập', rd(950) == 0 and man('n9_dang-nhap')[0] == 'khac',
             (rd(950), man('n9b')))
        dang_nhap(1111)
        kiem('N10 công nhân vào -> màn vận hành (màn thợ)', man('n10_tho')[0] == 'van-hanh', man('n10b'))
        cham(51, 557)
        kiem('N11 công nhân bấm Cài đặt -> mở trên phông', rd(10) == 1 and man('n11_cai-dat-tho')[0] == 'xam', (rd(10), man('n11b')))
        cham(51, 43)
        kiem('N12 công nhân bấm Vận hành -> về màn thợ', rd(10) == 0 and man('n12_ve-tho')[0] == 'van-hanh', (rd(10), man('n12b')))
    finally:
        try:
            E.emu_stop()
        except Exception:  # noqa: BLE001
            pass
        json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA phong cai dat: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
