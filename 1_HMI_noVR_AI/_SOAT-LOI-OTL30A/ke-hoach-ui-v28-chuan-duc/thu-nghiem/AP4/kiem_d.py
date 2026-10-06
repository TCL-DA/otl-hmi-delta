# -*- coding: utf-8 -*-
"""Bài thử chạm AP4 đợt D (L42) trên HMIApp — bản OTL-30A-AI-<MMDD>-v28-AP4D.dpa (dung_AP4D.json). Chỉ ĐO.
    python kiem_d.py   -> thu-nghiem/AP4/kiem-D/ket-qua.json + ảnh
Kỳ vọng theo macro v26 (không đổi): hộp 8/11 Huỷ đóng hộp ($777 = 0), Xoá đổi W40018 / W40019; hộp 16 Huỷ -> W40001 = 0, Ghi đè ->
W40001 = 1 + W40151 = 1; hộp 17/18 Đã hiểu đóng hộp; hộp 20 Dừng dò -> W40032 = 0; màn 14: ± đổi $M52 khi B2 = 0, KHÔNG đổi khi
B2 = 1 (PH-90), nút làm nóng đổi W40040, Trước -> 1, Vận hành -> 2; màn 15 hiện. Ảnh EN + VI mọi hộp / màn."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
import ui_g4d as G4D  # noqa: E402

C, L, T3, t_exact = KB.C, KB.L, KB.T3, KB.t_exact
kiem, tam, man, w22 = KB.kiem, KB.tam, KB.man, KB.w22
OX, OY = L['hop'][0], L['hop'][1]


def ab(h):
    """Hộp trong toạ độ màn phụ hộp -> toạ độ màn."""
    return (h[0] + OX, h[1] + OY, h[2] + OX, h[3] + OY)


def doc(a):
    return C.doc(a)[0]


def mo(nen, phu, cho=1.8):
    man(2, 1.5)
    if nen != 2:
        man(nen, 1.5)
    man(phu, cho)


def hop_xoa(ra):
    """Mở thẳng hộp 8 / 11 trên màn 6: nút Xoá của màn 6 có khoá B4 / B2 + quyền cấp 2 (HMIApp hỏi đăng nhập) — đường mở đã thử ở
    đợt B (kiem_be.py), ở đây chỉ đo hộp."""
    for hop_id, dia_chi in ((8, 'W40018'), (11, 'W40019')):
        mo(6, hop_id)
        kiem('hộp %d mở trên màn 6 (W40022 = %s)' % (hop_id, w22()), w22() == hop_id)
        C.chup(ra, 'a_%d' % hop_id)
        C.cham(*tam(ab(G4D.O_TRAI)), cho=1.5)
        kiem('hộp %d: Huỷ -> đóng hộp (W40022 = %s), $777 = %s' % (hop_id, w22(), doc('$777')), w22() == 6 and doc('$777') == 0)
        truoc = doc(dia_chi)
        mo(6, hop_id)
        C.cham(*tam(ab(G4D.O_PHAI)), cho=1.5)
        kiem('hộp %d: Xoá -> %s %s -> %s, đóng hộp (W40022 = %s)' % (hop_id, dia_chi, truoc, doc(dia_chi), w22()),
             doc(dia_chi) != truoc and w22() == 6)


def hop_16(ra):
    mo(2, 16)
    kiem('màn 16 mở (W40022 = %s)' % w22(), w22() == 16)
    C.chup(ra, 'a_16')
    C.cham(*tam(ab(G4D.O_TRAI)), cho=1.5)
    kiem('hộp 16: Huỷ -> W40001 = %s, W40151 = %s, đóng (W40022 = %s)' % (doc('W40001'), doc('W40151'), w22()),
         doc('W40001') == 0 and doc('W40151') == 0 and w22() == 2)
    mo(2, 16)
    C.cham(*tam(ab(G4D.O_PHAI)), cho=1.5)
    kiem('hộp 16: Ghi đè -> W40001 = %s, W40151 = %s, đóng (W40022 = %s)' % (doc('W40001'), doc('W40151'), w22()),
         doc('W40001') == 1 and doc('W40151') == 1 and w22() == 2)
    C.ghi('W40001', 0)
    C.ghi('W40151', 0)


def hop_17_18(ra):
    for s in (17, 18):
        mo(2, s)
        kiem('màn %d mở (W40022 = %s)' % (s, w22()), w22() == s)
        C.chup(ra, 'a_%d' % s)
        C.cham(*tam(ab(G4D.O_GIUA)), cho=1.5)
        kiem('hộp %d: Đã hiểu -> đóng (W40022 = %s), $10 = %s' % (s, w22(), doc('$10')), w22() == 2 and doc('$10') == 0)


def hop_20(ra):
    C.ghi('W40125', 45)
    C.ghi('W40032', 1)
    mo(9, 20)
    kiem('màn 20 mở trên màn 9 (W40022 = %s)' % w22(), w22() == 20)
    C.chup(ra, 'a_20')
    C.cham(*tam(ab(G4D.O_GIUA)), cho=1.5)
    kiem('hộp 20: Dừng dò -> W40032 = %s, W40150 = %s, đóng (W40022 = %s)' % (doc('W40032'), doc('W40150'), w22()),
         doc('W40032') == 0 and doc('W40150') == 0 and w22() != 20)


def man_14(ra):
    x, y = G4D.COT[1], 86
    cong = (x + 235, y + 44, x + 305, y + 114)
    for a_, v_ in (('W40061', 1684), ('$M52', 200), ('$M51', 20), ('W40125', 45), ('B2', 0)):
        C.ghi(a_, v_)
    mo(2, 14)
    kiem('màn 14 mở (W40022 = %s)' % w22(), w22() == 14)
    C.cham(*tam(cong), cho=1.2)
    kiem('B2 = 0: + nhiệt độ đích -> $M52 = %s (mong 201)' % doc('$M52'), doc('$M52') == 201)
    C.ghi('B2', 1)
    time.sleep(1.5)
    C.chup(ra, 'a_14_B2')
    C.cham(*tam(cong), cho=1.2)
    kiem('B2 = 1: + nhiệt độ đích bị khoá -> $M52 = %s (PH-90)' % doc('$M52'), doc('$M52') == 201)
    C.ghi('B2', 0)
    v0 = doc('W40040')
    C.cham(*tam((G4D.COT[2] + 12, 130, G4D.COT[2] + 314, 200)), cho=1.5)
    v1 = doc('W40040')
    C.chup(ra, 'a_14_dang-lam-nong')
    kiem('nút làm nóng: W40040 %s -> %s' % (v0, v1), v0 != v1)
    C.cham(*tam(L['trang-sau']), cho=1.8)
    kiem('màn 14: Trước -> màn 1 (W40022 = %s)' % w22(), w22() == 1)
    mo(2, 14)
    C.cham(*tam(L['ve']), cho=1.8)
    kiem('màn 14: Vận hành -> màn 2 (W40022 = %s)' % w22(), w22() == 2)
    C.ghi('W40040', 0)


def man_15(ra):
    mo(2, 15)
    kiem('màn 15 mở (W40022 = %s)' % w22(), w22() == 15)
    C.chup(ra, 'a_15')


def anh(ra):
    C.ghi('W40125', 45)
    C.ghi('W40016', 5)
    for ng, w57 in (('EN', 0), ('VI', 1)):
        C.ghi('W40057', w57)
        time.sleep(1.5)
        for nen, s in ((6, 8), (6, 11), (2, 16), (2, 17), (2, 18), (9, 20), (2, 14), (2, 15)):
            mo(nen, s, 2.0)
            C.chup(ra, 'e_%d_%s' % (s, ng))
            man(2, 1.0)
    C.ghi('W40057', 0)


def main():
    ban = sys.argv[1] if len(sys.argv) > 1 else 'D'             # L46: chạy lại trên bản dựng sau (vd 'F')
    dung = json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))
    ra = HERE + '/kiem-D' + ('' if ban == 'D' else '-tren-%s' % ban)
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
        for f in (hop_xoa, hop_16, hop_17_18, hop_20, man_14, man_15, anh):
            try:
                f(ra)
            except Exception as e:
                kiem('phần %s chạy hết' % f.__name__, False, repr(e))
    finally:
        C.tat()
    KB.KQ.append({'muc': 'thu lai C.man', 'dat': True, 'ct': str(KB.THU_LAI)})
    json.dump(KB.KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot D cham: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
