# -*- coding: utf-8 -*-
"""L26: thử bản vá v27a trên HMIApp (không board ảo): màn 1, đặt W40041 = mã, chờ, chụp dòng cảnh báo — EN rồi VI (W40057 = 1).
   State riêng 'v28-thu'. Ra fw-01/board-ao/v27a_chu/*.png + ket-qua.json."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HS, 'thu-nghiem'))
import chay_T as C  # noqa: E402

C.STATE = 'v28-thu'
RA = os.path.join(HS, 'fw-01', 'board-ao', 'v27a_chu').replace('\\', '/')
os.makedirs(RA, exist_ok=True)
HOP = (176, 96, 840, 120)                     # dòng cảnh báo mới nhất trên màn 1
kq = []
C.bat('OTL-30A-AI-1005-v27a')
try:
    C.man(1, 2.0)
    for lang in (0, 1):
        C.ghi('W40057', lang)
        time.sleep(2.0)
        for ma in (414, 417, 421):
            C.ghi('W40041', ma)
            time.sleep(3.0)
            ten = 'ma%d_%s' % (ma, 'vi' if lang else 'en')
            im = C.chup(RA, ten)
            C.phong(im, HOP, 2, '%s/%s_dong.png' % (RA, ten))
            kq.append({'ma': ma, 'ngon_ngu': 'VI' if lang else 'EN', 'W40041_doc_lai': C.doc('W40041')[0]})
            C.ghi('W40041', 0)
            time.sleep(1.5)
finally:
    C.tat()
json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(kq)
