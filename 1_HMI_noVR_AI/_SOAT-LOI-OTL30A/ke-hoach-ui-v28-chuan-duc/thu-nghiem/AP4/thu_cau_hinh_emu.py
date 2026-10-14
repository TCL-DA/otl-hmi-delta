# -*- coding: utf-8 -*-
"""Z55 (13/10/2026) — CẤU HÌNH MÁY trên TRỌN HỆ: HMIApp (bản có Z55) + BOARD ẢO chạy firmware thật (MachineOpt.h, $M62 / $M63).
Chạm thật như chủ xưởng / công nhân. Máy bắt đầu CHƯA cấu hình ($M62 = 0).
  K1 chưa cấu hình: gương $461 = 0, bấm gas -> board trả nút về 0 + mã 422
  K2 màn 9 -> ô 'Cấu hình' -> màn 36
  K3 bật 7 công tắc (vacuum, loader, cân, relay, tay đảo riêng, đốt khói, tách đá) -> nháp chưa lưu ($462.0)
  K4 Lưu + Yes -> $M62 = 36604, $462 = đã lưu, gương $461 đúng bit; board nhận: bấm gas giữ được
  K5 bỏ relay ngoài mà giữ tay đảo riêng -> Lưu -> từ chối ($462.2), $M62 giữ nguyên
  K6 công nhân: ô 'Cấu hình' màn 9 ẩn; công tắc màn 36 bị khoá (nháp không đổi)
  K7 thiết bị không lắp: bỏ tách đá -> công tắc Tách đá bảng Phụ trợ khoá (W40010 giữ 0)
  K8 núm vặn: có núm gas + gió -> nút + gas khoá ($M36 không đổi); $M63 = 1 -> nút + ăn
    python thu_cau_hinh_emu.py <bản biên dịch> <thư mục ảnh>"""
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
YES = (448, 368)
O_MO = (410, 43)                          # ô 'Cấu hình' màn 9 / nút 'Lưu' màn 36 (cùng chỗ 368..452 × 8..78)
CT = {'vac': (419, 166), 'loader': (760, 166), 'can': (78, 308), 'relay': (419, 308), 'tron': (760, 308),
      'khoi': (78, 450), 'da': (419, 450), 'hmi': (760, 450), 'num': (78, 158), 'num_trong': (236, 158)}
O_NHAP = {'vac': 452, 'loader': 453, 'can': 454, 'relay': 455, 'khoi': 456, 'da': 457, 'tron': 458, 'num': 450, 'num_trong': 451}
NHOM_PT, THE_DA = (964, 557), (936, 469)
GAS_CONG = (981, 189)                     # nút + gas màn 2 (946..1016 × 154..224)


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read(a if isinstance(a, str) else '$%d' % a, 1)['values'][0] & 0xFFFF     # ô word đọc ra số có dấu


def wr(a, v):
    E.emu_write(a if isinstance(a, str) else '$%d' % a, [v])


def cham(xy, cho=1.6):
    E.emu_tap(xy[0], xy[1], hold_ms=80)
    time.sleep(cho)


def man(n, cho=2.0):
    E.emu_screen(n)
    time.sleep(cho)


def cho_dk(dk, giay):
    t = time.time()
    while time.time() - t < giay:
        if dk():
            return True
        time.sleep(0.25)
    return False


def main():
    prof = json.load(open('F:/Project/112_Quanly/mcp-dpa/emu/m_profile_30kg.json', encoding='utf-8'))
    prof['62'], prof['63'] = 0, 0
    pj = os.path.join(RA, 'm_profile_chua_cau_hinh.json')
    json.dump(prof, open(pj, 'w', encoding='utf-8'))
    E.emu_start(build=BUILD, state='_thu_cau_hinh', fresh_state=True, m_profile=pj, firmware=True)
    time.sleep(25)
    try:
        wr(955, 2026)                                     # chủ xưởng
        time.sleep(5)
        # K1
        kiem('K1 chưa cấu hình: gương $461 = 0', rd(461) == 0, rd(461))
        wr('W40002', 1)
        kiem('K1 bấm gas khi chưa cấu hình -> board trả nút về 0', cho_dk(lambda: rd('W40002') == 0, 6), rd('W40002'))
        kiem('K1 mã 422 hiện', cho_dk(lambda: rd('W40041') == 422, 6), rd('W40041'))
        E.emu_shot(os.path.join(RA, 'k1_man2_chua_cau_hinh.png'))
        # K2
        man(2); man(9)
        cham(O_MO, 2.5)
        kiem('K2 màn 9 -> ô Cấu hình -> màn 36', rd('W40022') == 36, rd('W40022'))
        # K3
        for k_ in ('vac', 'loader', 'can', 'relay', 'tron', 'khoi', 'da'):
            cham(CT[k_], 1.2)
        nhap = {k_: rd(O_NHAP[k_]) for k_ in O_NHAP}
        kiem('K3 bảy công tắc ghi nháp = 1, núm = 0',
             all(nhap[k_] == 1 for k_ in ('vac', 'loader', 'can', 'relay', 'tron', 'khoi', 'da')) and nhap['num'] == 0 and nhap['num_trong'] == 0, nhap)
        kiem('K3 dòng "Chưa lưu" ($462.0 = 1), $M62 vẫn 0', rd(462) % 2 == 1 and rd('$M62') == 0, (rd(462), rd('$M62')))
        E.emu_shot(os.path.join(RA, 'k3_man36_nhap.png'))
        # K4
        cham(O_MO, 1.5); cham(YES, 2.5)
        m62 = rd('$M62')
        kiem('K4 Lưu: $M62 = 36604', m62 == 36604, m62)
        kiem('K4 dòng "Đã lưu" ($462 = 2)', rd(462) == 2, rd(462))
        kiem('K4 gương $461 = 0x3CF (đã cấu hình, vacuum, loader, cân, đốt khói, tách đá, tay đảo, relay)', rd(461) == 0x3CF, hex(rd(461)))
        time.sleep(2)
        wr('W40002', 1)
        time.sleep(3)
        kiem('K4 board nhận cấu hình: bấm gas giữ được', rd('W40002') == 1, rd('W40002'))
        wr('W40002', 0)
        E.emu_shot(os.path.join(RA, 'k4_man36_da_luu.png'))
        # K5
        cham(CT['relay'], 1.2)
        cham(O_MO, 1.5); cham(YES, 2.5)
        kiem('K5 tay đảo riêng không relay ngoài -> từ chối ($462.2), $M62 giữ', (rd(462) >> 2) & 1 == 1 and rd('$M62') == 36604,
             (rd(462), rd('$M62')))
        cham(CT['relay'], 1.2)                            # trả lại như cũ
        # K7 (còn là chủ xưởng): bỏ tách đá -> lưu -> công tắc Tách đá bảng Phụ trợ khoá
        cham(CT['da'], 1.2)
        cham(O_MO, 1.5); cham(YES, 2.5)
        kiem('K7 lưu bỏ tách đá: $M62 = 36604 - 1024', rd('$M62') == 36604 - 1024, rd('$M62'))
        man(2)
        cham(NHOM_PT, 1.5)
        cham(THE_DA, 1.8)
        kiem('K7 công tắc Tách đá bị khoá (W40010 giữ 0)', rd('W40010') == 0, rd('W40010'))
        E.emu_shot(os.path.join(RA, 'k7_phu_tro_khoa_tach_da.png'))
        cham(NHOM_PT, 1.5)
        # K8 núm vặn
        wr('$M62', 36604 - 1024 + 1)                      # thêm núm gas + gió (như chủ xưởng lưu)
        time.sleep(3)
        kiem('K8 có núm: khoá gộp gas $464.0 = 1', rd(464) == 1, rd(464))
        g0 = rd('$M36')
        cham(GAS_CONG, 1.5)
        kiem('K8 nút + gas khoá khi theo núm ($M36 không đổi)', rd('$M36') == g0, (g0, rd('$M36')))
        wr('$M63', 1)
        time.sleep(3)
        kiem('K8 $M63 = 1 -> khoá gộp gas về 0', rd(464) == 0, rd(464))
        time.sleep(3)                                     # T7: khoá liên động vẽ lại trễ, chạm ngay bị bỏ
        cham(GAS_CONG, 2.0)
        if rd('$M36') == g0:
            cham(GAS_CONG, 2.0)
        kiem('K8 nút + gas ăn khi điều khiển trên HMI', rd('$M36') != g0, (g0, rd('$M36'), rd(464), rd(921), rd('W40041')))
        wr('$M63', 0)
        # K6 công nhân
        wr(955, 1111)
        time.sleep(5)
        man(2); man(9)
        cham(O_MO, 2.5)
        kiem('K6 công nhân: ô Cấu hình màn 9 ẩn (không sang 36)', rd('W40022') != 36, rd('W40022'))
        man(36)
        v0 = rd(O_NHAP['vac'])
        cham(CT['vac'], 1.5)
        kiem('K6 công nhân: công tắc màn 36 khoá (nháp không đổi)', rd(O_NHAP['vac']) == v0, (v0, rd(O_NHAP['vac'])))
    finally:
        try:
            E.emu_shot(os.path.join(RA, 'cuoi.png'))
        finally:
            E.emu_stop()
    json.dump(KQ, open(os.path.join(RA, 'ket-qua.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(1 for k in KQ if k['dat'])
    print('KET QUA: DAT %d / %d' % (n, len(KQ)))
    sys.exit(0 if n == len(KQ) else 1)


if __name__ == '__main__':
    main()
