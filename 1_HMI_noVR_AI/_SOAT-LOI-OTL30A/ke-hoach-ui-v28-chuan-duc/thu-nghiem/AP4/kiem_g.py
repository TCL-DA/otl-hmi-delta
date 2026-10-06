# -*- coding: utf-8 -*-
"""L47 đợt G trên HMIApp — bản AP4G (dung_AP4G.json). Chỉ ĐO.
  1. màn 23: $990 = 0 -> thẻ phủ "Không có cảnh báo…" (không còn chữ đỏ); có mã 412 -> lộ tiêu đề đỏ + nút; chạm Xác nhận -> phủ lại
  2. màn 2: nút chế độ hiện ⇄ khi không khoá, ổ khoá khi $932 = 1; START ▶ khi rảnh, ■ khi W40001 = 1, ổ khoá khi $923 = 1
  3. dock: mở màn cài đặt 5 -> mục Cài đặt tối (sau ≤ 3 s, macro đồng hồ); về màn 2 -> sáng lại
  4. ảnh EN + VI: màn 10 (tiêu đề cột), 5 và 14 (dòng "#"), 2 và 21 ("°C")
    python kiem_g.py   -> thu-nghiem/AP4/kiem-G/ket-qua.json + ảnh"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
import kiem_f as KF  # noqa: E402

C, T3, t_exact = KB.C, KB.T3, KB.t_exact
kiem, tam, man = KB.kiem, KB.tam, KB.man
RA = HERE + '/kiem-G'
NAV0 = (8, 522, 94, 592)
THE_CB = (735, 59, 1013, 247)


def doc(a):
    return C.doc(a)[0]


def do_pixel(im, hop):
    """Số điểm 'đỏ lỗi' và độ chói trung bình trong hộp."""
    px = list(im.crop(hop).getdata())
    do = sum(1 for r, g, b in px if r > 150 and g < 90 and b < 90)
    return do, sum(0.3 * r + 0.59 * g + 0.11 * b for r, g, b in px) / len(px)


def man_23():
    C.ghi('$990', 0)
    C.ghi('W40041', 0)
    time.sleep(2.0)
    man(23, 2.0)
    a = C.chup(RA, 'g_23_khong-ma')
    do0, _ = do_pixel(a, THE_CB)
    kiem('màn 23 $990 = 0: thẻ phủ, không còn chữ đỏ trong ô (điểm đỏ %d)' % do0, do0 == 0, do0)
    C.ghi('W40041', 412)
    time.sleep(3.0)
    man(23, 2.0)
    b = C.chup(RA, 'g_23_ma-412')
    do1, _ = do_pixel(b, THE_CB)
    kiem('màn 23 mã 412: $990 = %s, lộ tiêu đề đỏ + nút (điểm đỏ %d)' % (doc('$990'), do1), doc('$990') == 412 and do1 > 50, do1)
    C.ghi('W40041', 0)
    time.sleep(1.5)
    C.cham(*tam(KB.L['cb.xac-nhan']), cho=2.5)
    c = C.chup(RA, 'g_23_da-xac-nhan')
    do2, _ = do_pixel(c, THE_CB)
    kiem('chạm Xác nhận: $990 = %s, thẻ phủ lại (điểm đỏ %d)' % (doc('$990'), do2), doc('$990') == 0 and do2 == 0, do2)


def man_2():
    man(2, 2.0)
    KF.dat(KF.TRANG_THAI[4])                                       # rảnh, đã nạp: $923 = 0, $932 = 0
    C.ghi('W40151', 0)
    a = C.chup(RA, 'g_2_ranh')
    KF.dat(KF.TRANG_THAI[0])                                       # tự động chưa nạp: $923 = 1 (START khoá)
    b = C.chup(RA, 'g_2_start-khoa')
    KF.dat(KF.TRANG_THAI[3])                                       # đang mẻ: $932 = 1 (chế độ khoá), W40001 = 1
    c = C.chup(RA, 'g_2_dang-me')
    icon_cd, icon_st = (776, 429, 800, 453), (925, 428, 949, 452)
    kiem('nút chế độ: icon ⇄ khi rảnh khác ổ khoá khi đang mẻ (vùng khác %s)' % (C.hop_khac(a, c, icon_cd),),
         C.hop_khac(a, c, icon_cd) is not None and C.hop_khac(a, b, icon_cd) is None)
    kiem('START: ▶ khi rảnh khác ổ khoá khi $923 = 1 (vùng khác %s)' % (C.hop_khac(a, b, icon_st),), C.hop_khac(a, b, icon_st) is not None)
    kiem('START: ▶ khi rảnh khác ■ khi W40001 = 1 (vùng khác %s, W40001 = %s)' % (C.hop_khac(a, c, icon_st), doc('W40001')),
         C.hop_khac(a, c, icon_st) is not None)
    C.ghi('W40001', 0)


def dock_cai_dat():
    man(2, 2.0)
    time.sleep(2.5)
    a = C.chup(RA, 'g_dock_man2')
    man(5, 1.0)
    time.sleep(3.0)
    b = C.chup(RA, 'g_dock_man5')
    man(2, 1.0)
    time.sleep(3.0)
    c = C.chup(RA, 'g_dock_ve-man2')
    _d0, l0 = do_pixel(a, NAV0)
    _d1, l1 = do_pixel(b, NAV0)
    _d2, l2 = do_pixel(c, NAV0)
    kiem('mục Cài đặt: màn 2 sáng (%.0f), mở màn 5 tối (%.0f, $940 = %s), về màn 2 sáng lại (%.0f)' % (l0, l1, doc('$940'), l2),
         l1 < l0 - 60 and abs(l2 - l0) < 10, (l0, l1, l2))


def anh():
    for ng, w57 in (('EN', 0), ('VI', 1)):
        C.ghi('W40057', w57)
        time.sleep(1.5)
        for s in (10, 5, 14, 2, 21, 23):
            man(2, 1.0)
            if s != 2:
                man(s, 2.0)
            C.chup(RA, 'g_%d_%s' % (s, ng))
    C.ghi('W40057', 0)


def main():
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4G.json', encoding='utf-8'))['ban'])
    kiem('DIAScreen dịch được', bool(b.get('build')), {k: b.get(k) for k in ('build', 'loi', 'sap_khi_dong') if k in b})
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        time.sleep(1.0)
        for f in (man_23, man_2, dock_cai_dat, anh):
            try:
                f()
            except Exception as e:
                kiem('phần %s chạy hết' % f.__name__, False, repr(e))
    finally:
        C.tat()
    json.dump(KB.KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot G: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
