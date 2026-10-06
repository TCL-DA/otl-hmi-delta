# -*- coding: utf-8 -*-
"""AP1 buoc 0 (Rev 4, DNTD-06) - T-FONT4: quet co chu 12..36 tren HMIApp de biet co nao co that.
   python ap1_font4.py dung   -> thu-nghiem/OTL30A-T-FONT4.dpa (ban sao v26, man thu 90)
   python bien_dich.py FONT4  -> bien dich bang DIAScreen 1.8
   python ap1_font4.py do     -> chay HMIApp, chup man 90, do chieu cao / be rong / net cua tung co
   Moi cot mot co chu; 4 hang: chu tinh dam, chu tinh thuong, o so dam, o so thuong. Chuoi do: "21.5"."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)

CO = [12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36]
COT, RONG, CAO = 78, 76, 62
HANG = [('tinh_dam', 5, 1), ('tinh_thuong', 5, 0), ('so_dam', 10, 1), ('so_thuong', 10, 0)]


def dung():
    import build_T as B
    head, ini = B.nap()
    ini = B.man_thu(ini, 'T-FONT4')
    ghi = {k: [] for k, _, _ in HANG}
    for r, (ten, nguon, dam) in enumerate(HANG):
        y = 6 + (CAO + 6) * r
        for c, sz in enumerate(CO):
            x = 4 + COT * c
            props = {'Width': RONG, 'Height': CAO}
            if nguon == 10:
                props['IntNum'] = 2
            ini, i = B.chep(ini, '2', nguon, x, y, props=props)
            ini = B.dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': dam, 'FontAlign': 33, 'FontColor': '#000000'})
            if nguon == 5:
                ini = B.chu(ini, i, '21.5')
            ghi[ten].append({'idx': i, 'co': sz, 'dam': dam, 'x': x, 'y': y, 'w': RONG, 'h': CAO})
    # cau co dau Viet o 4 co hay dung cho nhan, de soi dau co bi cat khong
    cau = 'Nhiệt độ hạt – Đầu đốt – Tay đảo'
    ghi['cau'] = []
    for k, sz in enumerate([16, 18, 20, 24]):
        y = 290 + 44 * k
        ini, i = B.chep(ini, '2', 5, 4, y, props={'Width': 1010, 'Height': 40})
        ini = B.dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': 0, 'FontAlign': 33, 'FontColor': '#000000'})
        ini = B.chu(ini, i, '%d: %s' % (sz, cau))
        ghi['cau'].append({'idx': i, 'co': sz, 'x': 4, 'y': y, 'w': 1010, 'h': 40})
    return B.luu('FONT4', head, ini, ghi)


def do():
    import time
    import chay_T as C
    d, m = C.thu_muc('FONT4'), C.meta('FONT4')['ghi_chu']
    C.bat('OTL30A-T-FONT4')
    kq = {}
    try:
        C.man(90)
        C.ghi('W40061', 215)
        time.sleep(1.5)
        im = C.chup(d, 'man90')
        for ten, _, _ in HANG:
            kq[ten] = []
            for e in m[ten]:
                h = C.hop_muc(im, (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']))
                kq[ten].append({'co': e['co'], 'cao': h and h['cao'], 'rong': h and h['rong'], 'net': h and h['net_trung_vi']})
        kq['cau'] = []
        for e in m['cau']:
            h = C.hop_muc(im, (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']))
            kq['cau'].append({'co': e['co'], 'cao': h and h['cao'], 'rong': h and h['rong'], 'net': h and h['net_trung_vi']})
        C.phong(im, (0, 0, 1024, 280), 2, '%s/zoom_luoi.png' % d)
        C.phong(im, (0, 286, 700, 470), 2, '%s/zoom_cau.png' % d)
    finally:
        C.tat()
    json.dump(kq, open('%s/ket-qua.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('co  | tinh dam (cao/rong/net) | tinh thuong | o so dam | o so thuong')
    for k, sz in enumerate(CO):
        o = [kq[t][k] for t, _, _ in HANG]
        print('%-3d | %s' % (sz, ' | '.join('%s/%s/%s' % (x['cao'], x['rong'], x['net']) for x in o)))
    for x in kq['cau']:
        print('cau co %d: cao %s, rong %s, net %s' % (x['co'], x['cao'], x['rong'], x['net']))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1]]()
