# -*- coding: utf-8 -*-
"""AP1 buoc 6 (ca kiem P06, yeu cau R-ICO-01) - do bo icon PNG ban mau muc:
   net = trung vi do dai cac doan muc ngan (<= 6 px) theo hang va theo cot, nguong alpha 128 -> dat khi 1,5 .. 2,5 px
   phu muc = tong alpha / (co x co) -> R-ICO-01 ghi 0,12 .. 0,25
   python do_icon.py  -> do-icon.json ; in bang tom tat theo co"""
import glob, json, os, sys
import numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
NET = (1.5, 2.5)
PHU = (0.12, 0.25)


def doan(m):
    ra = []
    for hang in m:
        n = 0
        for o in hang:
            if o:
                n += 1
            elif n:
                ra.append(n)
                n = 0
        if n:
            ra.append(n)
    return ra


def do(p):
    a = np.array(Image.open(p).convert('RGBA'))[:, :, 3].astype(float)
    m = a >= 128
    d = [x for x in doan(m) + doan(m.T) if x <= 6]
    return (float(np.median(d)) if d else 0.0), float(a.sum() / 255.0 / a.size)


def thuoc():
    """Thuoc chuan: hinh chu thap ngang + doc ve qua CHINH ham ve() cua ve_icon.py -> do day that cua net o tung co.
       (Cach do theo hang/cot cho so lon hon voi net cheo va cong: doan cat qua net nghieng dai w / sin(goc).)"""
    sys.path.insert(0, HERE)
    import ve_icon as V
    svg = V.DAU + '<path d="M4 12h16"/><path d="M12 4v16"/></svg>'
    ra = {}
    for co in (24, 28, 40):
        a = np.array(V.ve(svg, co, '#1B1F24'))[:, :, 3].astype(float) >= 128
        doc = [x for x in doan(a.T) if x <= 6]             # cat ngang qua net ngang
        ngang = [x for x in doan(a) if x <= 6]               # cat doc qua net doc
        ra[str(co)] = {'net_ngang': float(np.median(doc)), 'net_doc': float(np.median(ngang))}
        print('thuoc chuan co %d: net ngang %.1f px, net doc %.1f px' % (co, ra[str(co)]['net_ngang'], ra[str(co)]['net_doc']))
    return ra


def main():
    th = thuoc()
    kq = {}
    for p in sorted(glob.glob(os.path.join(HERE, '*_muc.png'))):
        ten, co, _ = os.path.basename(p)[:-4].rsplit('_', 2)
        net, phu = do(p)
        kq.setdefault(ten, {})[co] = {'net': net, 'phu': round(phu, 3)}
    tom = {}
    for co in ('24', '28', '40'):
        nets = [v[co]['net'] for v in kq.values()]
        phus = [v[co]['phu'] for v in kq.values()]
        ngoai_net = sorted(t for t, v in kq.items() if not NET[0] <= v[co]['net'] <= NET[1])
        ngoai_phu = sorted('%s %.3f' % (t, v[co]['phu']) for t, v in kq.items() if not PHU[0] <= v[co]['phu'] <= PHU[1])
        tom[co] = {'net_min': min(nets), 'net_max': max(nets), 'phu_min': min(phus), 'phu_max': max(phus),
                   'phu_trung_vi': round(float(np.median(phus)), 3), 'ngoai_net': ngoai_net, 'ngoai_phu': ngoai_phu}
        print('co %s: net %.1f..%.1f px (%s) | phu muc %.3f..%.3f, trung vi %.3f | ngoai 0,12-0,25: %d/%d %s' % (
            co, min(nets), max(nets), 'DAT' if not ngoai_net else 'LOI ' + ', '.join(ngoai_net), min(phus), max(phus),
            tom[co]['phu_trung_vi'], len(ngoai_phu), len(kq), ', '.join(ngoai_phu)))
    json.dump({'nguong': {'net': NET, 'phu': PHU}, 'thuoc_chuan': th, 'tom_tat': tom, 'icon': kq}, open(os.path.join(HERE, 'do-icon.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
