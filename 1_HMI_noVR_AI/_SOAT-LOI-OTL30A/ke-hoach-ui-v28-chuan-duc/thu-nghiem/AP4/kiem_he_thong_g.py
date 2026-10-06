# -*- coding: utf-8 -*-
"""L47: chạy thử TRỌN HỆ trước buổi xưởng — HMIApp (bản AP4G) + BOARD ẢO chạy chính firmware FW-01 (tools/fw_sim, src/ + include/
biên dịch cho PC), hồ sơ 30 kg nạp sẵn vào $M. Chỉ thao tác bằng CHẠM như người vận hành (không ghi tay B / W — firmware ghi), sau
mỗi bước: đọc coil B + ô gương $9xx (phải bằng nhau ở MỌI cờ HMI), đọc W40001 / W40023 / W40151, chụp màn.
  H0 nghỉ · H1 đổi chế độ (chạm + OK) · H2 START khi tự động · H3 mục Cài đặt · H4 màn 23 · H5 về RANG THƯỜNG, bắt đầu mẻ, thử khoá
  chế độ, dừng mẻ · cuối: lỗi trong log firmware
    python kiem_he_thong_g.py   -> thu-nghiem/AP4/he-thong-G/*.png + ket-qua.json"""
import glob, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
import ui_macro28 as MC  # noqa: E402

C, T3, t_exact, tam = KB.C, KB.T3, KB.t_exact, KB.tam
L = KB.L
RA = HERE + '/he-thong-G'
OK_HOP = (280, 336, 440, 406)
FW_LOG = 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools/fw_sim/log'
KQ = KB.KQ
kiem = KB.kiem


def doc(a):
    return C.doc(a)[0]


def trang_thai(ten):
    w = {a: doc(a) for a in ('W40001', 'W40023', 'W40151', 'W40119', 'W40015', 'W40022')}
    sai = [(n, doc('B%d' % n), doc('$%d' % (920 + n))) for n in MC.CO_HMI_L46 if doc('B%d' % n) != doc('$%d' % (920 + n))]
    co = {n: doc('B%d' % n) for n in MC.CO_HMI_L46}
    C.chup(RA, ten)
    kiem('%s: ô gương = coil B ở mọi cờ HMI · %s · cờ lên: %s' % (ten, w, [n for n, v in co.items() if v]), not sai, sai)
    return w


def cham(h, cho=1.5):
    C.cham(*tam(h), cho=cho)


def doi_che_do(ten):
    w0 = doc('W40023')
    cham(L['che-do'], 2.0)
    C.chup(RA, ten + '_hop')
    cham(OK_HOP, 2.5)
    time.sleep(2.0)
    w = trang_thai(ten)
    return w0, w


def main():
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4G.json', encoding='utf-8'))['ban'])
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    t0 = time.time()
    C.STATE = '_he_thong_g'
    C.bat(b['build'], firmware=True, m_profile=True)
    try:
        time.sleep(6.0)
        C.man(2, 2.0)
        trang_thai('H0_nghi')
        w0, w = doi_che_do('H1_doi-che-do')
        kiem('H1 chạm nút chế độ + OK: W40023 %s -> %s' % (w0, w['W40023']), w['W40023'] != w0)
        if w['W40023'] == 1:
            b3 = doc('B3')
            cham(L['start'], 3.0)
            w2 = trang_thai('H2_cham-start-tu-dong')
            kiem('H2 tự động, B3 = %s ($923 = %s): chạm START -> W40001 = %s (B3 = 1 thì phải 0)' % (b3, doc('$923'), w2['W40001']),
                 b3 == 0 or w2['W40001'] == 0)
            if w2['W40001'] != 0:
                cham(L['start'], 3.0)
        cham(L['nav'][0], 0.5)
        time.sleep(3.0)
        a = doc('$940')
        C.chup(RA, 'H3_cai-dat')
        cham(L['ve'], 0.5)
        time.sleep(3.0)
        kiem('H3 mở Cài đặt: $940 = %s (mong 1); về Vận hành: $940 = %s (mong 0)' % (a, doc('$940')), a == 1 and doc('$940') == 0)
        cham(L['nav'][2], 2.5)
        C.chup(RA, 'H4_man23')
        kiem('H4 màn 23: $990 = %s, $991 = %s' % (doc('$990'), doc('$991')), doc('$991') == (1 if doc('$990') else 0))
        cham(L['ve'], 2.0)
        if doc('W40023') == 1:
            doi_che_do('H5a_ve-rang-thuong')
        cham(L['start'], 3.0)
        C.chup(RA, 'H5b_cham-start')
        w = trang_thai('H5b_sau-start')
        if w['W40001'] == 1:
            w23 = w['W40023']
            cham(L['che-do'], 2.5)
            C.chup(RA, 'H5c_cham-che-do-khi-dang-me')
            kiem('H5 đang mẻ: B12 = %s ($932 = %s); chạm chế độ -> W40023 giữ %s (= %s)' % (doc('B12'), doc('$932'), w23, doc('W40023')),
                 doc('$932') == 1 and doc('W40023') == w23)
            cham(L['start'], 3.0)
            w = trang_thai('H5d_dung-me')
            kiem('H5 chạm START lần hai (Dừng chương trình): W40001 = %s' % w['W40001'], w['W40001'] == 0)
        else:
            kiem('H5 rang thường: chạm START không bắt đầu mẻ (W40022 = %s — có thể mở hộp ghi đè 16)' % w['W40022'], False, w)
    finally:
        C.tat()
    logs = [f for f in glob.glob(FW_LOG + '/fw_*.log') if os.path.getmtime(f) >= t0 - 5]
    loi = []
    for f in logs:
        loi += [x.strip() for x in open(f, encoding='utf-8', errors='replace') if any(s in x for s in ('ERR', 'Error', 'error', 'FAULT', 'fault', 'assert'))]
    kiem('log firmware ảo: %d tệp, %d dòng lỗi' % (len(logs), len(loi)), not loi, loi[:6])
    json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA he thong G: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)))


if __name__ == '__main__':
    main()
