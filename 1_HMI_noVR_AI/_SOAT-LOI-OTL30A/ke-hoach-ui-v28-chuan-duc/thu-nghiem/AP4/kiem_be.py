# -*- coding: utf-8 -*-
"""Bài thử chạm AP4 đợt B…E (L38) trên HMIApp — bản OTL-30A-AI-<MMDD>-v28-AP4<đợt>.dpa (thu-nghiem/AP4/dung_AP4<đợt>.json). Chỉ ĐO.
    python kiem_be.py B   -> thu-nghiem/AP4/kiem-B/ket-qua.json + ảnh
Đợt B: lật trang hồ sơ, Vận hành, Làm mới, chọn hồ sơ (B2 = 0 đổi / B2 = 1 không đổi), ô DE / $M23 nhập qua bàn phím, khoá B8 của $M23,
dock trên màn hồ sơ, So sánh -> màn phụ 19 -> Trước / Vận hành / nút điều hướng màn nền đóng 19, "--:--" khi giai đoạn chưa tới."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import ui_kit_v28 as K  # noqa: E402
import test_ap3 as T3  # noqa: E402

L = K.L
KQ = []
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), '.': (512, 460), 'ENT': (662, 460), 'CLR': (662, 390)}   # bàn phím mặc định
DAU = (0, 0, 1024, 90)


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


def go(chuoi):
    C.cham(*PHIM['CLR'], cho=0.35)
    for ch in chuoi:
        C.cham(*PHIM[ch], cho=0.35)
    C.cham(*PHIM['ENT'], cho=1.0)


def w22():
    return C.doc('W40022')[0]


THU_LAI = []


def man(n, cho=1.5):
    """C.man có lúc không sang màn (L38 lượt 2: ghi 13, panel ở lại 12 — lượt 1 cùng bước đạt). Kiểm W40022, sai thì thử lại MỘT
    lần và ghi lại để báo cáo; lần hai vẫn sai thì để bước sau báo lỗi."""
    C.man(n, cho)
    if w22() != n:
        THU_LAI.append((n, w22()))
        C.man(n, cho + 1.0)


def dot_b(ra):
    # ---- lật trang, Vận hành
    for nen, hop, dich, ten in ((6, L['trang-sau'], 12, 'Sau'), (12, L['trang-truoc'], 6, 'Trước'), (12, L['trang-sau'], 13, 'Sau'),
                                (13, L['trang-truoc'], 12, 'Trước'), (6, L['ve'], 2, 'Vận hành'), (13, L['ve'], 2, 'Vận hành')):
        man(nen, 1.5)
        # PH-100 (L38, thi_nghiem_man13b.py): HMIApp phát lại lần chạm nút chuyển màn cũ — v26 GỐC bị y hệt ở cùng chuỗi -> chạm nút
        # trung tính "Làm mới" (không chuyển màn) trước mỗi lần thử nút chuyển màn
        C.cham(*tam(L['lam-moi']), cho=0.8)
        C.cham(*tam(hop), cho=1.5)
        kiem('màn %d: "%s" -> màn %d (W40022 = %s)' % (nen, ten, dich, w22()), w22() == dich)
    man(2, 1.5)
    C.cham(*tam(L['nav'][1]), cho=1.5)
    kiem('màn 2: "Hồ sơ" -> màn 6 (W40022 = %s)' % w22(), w22() == 6)
    # ---- Làm mới (W40039, công tắc 1.5 v26)
    man(6, 1.5)
    C.ghi('W40039', 0)
    time.sleep(0.5)
    C.cham(*tam(L['lam-moi']), cho=1.0)
    kiem('màn 6: "Làm mới" ghi W40039 0 -> %s' % C.doc('W40039')[0], C.doc('W40039')[0] != 0)
    # ---- chọn hồ sơ: B2 = 0 đổi, B2 = 1 không đổi
    C.ghi('B2', 0)
    for n in range(10):
        C.ghi('W%d' % (40201 + n), 0)
    time.sleep(0.6)
    x, y = L['hs.cot'][0], L['hs.dong'][2]                    # hồ sơ 03
    C.cham(x + 35, y + 35, cho=1.2)
    v = C.doc('W40203')[0]
    C.chup(ra, 'b_chon-03')
    kiem('B2 = 0: chạm nút hồ sơ 03 -> W40203 = %s' % v, v == 1)
    C.ghi('B2', 1)
    time.sleep(0.6)
    x, y = L['hs.cot'][1], L['hs.dong'][1]                    # hồ sơ 07
    C.cham(x + 35, y + 35, cho=1.2)
    C.chup(ra, 'b_chon-07_B2')
    kiem('B2 = 1: chạm nút hồ sơ 07 -> W40207 giữ %s' % C.doc('W40207')[0], C.doc('W40207')[0] == 0)
    C.ghi('B2', 0)
    # ---- ô nhập DE (W40107, 1 số lẻ) và nhiệt nạp $M23 (khoá B8)
    man(6, 1.5)
    C.cham(*tam(L['hs.de']), cho=1.5)
    C.chup(ra, 'b_ban-phim-de')
    go('158.5')
    kiem('ô DE: nhập 158.5 -> W40107 = %s (mong 1585)' % C.doc('W40107')[0], C.doc('W40107')[0] == 1585)
    C.ghi('B8', 0)
    time.sleep(0.5)
    C.cham(*tam(L['hs.nhiet-nap']), cho=1.5)
    go('195')
    kiem('ô nhiệt nạp: nhập 195 -> $M23 = %s (mong 1950)' % C.doc('$M23')[0], C.doc('$M23')[0] == 1950)
    C.ghi('$M23', 1950)
    C.ghi('W40023', 1)
    C.ghi('B8', 1)
    time.sleep(1.0)
    b8 = C.doc('B8')[0]
    C.cham(*tam(L['hs.nhiet-nap']), cho=1.5)
    C.chup(ra, 'b_M23_B8')
    C.cham(*PHIM['CLR'], cho=0.3)
    C.cham(*PHIM['1'], cho=0.3)
    C.cham(*PHIM['ENT'], cho=1.0)
    kiem('B8 = 1 (rang tự động): ô nhiệt nạp khoá, $M23 giữ %s (B8 đọc lại trước khi chạm = %s)' % (C.doc('$M23')[0], b8),
         C.doc('$M23')[0] == 1950 and b8 == 1)
    C.ghi('W40023', 0)
    C.ghi('B8', 0)
    # ---- dock trên màn hồ sơ
    man(12, 1.5)
    v0 = C.doc('W40007')[0]
    C.cham(*tam(L['dock'][1]), cho=1.2)
    v1 = C.doc('W40007')[0]
    C.cham(*tam(L['dock'][1]), cho=1.2)
    v2 = C.doc('W40007')[0]
    kiem('màn 12: ô dock "Nạp liệu" ghi W40007 %s -> %s -> %s' % (v0, v1, v2), (v0, v1, v2) == (0, 1, 0))
    C.cham(*tam(L['nav'][0]), cho=1.5)
    im = C.chup(ra, 'b_cai-dat-tu-12')
    kiem('màn 12: "Cài đặt" mở màn phụ 1 (W40022 = %s)' % w22(), w22() == 1)
    man(2, 1.5)
    # ---- So sánh -> 19; Trước; Vận hành; nút điều hướng đóng 19
    # ---- nút Xoá: khoá B4 -> icon khoá hiện, chạm không mở hộp 8 (biển cấm Delta đã ẩn — KHOA-XOA)
    # B4 do MACRO NỀN v26 ghi (macro-v26.txt:39-47): = 1 khi đang có mẻ hoặc chưa chọn hồ sơ (W40016 = 0) -> điều khiển qua W40016
    man(6, 1.5)
    C.ghi('W40016', 3)
    time.sleep(1.5)
    b4a = C.doc('B4')[0]
    a_ = C.chup(ra, 'b_xoa_B4-0')
    C.ghi('W40016', 0)
    time.sleep(1.5)
    b4b = C.doc('B4')[0]
    b_ = C.chup(ra, 'b_xoa_B4-1')
    g = L['hs.nut'][1]
    khac = C.hop_khac(a_, b_, (g[0], g[1] + 20, g[2], g[1] + 50))
    kiem('B4 %s -> %s (W40016 3 -> 0): icon khoá hiện giữa nút "Xoá hồ sơ" (vùng khác %s)' % (b4a, b4b, khac),
         (b4a, b4b) == (0, 1) and khac is not None)
    C.cham(*tam(g), cho=1.5)
    kiem('B4 = 1: chạm "Xoá hồ sơ" không mở hộp 8 (W40022 = %s)' % w22(), w22() == 6)
    for nen in (6, 13):
        man(nen, 1.5)
        C.cham(*tam(L['lam-moi']), cho=0.8)                    # PH-100
        C.cham(*tam(L['hs.nut'][0]), cho=1.8)
        kiem('màn %d: "So sánh" mở màn phụ 19 (W40022 = %s)' % (nen, w22()), w22() == 19)
    man(6, 1.5)
    chuan6 = C.chup(ra, 'b_6_chuan')
    C.cham(*tam(L['hs.nut'][0]), cho=1.8)
    C.cham(*tam(L['trang-sau']), cho=1.8)
    im = C.chup(ra, 'b_19_truoc')
    khac = C.hop_khac(im, chuan6, (0, 0, 1024, 514))
    kiem('màn 19: "Trước" -> màn 6, màn phụ đóng (W40022 = %s, khác màn 6 chuẩn %s)' % (w22(), khac), w22() == 6 and khac is None)
    C.cham(*tam(L['hs.nut'][0]), cho=1.8)
    C.cham(*tam(L['ve']), cho=1.8)
    kiem('màn 19: "Vận hành" -> màn 2 (W40022 = %s)' % w22(), w22() == 2)
    man(6, 1.5)
    C.cham(*tam(L['hs.nut'][0]), cho=1.8)
    C.cham(*tam(L['nav'][2]), cho=2.2)
    w = w22()
    im = C.chup(ra, 'b_19_canh-bao')
    man(23, 2.0)
    chuan = C.chup(ra, 'b_23_chuan')
    khac = C.hop_khac(im, chuan, DAU)
    kiem('màn 19 đang mở, chạm "Cảnh báo" của màn nền -> 23, màn phụ đóng (W40022 = %s, khác %s)' % (w, khac), w == 23 and khac is None)
    # ---- "--:--" khi giai đoạn chưa tới (DNTD-63): phát triển chưa có số liệu
    man(6, 1.5)
    C.cham(*tam(L['hs.nut'][0]), cho=1.8)
    for a, v in (('W40108', 4), ('W40109', 41), ('W40074', 4), ('W40075', 35), ('W40111', 9), ('W40112', 3), ('W40077', 0), ('W40078', 0),
                 ('W40114', 1), ('W40115', 45), ('W40080', 0), ('W40081', 0), ('W40117', 10), ('W40118', 48), ('W40068', 5), ('W40069', 10)):
        C.ghi(a, v)
    time.sleep(1.5)
    a_ = C.chup(ra, 'b_19_chua-toi')
    for a, v in (('W40077', 9), ('W40078', 5), ('W40080', 1), ('W40081', 20)):
        C.ghi(a, v)
    time.sleep(1.5)
    b_ = C.chup(ra, 'b_19_da-toi')
    for j, ten in ((1, 'Maillard'), (2, 'Phát triển')):
        y = 132 + 92 * j
        khac = C.hop_khac(a_, b_, (414, y + 20, 718, y + 72))
        kiem('màn 19 dòng %s: chưa có số liệu -> "--:--" / "--", có số liệu -> số (vùng khác %s)' % (ten, khac), khac is not None)
    # chỉ so cột "Mẻ này": cột % của v26 có lúc nháy 0 % (macro chu kỳ màn 19 gán $3030 = 0 rồi mới tính — PH-99, L38 lượt 1)
    khac = C.hop_khac(a_, b_, (414, 132 + 20, 566, 132 + 72))
    kiem('màn 19 dòng Sấy khô (đã có số liệu): cột "Mẻ này" không đổi giữa hai ảnh (khác %s)' % khac, khac is None)


def main():
    dot = sys.argv[1] if len(sys.argv) > 1 else 'B'
    ban = sys.argv[2] if len(sys.argv) > 2 else dot             # L46: chạy lại bài đợt cũ trên bản dựng sau (vd 'B F' = bài B trên AP4F)
    dung = json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))
    ra = HERE + '/kiem-%s' % dot + ('' if ban == dot else '-tren-%s' % ban)
    os.makedirs(ra, exist_ok=True)
    b = t_exact.dpa_build(dung['ban'])
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        time.sleep(1.0)
        {'B': dot_b}[dot](ra)
    finally:
        C.tat()
    if THU_LAI:
        print('GHI CHU: C.man phai thu lai %d lan (man, W40022 sau lan 1): %s' % (len(THU_LAI), THU_LAI))
    KQ.append({'muc': 'thu lai C.man', 'dat': True, 'ct': str(THU_LAI)})
    json.dump(KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot %s cham: %d/%d dat' % (dot, sum(1 for x in KQ if x['dat']), len(KQ)))


if __name__ == '__main__':
    main()
