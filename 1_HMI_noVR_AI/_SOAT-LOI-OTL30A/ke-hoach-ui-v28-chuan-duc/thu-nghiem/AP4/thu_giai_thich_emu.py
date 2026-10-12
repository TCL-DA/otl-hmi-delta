# -*- coding: utf-8 -*-
"""Z42 (10/10/2026) — 4 màn GIẢI THÍCH thông số cài đặt trên HMIApp, chạm thật.
Kiểm: từ mỗi trang thông số (5, 24, 25, 30) bấm 'Giải thích' tới đúng màn (32..35), 'Quay lại' về đúng trang vừa rời, 'Vận hành'
về màn 2 và trả $10 = 0, bấm Hồ sơ ở thanh dưới lúc màn giải thích đang mở thì nó đóng theo; chụp đủ EN + VI để soi chữ.
Màn đang mở đọc ở W40022.
    python thu_giai_thich_emu.py <build> <thư mục ảnh>"""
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
CAI_DAT, HO_SO = (51, 557), (151, 557)
THONG_SO = (666, 43)                    # màn 1 -> trang thông số 5
GT, HE_THONG, TRUOC, SAU = (410, 43), (508, 43), (599, 43), (683, 43)       # hàng đầu trang 5 / 24 / 25
LAI, VE = (683, 43), (51, 43)           # màn giải thích: Quay lại / Vận hành
GT_30, CAN_9 = (578, 43), (599, 43)     # trang 30: nút Giải thích · màn Hệ thống 9: nút sang trang 30


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read('$%d' % a, 1)['values'][0]


def man():
    return E.emu_read('W40022', 1)['values'][0]


def cham(o, cho=2.2):
    E.emu_tap(o[0], o[1])
    time.sleep(cho)


def chup(ten):
    E.emu_shot('%s/%s.png' % (RA, ten))


def vong(ngon):
    """Đi hết 4 trang + 4 màn giải thích, chụp ảnh với hậu tố ngôn ngữ. Trả danh sách (bước, màn đọc được)."""
    ra = []
    cham(CAI_DAT)
    cham(THONG_SO)
    ra.append(('mở trang 5', man()))
    chup('t05_%s' % ngon)
    for trang, gt in ((5, 32), (24, 33), (25, 34)):
        cham(GT)
        ra.append(('trang %d -> giải thích' % trang, man()))
        chup('g%d_%s' % (gt, ngon))
        cham(LAI)
        ra.append(('giải thích %d -> quay lại' % gt, man()))
        if trang != 25:
            cham(SAU)
            chup('t%02d_%s' % (24 if trang == 5 else 25, ngon))
    cham(HE_THONG)
    cham(CAN_9)
    ra.append(('màn 9 -> trang 30', man()))
    chup('t30_%s' % ngon)
    cham(GT_30)
    ra.append(('trang 30 -> giải thích', man()))
    chup('g35_%s' % ngon)
    cham(LAI)
    ra.append(('giải thích 35 -> quay lại', man()))
    return ra


def main():
    E.emu_start(build=BUILD, state='_thu_giai_thich', fresh_state=True, m_profile=True)
    time.sleep(22)
    try:
        E.emu_write('$955', [2026])                       # chủ xưởng
        time.sleep(4.5)
        ra = vong('en')
        mong = [5, 32, 5, 33, 24, 34, 25, 30, 35, 30]
        kiem('G1 EN: 4 trang thông số <-> 4 màn giải thích đúng cặp (5-32, 24-33, 25-34, 30-35), Quay lại về đúng trang',
             [m for _, m in ra] == mong, ra)
        cham(GT_30)
        cham(VE)
        kiem('G2 trên màn giải thích bấm Vận hành -> về màn 2, $10 = 0', man() == 2 and rd(10) == 0, (man(), rd(10)))
        cham(CAI_DAT)
        cham(THONG_SO)
        cham(GT)
        truoc = man()
        cham(HO_SO, cho=3.0)
        chup('g_dong-theo-ho-so')
        kiem('G3 màn giải thích đang mở, bấm Hồ sơ ở thanh dưới -> sang Hồ sơ (6), $10 = 0', truoc == 32 and man() == 6 and rd(10) == 0,
             (truoc, man(), rd(10)))
        cham(CAI_DAT)
        kiem('G4 từ Hồ sơ bấm Cài đặt MỘT lần -> mở lại bình thường (màn giải thích không còn kẹt)', man() == 1 and rd(10) == 1,
             (man(), rd(10)))
        cham((328, 43))                                   # Tiếng Việt: công tắc VI trên màn Cài đặt đang mở
        cham(CAI_DAT)                                     # ($M1535 không ghi được qua TCP — bảng TCP không phơi ô đó)
        ra = vong('vi')
        kiem('G5 VI: đi lại đủ vòng, đúng cặp màn', [m for _, m in ra] == mong, ra)
        cham(VE)
    finally:
        try:
            E.emu_stop()
        except Exception:  # noqa: BLE001
            pass
        json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA giai thich: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
