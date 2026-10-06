# -*- coding: utf-8 -*-
"""Bài thử chạm AP4 đợt C (L41) trên HMIApp — bản OTL-30A-AI-<MMDD>-v28-AP4C.dpa (dung_AP4C.json). Chỉ ĐO.
    python kiem_c.py   -> thu-nghiem/AP4/kiem-C/ket-qua.json + ảnh
Tab màn 10 <-> 21, "Trước" -> 9, "Vận hành" -> 2, nút điều hướng màn nền đóng màn phụ 21; tab 23 <-> 22, 23 -> 10 (mở màn phụ
từ màn nền); cảnh báo chốt R-ALM-05: mã 410 -> $990, mã về 0 vẫn giữ, chạm "Xác nhận đã xem" -> 0; ảnh EN + VI của 4 màn."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402  (nạp đường dẫn mcp-dpa, chay_T, ui_kit)
import ui_g4c as G4C  # noqa: E402

C, L, T3, t_exact = KB.C, KB.L, KB.T3, KB.t_exact
kiem, tam, man, w22 = KB.kiem, KB.tam, KB.man, KB.w22


def chuyen(nen, hop, dich, ten, cho=1.8):
    """Mở màn nen (màn phụ: mở màn 2 trước), chạm hop, kiểm W40022 = dich."""
    if nen in (10, 21):
        man(2, 1.5)
    if w22() != nen:                                         # L41 lượt 1: gọi lại C.man(23) khi đang ở 23 thì chạm tab kế không ăn
        man(nen, 1.5)                                        # (kiem_c_tab23.py: chạm đúng cách 6/6 đạt — lỗi của bài thử)
    C.cham(*tam(hop), cho=cho)
    kiem('màn %d: "%s" -> màn %d (W40022 = %s)' % (nen, ten, dich, w22()), w22() == dich)


def tab(ra):
    t0, t1 = G4C.TAB_NK
    cb = L['cb.tab']
    chuyen(10, t1, 21, 'Đồ thị')
    chuyen(21, t0, 10, 'Bảng số')
    chuyen(10, L['trang-sau'], 9, 'Trước')
    chuyen(21, L['trang-sau'], 9, 'Trước')
    for nen in (10, 21):
        man(2, 1.5)
        chuan = C.chup(ra, 'c_2_chuan')
        man(nen, 1.5)
        C.cham(*tam(L['ve']), cho=1.8)
        im = C.chup(ra, 'c_%d_van-hanh' % nen)
        khac = C.hop_khac(im, chuan, (0, 0, 1024, 514))
        kiem('màn %d: "Vận hành" -> màn 2, màn phụ đóng (W40022 = %s, khác màn 2 chuẩn %s)' % (nen, w22(), khac), w22() == 2 and khac is None)
    man(23, 2.0)
    chuan = C.chup(ra, 'c_23_chuan')
    man(2, 1.5)
    man(21, 1.5)
    C.cham(*tam(L['nav'][2]), cho=2.2)
    im = C.chup(ra, 'c_21_canh-bao')
    khac = C.hop_khac(im, chuan, KB.DAU)
    kiem('màn 21 đang mở, chạm "Cảnh báo" của màn nền -> 23, màn phụ đóng (W40022 = %s, khác %s)' % (w22(), khac), w22() == 23 and khac is None)
    chuyen(23, cb[2], 22, 'Thao tác')
    chuyen(22, cb[0], 23, 'Cảnh báo')
    chuyen(23, cb[1], 10, 'Số liệu mẻ')
    im = C.chup(ra, 'c_23_so-lieu-me')
    C.cham(*tam(L['ve']), cho=1.8)
    kiem('màn 10 mở từ 23: "Vận hành" -> màn 2 (W40022 = %s)' % w22(), w22() == 2)
    chuyen(22, cb[1], 10, 'Số liệu mẻ')
    chuyen(22, L['ve'], 2, 'Vận hành')
    chuyen(23, L['ve'], 2, 'Vận hành')


def canh_bao(ra):
    x = L['cb.xac-nhan']
    man(23, 2.0)
    C.ghi('$990', 0)
    C.ghi('W40041', 410)
    time.sleep(3.0)
    kiem('mã 410 -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 410)
    C.chup(ra, 'd_23_ma410')
    C.ghi('W40041', 0)
    time.sleep(3.0)
    kiem('mã về 0 -> $990 vẫn = %s' % C.doc('$990')[0], C.doc('$990')[0] == 410)
    a_ = C.chup(ra, 'd_23_cho-xac-nhan')
    C.cham(*tam(x), cho=1.5)
    time.sleep(1.5)
    kiem('chạm "Xác nhận đã xem" -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 0)
    b_ = C.chup(ra, 'd_23_da-xac-nhan')
    khac = C.hop_khac(a_, b_, L['cb.dang-co'])
    kiem('bảng "Đang có": dòng chờ xác nhận mất sau khi xác nhận (vùng khác %s)' % (khac,), khac is not None)
    C.ghi('W40041', 401)
    time.sleep(3.0)
    C.cham(*tam(x), cho=1.5)
    time.sleep(2.0)
    kiem('mã 401 còn, chạm xác nhận -> macro chốt lại $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 401)
    C.ghi('W40041', 0)
    time.sleep(2.0)
    C.cham(*tam(x), cho=1.5)
    kiem('mã hết rồi xác nhận -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 0)


def anh(ra):
    for ng, w57 in (('EN', 0), ('VI', 1)):
        C.ghi('W40057', w57)
        time.sleep(1.5)
        C.ghi('W40041', 410)
        time.sleep(2.5)
        C.ghi('W40041', 23)
        time.sleep(2.0)
        for s in (23, 22, 10, 21):
            if s in (10, 21):
                man(2, 1.5)
            man(s, 2.0)
            C.chup(ra, 'e_%d_%s' % (s, ng))
        C.ghi('W40041', 0)
        man(23, 1.5)
        C.cham(*tam(L['cb.xac-nhan']), cho=1.5)
    C.ghi('W40057', 0)


def main():
    ban = sys.argv[1] if len(sys.argv) > 1 else 'C'             # L46: chạy lại trên bản dựng sau (vd 'F')
    dung = json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))
    ra = HERE + '/kiem-C' + ('' if ban == 'C' else '-tren-%s' % ban)
    os.makedirs(ra, exist_ok=True)
    b = t_exact.dpa_build(dung['ban'])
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
        for f in (tab, canh_bao, anh):
            try:
                f(ra)
            except Exception as e:                       # một phần lỗi không chặn phần sau — ghi lại
                kiem('phần %s chạy hết' % f.__name__, False, repr(e))
    finally:
        C.tat()
    KB.KQ.append({'muc': 'thu lai C.man', 'dat': True, 'ct': str(KB.THU_LAI)})
    json.dump(KB.KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot C cham: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
