# -*- coding: utf-8 -*-
"""AP3: biên dịch bản AP3 rồi chụp nhanh màn 2 ở vài trạng thái trên HMIApp (không board ảo) để SOÁT BẰNG MẮT trước khi đo.
   python xem_nhanh.py [ten ban .dpa]   -> thu-nghiem/AP3/xem/*.png + to_xem.png"""
import glob, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import chay_T as C  # noqa: E402
import t_exact  # noqa: E402

GOC = 'F:/Project/113_HMI/1_HMI_noVR_AI'
ban = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(GOC + '/OTL-30A-AI-*-v28-AP3.dpa'))[-1]
b = t_exact.dpa_build(ban)
print('biên dịch:', {k: b.get(k) for k in ('build', 'cache', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi', 'loi_cau_truc')})
if not b.get('build'):
    raise SystemExit('không biên dịch được')
C.STATE = 'v28-thu'
RA = HERE + '/xem'
os.makedirs(RA, exist_ok=True)
NEN = (('W40061', 1662), ('W40062', 2284), ('W40063', -35), ('W40064', 35), ('W40068', 5), ('W40069', 12), ('W40065', 600), ('W40067', 530),
       ('W40085', 4950), ('W40086', 80), ('W40016', 5), ('W40070', 934), ('W40071', 1), ('W40072', 15), ('W40082', 2000), ('W40060', 0),
       ('$M36', 55), ('$M34', 75), ('$M35', 60), ('$M48', 120), ('$M20', 160), ('$M21', 196), ('$M23', 2000), ('$M37', 1), ('$M47', 0))
TT = {
    'a_ranh-thuong': (('W40001', 0), ('W40023', 0), ('W40015', 0), ('W40082', 0), ('W40083', 0), ('W40119', 0), ('W40008', 0)),
    'b_dang-rang-tu-dong': (('W40023', 1), ('W40119', 1), ('W40001', 1), ('W40015', 2), ('W40082', 2000), ('W40083', 0), ('W40094', 1), ('W40095', 1),
                            ('W40074', 4), ('W40075', 41), ('W40060', 1), ('W40007', 1)),
    'c_ap-hut_gas-khong-tat': (('$M47', 1), ('$M37', 0)),
    'd_mat-ket-noi': (('$970', 1),),
}
ds = []
C.bat(os.path.basename(b['build']))
try:
    C.man(2, 2.5)
    for a, v in NEN:
        C.ghi(a, v)
    for lang in (0, 1):
        C.ghi('W40057', lang)
        time.sleep(3.0)
        for ten, ghi in TT.items():
            for a, v in ghi:
                C.ghi(a, v)
            time.sleep(2.2)
            doc = {a: C.doc(a)[0] for a in ('B3', 'B5', 'B10', 'B11', 'B12', 'B13', 'B14', 'W40001', 'W40151', '$970')}
            t = '%s_%s' % (ten, 'vi' if lang else 'en')
            C.chup(RA, t)
            ds.append((t, RA + '/' + t + '.png'))
            print(t, doc)
        for a, v in TT['a_ranh-thuong'] + (('$M47', 0), ('$M37', 1), ('$970', 0), ('W40094', 0), ('W40095', 0), ('W40060', 0), ('W40007', 0)):
            C.ghi(a, v)
        time.sleep(1.5)
finally:
    C.tat()
C.ghep(HERE + '/to_xem.png', 2, ds, he_so=0.5)
print('xong', len(ds), 'ảnh')
