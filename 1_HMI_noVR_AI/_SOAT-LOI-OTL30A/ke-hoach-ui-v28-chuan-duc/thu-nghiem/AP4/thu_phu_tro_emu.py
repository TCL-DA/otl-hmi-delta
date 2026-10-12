# -*- coding: utf-8 -*-
"""Z41 (10/10/2026) — ô nhóm 'Phụ trợ' + bảng 3 công tắc trên HMIApp, chạm thật.
Kiểm: mở / đóng bằng ô nhóm ($811), ba công tắc ghi đúng word board (Hút liệu W40006 · Buồng đốt khói W40012 · Tách đá W40010),
nền bảng CHẮN CHẠM (chạm vào hàng tiêu đề / khe của bảng không lọt xuống nút Manual / Bắt đầu mẻ nằm dưới), ba khối trạng thái
trên ô nhóm đúng thiết bị, bảng theo sang màn Hồ sơ, ô nhóm ở màn phông (đang Cài đặt) đưa về Vận hành rồi mở bảng, thợ dùng được.
    python thu_phu_tro_emu.py <build> <thư mục ảnh>"""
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
O_NHOM = (964, 557)
THE = {'hut': (604, 469), 'khoi': (770, 469), 'da': (936, 469)}
W_TB = {'hut': 40006, 'khoi': 40012, 'da': 40010}
KHOI = {'hut': (948, 536), 'khoi': (966, 536), 'da': (984, 536)}       # tâm ba khối trạng thái trên ô nhóm
NEN_BANG = (522, 470)                   # lề trái của bảng (không chữ, không thẻ): XÁM ĐÁ #E7E5E4 khi bảng mở (Z43 V7; đóng = đồ thị trắng)


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read('$%d' % a, 1)['values'][0]


def wr(a, v):
    E.emu_write('$%d' % a, [v])


def W(n):
    return E.emu_read('W%d' % n, 1)['values'][0]


def cham(x, y, cho=1.6, giu=80):
    E.emu_tap(x, y, hold_ms=giu)
    time.sleep(cho)


def chup(ten):
    p = '%s/%s.png' % (RA, ten)
    E.emu_shot(p)
    return Image.open(p).convert('RGB')


def do(px):
    r, g, b = px
    return r > 170 and g < 90 and b < 90


def nen_bang(px):
    """Z43 V7 (11/10): lề bảng Phụ trợ = xám đá #E7E5E4 (bộ áo cũ: đen nhám)."""
    return max(abs(a - b) for a, b in zip(px, (231, 229, 228))) <= 8


def toi(px):
    return max(px) < 70


def tb():
    return {k: W(n) for k, n in W_TB.items()}


def main():
    E.emu_start(build=BUILD, state='_thu_phu_tro', fresh_state=True, m_profile=True)
    time.sleep(22)
    try:
        wr(955, 2026)                                     # chủ xưởng
        time.sleep(4.5)
        im = chup('p0_dong')
        kiem('P0 vào màn vận hành: bảng đóng ($811 = 0), ba khối trạng thái rỗng (không đỏ)',
             rd(811) == 0 and not any(do(im.getpixel(KHOI[k])) for k in KHOI), (rd(811), [im.getpixel(KHOI[k]) for k in KHOI]))
        che_do0, start0 = W(40023), W(40001)
        cham(*O_NHOM)
        im = chup('p1_mo')
        kiem('P1 chạm ô nhóm -> bảng mở ($811 = 1), nền bảng xám đá, ô nhóm thành ô "Đóng" đảo màu than đá',
             rd(811) == 1 and nen_bang(im.getpixel(NEN_BANG)) and max(im.getpixel((930, 585))) < 120,
             (rd(811), im.getpixel(NEN_BANG), im.getpixel((930, 585))))
        for k, ten in (('hut', 'Hút liệu W40006'), ('khoi', 'Buồng đốt khói W40012'), ('da', 'Tách đá W40010')):
            cham(*THE[k])
            v1 = tb()
            cham(*THE[k])
            v0 = tb()
            kiem('P2 công tắc %s: chạm bật = 1, chạm lại = 0, hai thiết bị kia không đổi' % ten,
                 v1 == dict({x: 0 for x in W_TB}, **{k: 1}) and v0 == {x: 0 for x in W_TB}, (v1, v0))
        cham(*THE['hut'])
        cham(*THE['da'])
        im = chup('p3_hut+da-bat')
        kiem('P3 bật Hút liệu + Tách đá: thẻ có rãnh công tắc đỏ (I), thẻ Buồng đốt khói xám (O)',
             tb() == {'hut': 1, 'khoi': 0, 'da': 1} and do(im.getpixel((620, 483))) and not do(im.getpixel((786, 483)))
             and do(im.getpixel((952, 483))), (tb(), im.getpixel((620, 483)), im.getpixel((786, 483)), im.getpixel((952, 483))))
        # nền bảng chắn chạm: hàng tiêu đề của bảng nằm đè lên nửa trên nút Manual (733..844 × 406..476) và Bắt đầu mẻ (858..1016)
        cham(790, 418)
        cham(930, 418, giu=1600)
        cham(853, 469)                                    # khe giữa thẻ 2 và thẻ 3
        kiem('P4 chạm hàng tiêu đề / khe của bảng (đè lên nút Manual + Bắt đầu mẻ, kể cả giữ 1,6 s): không lọt xuống dưới',
             W(40023) == che_do0 and W(40001) == start0 and tb() == {'hut': 1, 'khoi': 0, 'da': 1} and rd(811) == 1,
             (W(40023), W(40001), tb(), rd(811)))
        cham(*O_NHOM)
        im = chup('p5_dong-co-khoi')
        kiem('P5 đóng bảng ($811 = 0): ô nhóm hiện khối 1 và 3 ĐỎ (Hút liệu, Tách đá đang chạy), khối 2 rỗng',
             rd(811) == 0 and do(im.getpixel(KHOI['hut'])) and not do(im.getpixel(KHOI['khoi'])) and do(im.getpixel(KHOI['da'])),
             (rd(811), [im.getpixel(KHOI[k]) for k in ('hut', 'khoi', 'da')]))
        cham(*THE['hut'])                                 # bảng đóng: chỗ thẻ Hút liệu là đồ thị của màn (không có nút nào)
        kiem('P6 bảng đóng: chạm vào chỗ công tắc cũ KHÔNG đổi thiết bị', tb() == {'hut': 1, 'khoi': 0, 'da': 1}, tb())
        cham(*O_NHOM)
        cham(151, 557, cho=2.5)                           # sang Hồ sơ khi bảng đang mở
        im = chup('p7_ho-so-bang-mo')
        cham(*THE['khoi'])
        kiem('P7 sang màn Hồ sơ: bảng vẫn mở, công tắc Buồng đốt khói bật được ở đó',
             W(40022) == 6 and rd(811) == 1 and nen_bang(im.getpixel(NEN_BANG)) and tb() == {'hut': 1, 'khoi': 1, 'da': 1},
             (W(40022), rd(811), im.getpixel(NEN_BANG), tb()))
        cham(*THE['khoi'])
        cham(*THE['hut'])
        cham(*THE['da'])
        cham(*O_NHOM)
        cham(51, 557, cho=2.5)                            # Cài đặt (màn phông 26 + màn phụ 1)
        im = chup('p8_cai-dat')
        v = (rd(10), rd(811))
        cham(*O_NHOM, cho=3.0)
        im2 = chup('p8_ve-van-hanh-bang-mo')
        kiem('P8 đang Cài đặt chạm ô nhóm -> đóng Cài đặt ($10 = 0), về màn vận hành 2, bảng mở',
             v == (1, 0) and rd(10) == 0 and rd(811) == 1 and W(40022) == 2 and nen_bang(im2.getpixel(NEN_BANG)),
             (v, rd(10), rd(811), W(40022), im2.getpixel(NEN_BANG)))
        cham(*O_NHOM)
        cham(51, 557, cho=2.5)                            # Tiếng Việt: Cài đặt -> công tắc VI -> đóng Cài đặt
        cham(328, 43, cho=2.0)                            # ($M1535 không ghi được qua TCP — bảng TCP không phơi ô đó)
        cham(51, 557, cho=2.5)
        cham(*O_NHOM)
        cham(*THE['khoi'])
        chup('p9_vi_mo')
        cham(*THE['khoi'])
        cham(*O_NHOM)
        chup('p9_vi_dong')
        kiem('P9 tiếng Việt: mở / bật / tắt / đóng bình thường', tb() == {'hut': 0, 'khoi': 0, 'da': 0} and rd(811) == 0, (tb(), rd(811)))
        # thợ: đăng xuất (Cài đặt -> Tài khoản -> Đăng xuất) rồi vào bằng PIN công nhân
        cham(51, 557, cho=2.5)
        cham(475, 43, cho=2.5)
        cham(640, 43, cho=4.5)
        wr(955, 1111)
        time.sleep(4.5)
        cham(*O_NHOM)
        cham(*THE['da'])
        im = chup('p10_tho_mo')
        kiem('P10 công nhân: mở bảng và bật Tách đá được (không khoá với thợ)', rd(926) == 1 and rd(811) == 1 and W(40010) == 1,
             (rd(926), rd(811), W(40010)))
        cham(*THE['da'])
        cham(*O_NHOM)
    finally:
        try:
            E.emu_stop()
        except Exception:  # noqa: BLE001
            pass
        json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA phu tro: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
