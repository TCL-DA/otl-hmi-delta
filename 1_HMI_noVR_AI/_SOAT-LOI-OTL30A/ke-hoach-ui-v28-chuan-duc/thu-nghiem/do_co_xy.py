# -*- coding: utf-8 -*-
"""AP0 / T-CURVE bo sung: do xem co ve / co xoa cua tu dieu khien do thi (W40052) co lam do thi X-Y 8.2 ve khong.
   Lan 1 (giu 1,4 s moi bit): khong bit nao co tac dung, co khong tu ve 0 -> nghi do khoi dieu khien doc cham (doi man qua W40050 mat ~2,3 s).
   Lan 2 (file nay): giu toi 8 s, do thoi diem co tu ve 0 va thoi diem hinh doi.
   python do_co_xy.py <build>"""
import json, sys, time
sys.argv, build = ['do_co_xy'], sys.argv[1]
import chay_T as C
d = C.thu_muc('CURVE')
kq = []
C.bat(build)
try:
    C.man(2)
    n = 20
    C.ghi('$800', [30 * k for k in range(n)])
    C.ghi('$830', [1000 + 95 * k for k in range(n)])
    C.ghi('$860', n)
    time.sleep(1.0)
    goc = C.chup(d, 'co_%s_goc' % build[-6:])
    pg = goc.load()
    for ten, v in (('ve_co3', 4), ('xoa_co3', 1024), ('ve_co3_lan2', 4), ('ve_co1', 1), ('ve_co2', 2), ('ve_co4', 8)):
        C.ghi('W40052', v)
        t0 = time.time()
        t_ve0 = t_doi = None
        while time.time() - t0 < 8.0:
            time.sleep(0.25)
            if t_ve0 is None and C.doc('W40052')[0] == 0:
                t_ve0 = round(time.time() - t0, 2)
            im = C.chup(d, 'co_%s_%s' % (build[-6:], ten))
            px = im.load()
            doi = sum(1 for y in range(48, 485, 3) for x in range(46, 826, 3) if px[x, y] != pg[x, y])
            if doi and t_doi is None:
                t_doi = round(time.time() - t0, 2)
            if t_ve0 is not None and time.time() - t0 > t_ve0 + 1.5:
                break
        r = {'buoc': ten, 'ghi_W40052': v, 'giay_co_tu_ve_0': t_ve0, 'giay_hinh_doi': t_doi, 'diem_khac_goc_(luoi 3 px)': doi, 'xam_128': C._xam_nen(im)}
        kq.append(r)
        print(r)
        C.ghi('W40052', 0)
        time.sleep(0.5)
finally:
    C.tat()
json.dump(kq, open('%s/ket-qua_co-xy_%s.json' % (d, build[-6:]), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
