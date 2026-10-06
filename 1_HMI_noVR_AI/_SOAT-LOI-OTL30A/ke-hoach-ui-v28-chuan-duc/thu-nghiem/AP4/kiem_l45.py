# -*- coding: utf-8 -*-
"""L45 trên HMIApp — bản AP4E (dung_AP4E.json): 15 dòng cảnh báo mã FW-01 + chỉ chốt mã lỗi 401…414, 417.
    python kiem_l45.py   -> thu-nghiem/AP4/kiem-L45/ket-qua.json + ảnh màn 23 (EN + VI)"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402

C, L, T3, t_exact = KB.C, KB.L, KB.T3, KB.t_exact
kiem, tam, man = KB.kiem, KB.tam, KB.man
DANG_CO = L['cb.dang-co']


def doc(a):
    return C.doc(a)[0]


def xac_nhan():
    man(23, 1.5)
    C.cham(*tam(L['cb.xac-nhan']), cho=1.5)
    time.sleep(1.0)


def ma(n, ra, ten):
    C.ghi('W40041', n)
    time.sleep(3.0)
    man(23, 2.0)
    return C.chup(ra, ten)


def main():
    ban = sys.argv[1] if len(sys.argv) > 1 else 'E'             # L46: chạy lại trên bản dựng sau (vd 'F')
    ra = HERE + '/kiem-L45' + ('' if ban == 'E' else '-tren-%s' % ban)
    os.makedirs(ra, exist_ok=True)
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))['ban'])
    kiem('DIAScreen dịch được', bool(b.get('build')))
    if not b.get('build'):
        raise SystemExit(1)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        C.ghi('$990', 0)
        for n, chot in ((413, True), (414, True), (417, True), (412, True), (420, False), (415, False), (421, False)):
            C.ghi('$990', 0)
            ma(n, ra, 'ma_%d' % n)
            kiem('mã %d -> $990 = %s (mong %s)' % (n, doc('$990'), n if chot else 0), doc('$990') == (n if chot else 0))
            C.ghi('W40041', 0)
            time.sleep(1.5)
            xac_nhan()
        a_ = ma(0, ra, 'ma_0')
        b_ = ma(45, ra, 'ma_45')
        kiem('mã 45 hiện dòng ở bảng Đang có (vùng khác %s)' % (C.hop_khac(a_, b_, DANG_CO),), C.hop_khac(a_, b_, DANG_CO) is not None)
        kiem('mã 45 không chốt ($990 = %s)' % doc('$990'), doc('$990') == 0)
        C.ghi('W40057', 1)
        time.sleep(1.5)
        ma(413, ra, 'vi_413')
        C.ghi('W40041', 420)
        time.sleep(3.0)
        C.chup(ra, 'vi_413_chot_420_dang')
        C.ghi('W40057', 0)
    finally:
        C.tat()
    json.dump(KB.KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA L45: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
