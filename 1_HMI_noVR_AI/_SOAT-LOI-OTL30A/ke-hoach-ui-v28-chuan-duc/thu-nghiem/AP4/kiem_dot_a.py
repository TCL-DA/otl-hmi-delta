# -*- coding: utf-8 -*-
"""Bài thử chạm đợt A (AP4, L33) trên HMIApp — bản OTL-30A-AI-<MMDD>-v28-AP4A.dpa (thu-nghiem/AP4/dung_AP4A.json). Chỉ ĐO.
  · hàng tiêu đề: Vận hành -> màn 2 và màn phụ ĐÓNG; Hệ thống -> 9; Trước / Sau theo vòng 5 -> 24 -> 25 -> 5; Thông số / Cân / Khoá
  · nút điều hướng màn nền khi màn phụ đang mở: đóng màn phụ rồi chuyển (CLOSESUBSCREEN, ĐNTĐ-45)
  · dock của màn nền chạm được dưới màn phụ
  · ô nhập: chạm -> bàn phím số -> nhập -> ghi đúng ô; công tắc đổi 0/1; B2 = 1: ô khoá không ghi, công tắc khoá không đổi
    python kiem_dot_a.py   -> thu-nghiem/AP4/kiem-A/ket-qua.json + ảnh"""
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
import ui_g4 as G4  # noqa: E402
import test_ap3 as T3  # noqa: E402

DUNG = json.load(open(HERE + '/dung_AP4A.json', encoding='utf-8'))
RA = HERE + '/kiem-A'
L = K.L
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


def o_the(o, ba=True):
    """Tâm giếng / nút của thẻ thứ o (lưới 3×3 dày; ba=False: lưới 3×2 của màn 5)."""
    x = G4.COT[o % 3]
    if ba:
        y = G4.HANG3[o // 3]
        return (x + 70, y + 72)
    y = G4.HANG2[o // 3]
    return (x + 69, y + 89)


PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), '.': (512, 460), 'ENT': (662, 460), 'CLR': (662, 390)}   # bàn phím mặc định


def go(chuoi):
    C.cham(*PHIM['CLR'], cho=0.35)
    for ch in chuoi:
        C.cham(*PHIM[ch], cho=0.35)
    C.cham(*PHIM['ENT'], cho=1.0)


YES = (448, 368)                     # nút YES hộp "Are you sure?" (ConFirmWindow = 1 của v26); nằm ở khe giữa hai hàng thẻ
DAU = (0, 0, 1024, 90)               # màn phụ đóng <=> hàng trên cùng là của màn đích (phần dưới màn nền có số liệu sống)


def man(s):
    """Mở màn phụ s ĐÈ LÊN màn 2 (như thợ chạm "Cài đặt"): W40022 = màn phụ chỉ mở nó trên màn nền hiện có."""
    C.man(2, 1.5)
    C.man(int(s), 1.8)
    return C.doc('W40022')[0]


def bat_tat(diem):
    C.cham(*diem, cho=1.0)
    C.cham(*YES, cho=1.0)


def main():
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(DUNG['ban'])
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        time.sleep(1.0)
        nen2 = C.chup(RA, '0_man2')
        # ---- hàng tiêu đề
        for s, chuoi in (('5', [('he-thong', K.L['lam-moi'], 9), ('truoc', L['trang-truoc'], 25), ('sau', L['trang-sau'], 24)]),
                         ('24', [('truoc', L['trang-truoc'], 5), ('sau', L['trang-sau'], 25), ('he-thong', K.L['lam-moi'], 9)]),
                         ('25', [('truoc', L['trang-truoc'], 24), ('sau', L['trang-sau'], 5), ('he-thong', K.L['lam-moi'], 9)]),
                         ('9', [('thong-so', K.L['lam-moi'], 5), ('can', L['trang-truoc'], 30), ('khoa', L['trang-sau'], 15)]),
                         ('30', [('thong-so', (634, 8, 718, 78), 5)])):
            for ten, hop, dich in chuoi:
                man(s)
                C.cham(*tam(hop), cho=1.8)
                w = C.doc('W40022')[0]
                kiem('màn %s: "%s" -> màn %d (W40022 = %s)' % (s, ten, dich, w), w == dich)
            man(s)
            C.cham(*tam(L['ve']), cho=2.0)
            w = C.doc('W40022')[0]
            im = C.chup(RA, '1_van-hanh_tu_%s' % s)
            khac = C.hop_khac(im, nen2, (0, 90, 1024, 514))
            kiem('màn %s: "Vận hành" -> màn 2 và màn phụ đóng (W40022 = %s, vùng khác màn 2 chuẩn %s)' % (s, w, khac), w == 2 and khac is None)
        # ---- nút điều hướng màn nền khi màn phụ đang mở (CLOSESUBSCREEN)
        for ten, hop, dich in (('Hồ sơ', L['nav'][1], 6), ('Cảnh báo', L['nav'][2], 23)):
            man('24')
            C.cham(*tam(hop), cho=2.5)
            w = C.doc('W40022')[0]
            im = C.chup(RA, '2_nav_%d' % dich)
            C.man(dich, 2.0)
            chuan = C.chup(RA, '2_nav_%d_chuan' % dich)
            khac = C.hop_khac(im, chuan, DAU)
            kiem('màn phụ 24 đang mở, chạm "%s" của màn nền -> màn %d, màn phụ đóng (W40022 = %s, khác %s)' % (ten, dich, w, khac),
                 w == dich and khac is None)
        # ---- dock dưới màn phụ
        man('25')
        v0 = C.doc('W40007')[0]
        C.cham(*tam(L['dock'][1]), cho=1.2)
        v1 = C.doc('W40007')[0]
        C.cham(*tam(L['dock'][1]), cho=1.2)
        v2 = C.doc('W40007')[0]
        kiem('màn phụ 25 đang mở: ô dock "Nạp liệu" của màn nền ghi W40007 %s -> %s -> %s' % (v0, v1, v2), (v0, v1, v2) == (0, 1, 0))
        # ---- ô nhập / công tắc (B2 = 0)
        C.ghi('B2', 0)
        for s, o, dc, gt, ba in (('5', 0, '$M1', '35', False), ('24', 0, '$M10', '3', True), ('24', 5, '$M30', '0.3', True),
                                 ('25', 1, '$M24', '260', True), ('9', 6, '$M49', '150', True), ('30', 0, '$M44', '2.5', True)):
            man(s)
            C.cham(*o_the(o, ba), cho=1.6)
            go(gt)
            v = C.doc(dc)[0]
            mong = int(round(float(gt) * (10 if '.' in gt else 1)))
            kiem('màn %s thẻ %d: nhập %s -> %s = %s (mong %d)' % (s, o, gt, dc, v, mong), v == mong)
        for s, o, dc in (('25', 8, '$M47'), ('9', 5, '$M53')):
            man(s)
            C.ghi(dc, 0)
            time.sleep(0.6)
            bat_tat(o_the(o))
            v1 = C.doc(dc)[0]
            bat_tat(o_the(o))
            v2 = C.doc(dc)[0]
            kiem('màn %s công tắc %s: 0 -> %s -> %s' % (s, dc, v1, v2), (v1, v2) == (1, 0))
        # ---- khoá B2 (đang có mẻ)
        C.ghi('B2', 1)
        time.sleep(0.8)
        man('25')
        C.ghi('$M6', 4096)
        C.cham(*o_the(0), cho=1.6)
        im = C.chup(RA, '3_B2_cham-o-khoa')
        C.cham(*PHIM['CLR'], cho=0.3)
        C.cham(*PHIM['1'], cho=0.3)
        C.cham(*PHIM['ENT'], cho=1.0)
        kiem('B2 = 1: chạm ô $M6 (khoá) không mở bàn phím, $M6 giữ 4096', C.doc('$M6')[0] == 4096, C.doc('$M6')[0])
        C.ghi('$M37', 1)
        time.sleep(0.5)
        bat_tat(o_the(6))
        kiem('B2 = 1: công tắc $M37 (khoá) không đổi', C.doc('$M37')[0] == 1, C.doc('$M37')[0])
        C.ghi('$M47', 0)
        time.sleep(0.5)
        bat_tat(o_the(8))
        kiem('B2 = 1: công tắc $M47 (không khoá) vẫn đổi được', C.doc('$M47')[0] == 1, C.doc('$M47')[0])
        C.ghi('B2', 0)
    finally:
        C.tat()
    json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(1 for x in KQ if x['dat'])
    print('KET QUA dot A cham: %d/%d dat' % (n, len(KQ)))


if __name__ == '__main__':
    main()
