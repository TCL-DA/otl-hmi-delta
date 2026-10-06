# -*- coding: utf-8 -*-
"""Soi 2 chỗ bộ soát che khuất báo trên AP4F: đèn "Locked by controller" (B6) trên dock, thẻ Gió chế độ áp hút (B11). Chỉ ĐO.
    python cham_diem_soi.py   -> cham-diem/soi_*.png + z_*.png (phóng to)"""
import json, os, sys, time
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
C, T3, t_exact, man = KB.C, KB.T3, KB.t_exact, KB.man
RA = HERE + '/cham-diem'


def phong(ten, hop):
    im = Image.open('%s/%s.png' % (RA, ten))
    return im.crop(hop).resize(((hop[2] - hop[0]) * 2, (hop[3] - hop[1]) * 2))


def main():
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4F.json', encoding='utf-8'))['ban'])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        for ng, w57 in (('EN', 0), ('VI', 1)):
            C.ghi('W40057', w57)
            C.ghi('B6', 1)
            time.sleep(2.0)
            C.chup(RA, 'soi_B6_man2_%s' % ng)
            C.ghi('B6', 0)
            C.ghi('$M47', 1)                                  # $M47 = 1: B11 = 0 -> thẻ Gió thành Áp hút (VisibleCondition 1 = hiện khi bit 0, như v26)
            time.sleep(3.0)
            C.chup(RA, 'soi_ap-hut_%s' % ng)
            print(ng, 'B11 =', C.doc('B11'), '$931 =', C.doc('$931'))
            C.ghi('$M47', 0)
            time.sleep(1.0)
    finally:
        C.tat()
    s = Image.new('RGB', (648, 330), 'white')
    for i, ng in enumerate(('EN', 'VI')):
        s.paste(phong('soi_B6_man2_' + ng, (700, 520, 1024, 600)), (0, 165 * i))
    s.save(RA + '/z_B6.png')
    s = Image.new('RGB', (936, 480), 'white')
    for i, ng in enumerate(('EN', 'VI')):
        s.paste(phong('soi_ap-hut_' + ng, (790, 90, 1024, 330)), (468 * i, 0))
    s.save(RA + '/z_ap-hut.png')


if __name__ == '__main__':
    main()
