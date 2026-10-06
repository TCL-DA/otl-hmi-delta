# -*- coding: utf-8 -*-
"""Bài thử chạm AP4 đợt E (L42) trên HMIApp — bản OTL-30A-AI-<MMDD>-v28-AP4E.dpa (dung_AP4E.json). Chỉ ĐO.
    python kiem_e.py   -> thu-nghiem/AP4/kiem-E/ket-qua.json + ảnh
Màn 1: Vận hành -> 2, Làm nóng lồng -> 14, công tắc PC (B2), hút liệu / trống + quạt hút (B6), tách đá, hút tự động (hộp Are you sure);
$M32: nhập 25.0 nhận, 35.0 bị từ chối (ĐNTĐ-62), kẹp theo cân đúng thang (ĐNTĐ-61); đèn cân W40124 theo 24 kg (macro nền); màn 30: $M14;
ô ⚠: mã 410 -> $991 = 1 (đỏ), xác nhận -> 0. Ảnh EN + VI."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
import ui_g4e as G4E  # noqa: E402

C, L, T3, t_exact = KB.C, KB.L, KB.T3, KB.t_exact
kiem, tam, man, w22, go = KB.kiem, KB.tam, KB.man, KB.w22, KB.go
YES = (448, 368)                                               # hộp "Are you sure?" của công tắc v26 (ConFirmWindow=1)


def doc(a):
    return C.doc(a)[0]


def gieng(o):
    x, y = G4E.COT[o % 3], G4E.HANG[o // 3]
    return (x + 12, y + 44, x + 128, y + 100)


def mo1():
    man(2, 1.5)
    man(1, 1.8)


def cong_tac(ra, o, dia_chi, khoa=None, xac_nhan=False):
    mo1()
    if khoa:
        C.ghi(khoa, 0)
        time.sleep(1.0)
    v0 = doc(dia_chi)
    C.cham(*tam(gieng(o)), cho=1.2)
    if xac_nhan:
        C.cham(*YES, cho=1.2)
    v1 = doc(dia_chi)
    kiem('màn 1 thẻ %d: chạm công tắc -> %s %s -> %s' % (o, dia_chi, v0, v1), v1 != v0)
    if khoa:
        C.ghi(khoa, 1)
        time.sleep(1.5)
        C.chup(ra, 'b_1_khoa_%s' % khoa[-2:])
        C.cham(*tam(gieng(o)), cho=1.2)
        kiem('màn 1 thẻ %d: %s = 1 -> chạm không đổi %s (= %s)' % (o, khoa, dia_chi, doc(dia_chi)), doc(dia_chi) == v1)
        C.ghi(khoa, 0)
    C.ghi(dia_chi, 0)


def man_1(ra):
    mo1()
    kiem('màn 1 mở (W40022 = %s)' % w22(), w22() == 1)
    C.cham(*tam(L['ve']), cho=1.8)
    kiem('màn 1: Vận hành -> 2 (W40022 = %s)' % w22(), w22() == 2)
    mo1()
    x, y = G4E.COT[0], G4E.HANG[0]
    C.cham(*tam((x + 12, y + 44, x + 314, y + 100)), cho=1.8)
    kiem('màn 1: Mở làm nóng lồng -> 14 (W40022 = %s)' % w22(), w22() == 14)
    cong_tac(ra, 1, 'W40014', 'B2')
    cong_tac(ra, 6, 'W40006', 'B6')
    cong_tac(ra, 7, 'W40010')
    cong_tac(ra, 8, 'W40003', 'B6')
    cong_tac(ra, 5, '$M33', xac_nhan=True)
    # ---- $M32: dải 0.0 … 30.0 (ĐNTĐ-62) + kẹp theo cân (ĐNTĐ-61)
    C.ghi('W40084', 2860)
    mo1()
    C.cham(*tam(gieng(4)), cho=1.5)
    go('25')
    kiem('$M32: nhập 25 -> %s (mong 250 = 25.0 kg)' % doc('$M32'), doc('$M32') == 250)
    C.cham(*tam(gieng(4)), cho=1.5)
    go('35')
    kiem('$M32: nhập 35 bị từ chối (ngoài 0.0 … 30.0) -> %s' % doc('$M32'), doc('$M32') == 250)
    C.cham(*KB.PHIM['CLR'], cho=0.3)
    man(2, 1.0)
    C.ghi('W40084', 1500)
    mo1()
    C.cham(*tam(gieng(4)), cho=1.5)
    go('20')
    kiem('$M32: cân 15.00 kg, nhập 20 -> macro kẹp -> %s (mong 150 = 15.0 kg; v26 so sai thang thì giữ 200)' % doc('$M32'), doc('$M32') == 150)
    # ---- đèn cân (macro nền)
    for kg100, mong in ((2300, 1), (2500, 0)):
        C.ghi('W40084', kg100)
        time.sleep(2.0)
        kiem('đèn cân: W40084 = %d -> W40124 = %s (mong %d, ngưỡng 2400)' % (kg100, doc('W40124'), mong), doc('W40124') == mong)
    C.chup(ra, 'b_1_can')


def man_30(ra):
    man(2, 1.5)
    man(30, 1.8)
    kiem('màn 30 mở (W40022 = %s)' % w22(), w22() == 30)
    x, y = G4E.COT[1], G4E.HANG[0]
    C.cham(*tam((x + 12, y + 44, x + 128, y + 100)), cho=1.5)
    go('60')
    kiem('màn 30: $M14 nhập 60 -> %s' % doc('$M14'), doc('$M14') == 60)
    C.chup(ra, 'b_30')


def o_canh_bao(ra):
    man(2, 1.5)
    C.ghi('$990', 0)
    C.ghi('W40041', 410)
    time.sleep(3.0)
    kiem('mã 410 -> $990 = %s, cờ $991 = %s' % (doc('$990'), doc('$991')), doc('$990') == 410 and doc('$991') == 1)
    a_ = C.chup(ra, 'c_2_canh-bao')
    C.ghi('W40041', 0)
    man(23, 1.5)
    C.cham(*tam(L['cb.xac-nhan']), cho=1.5)
    time.sleep(2.0)
    kiem('xác nhận -> $990 = %s, $991 = %s' % (doc('$990'), doc('$991')), doc('$990') == 0 and doc('$991') == 0)
    man(2, 1.5)
    b_ = C.chup(ra, 'c_2_het')
    hb = (912, 8, 1016, 48)
    khac = C.hop_khac(a_, b_, hb)
    kiem('ô ⚠ màn 2 đổi giữa có mã / hết mã (vùng khác %s)' % (khac,), khac is not None)


def anh(ra):
    C.ghi('W40084', 2860)
    C.ghi('W40041', 410)
    time.sleep(2.5)
    C.ghi('W40041', 0)
    for ng, w57 in (('EN', 0), ('VI', 1)):
        C.ghi('W40057', w57)
        time.sleep(1.5)
        for s in (1, 30, 2, 6, 23, 22):
            man(2, 1.0)
            if s != 2:
                man(s, 2.0)
            C.chup(ra, 'e_%d_%s' % (s, ng))
        C.ghi('B2', 1)
        C.ghi('B6', 1)
        mo1()
        time.sleep(1.0)
        C.chup(ra, 'e_1_khoa_%s' % ng)
        C.ghi('B2', 0)
        C.ghi('B6', 0)
    C.ghi('W40057', 0)


def main():
    ban = sys.argv[1] if len(sys.argv) > 1 else 'E'             # L46: chạy lại trên bản dựng sau (vd 'F')
    dung = json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))
    ra = HERE + '/kiem-E' + ('' if ban == 'E' else '-tren-%s' % ban)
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
        for f in (man_1, man_30, o_canh_bao, anh):
            try:
                f(ra)
            except Exception as e:
                kiem('phần %s chạy hết' % f.__name__, False, repr(e))
    finally:
        C.tat()
    KB.KQ.append({'muc': 'thu lai C.man', 'dat': True, 'ct': str(KB.THU_LAI)})
    json.dump(KB.KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot E cham: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
