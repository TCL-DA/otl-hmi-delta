# -*- coding: utf-8 -*-
"""09/10/2026 khuya (Z20) — thợ chạm vào các THANH MỨC Gas / Gió / Trống (bên dưới là ô nhập + nút ± của chủ xưởng; đèn / chữ
phủ lên KHÔNG chặn chạm): giá trị đặt $M36 / $M35 / $M34 không được đổi, không được bật bàn phím.
Gas để nguồn TAY (W40015 = 0) — lúc đó khoá cũ $933.0 (gas tự động) không giữ.
    python thu_tho_cham_an_emu.py <build> <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []
# (tên, ô $M, hàng y giữa): nút − (767), ô số (874), nút + (981)
HANG = (('Gas', 36, 189), ('Air', 35, 273), ('Drum', 34, 357))


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read(a, 1)['values'][0]


E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    E.emu_write('W40015', [0])                    # gas nguồn tay
    E.emu_write('$955', [1111])                   # thợ người 2
    time.sleep(5)
    kiem('C0 thợ đăng nhập', rd('$926') == 1, rd('$926'))
    truoc = {m: rd('$M%d' % m) for _, m, _ in HANG}
    for ten, m, y in HANG:
        for x in (981, 981, 767, 981):
            E.emu_tap(x, y)
            time.sleep(0.8)
        E.emu_tap(874, y)                         # ô số giữa: nếu mở được bàn phím là lỗi
        time.sleep(1.5)
        E.emu_shot('%s/cham_%s.png' % (RA, ten))
        E.emu_tap(727, 118)                       # nút X của bàn phím (nếu lỡ mở)
        time.sleep(1.0)
    sau = {m: rd('$M%d' % m) for _, m, _ in HANG}
    for ten, m, _ in HANG:
        kiem('C1 %s: thợ chạm thanh mức -> $M%d không đổi' % (ten, m), sau[m] == truoc[m], (truoc[m], sau[m]))
    # Settings của thợ: PC control (W40014) phải khoá; tách đá (W40010) thợ được dùng
    E.emu_tap(51, 557)
    time.sleep(2.5)
    pc0, td0 = rd('W40014'), rd('W40010')
    E.emu_tap(418, 158)                           # PC control
    time.sleep(1.5)
    E.emu_tap(418, 442)                           # Destoner
    time.sleep(1.5)
    E.emu_shot('%s/settings-tho.png' % RA)
    kiem('C3 thợ bấm PC control -> W40014 không đổi', rd('W40014') == pc0, (pc0, rd('W40014')))
    kiem('C4 thợ bấm Destoner -> W40010 đổi (được phép)', rd('W40010') != td0, (td0, rd('W40010')))
    E.emu_tap(418, 442)                           # trả tách đá về như cũ
    time.sleep(1.5)
    E.emu_tap(51, 43)                             # về màn vận hành
    time.sleep(2.5)
    E.emu_write('$958', [1])
    time.sleep(4)
    E.emu_write('$955', [2026])                   # chủ xưởng: nút ± vẫn chạy
    time.sleep(5)
    g0 = rd('$M36')
    E.emu_tap(981, 189)
    time.sleep(1.5)
    kiem('C2 chủ xưởng bấm Gas + -> $M36 tăng (khoá gộp không chặn chủ xưởng)', rd('$M36') > g0, (g0, rd('$M36')))
    E.emu_shot('%s/chu-xuong_gas.png' % RA)
finally:
    E.emu_stop()
    print('KET QUA cham an: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)
