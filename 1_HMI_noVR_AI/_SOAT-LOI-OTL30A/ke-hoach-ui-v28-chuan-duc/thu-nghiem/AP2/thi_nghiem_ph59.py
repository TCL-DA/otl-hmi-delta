# -*- coding: utf-8 -*-
"""PH-59 (05/10/2026): mot luot `test_v28.py het` co phien HMIApp cua ban OTL30A-T-AP2 bi VE NHOE CA MAN
   (6898 diem khac anh doi chung ngoai o chu; cham vao nhan o lenh khong an), trong khi hai luot chay rieng dat 96/96.
   Thi nghiem nay do TAN SUAT: bat - chup - tat N cap phien (ban doi chung -0 roi ban that, dung thu tu cua bo test),
   moi phien chup 2 anh cach nhau 3 s. State rieng 'v28-thu'. Khong sua gi; chi do.
   python thi_nghiem_ph59.py [so_cap=8]"""
import hashlib, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import chay_T as C  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

C.STATE = 'v28-thu'
RA = os.path.join(HERE, 'ph59')
os.makedirs(RA, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8


def khac(a, b):
    d = ImageChops.difference(a, b).convert('L')
    return sum(d.histogram()[1:])


def phien(ban, ten):
    t0 = time.time()
    C.bat(ban)
    try:
        C.man(90, 2.0)
        a = C.chup(RA, ten + '_1')
        time.sleep(3.0)
        b = C.chup(RA, ten + '_2')
    finally:
        C.tat()
    return a, b, round(time.time() - t0, 1)


kq, mau = [], {}
for i in range(N):
    for ban in ('OTL30A-T-AP2-0', 'OTL30A-T-AP2'):
        ten = '%s_%02d' % ('doi-chung' if ban.endswith('-0') else 'that', i + 1)
        a, b, giay = phien(ban, ten)
        mau.setdefault(ban, a)                      # anh dau tien cua moi ban lam moc
        r = {'phien': ten, 'ban': ban, 'giay': giay, 'kich_thuoc': a.size,
             'khac_moc_anh1': khac(a, mau[ban]), 'khac_moc_anh2': khac(b, mau[ban]), 'anh1_khac_anh2': khac(a, b),
             'bam_anh1': hashlib.sha256(a.tobytes()).hexdigest()[:12]}
        kq.append(r)
        print(json.dumps(r, ensure_ascii=False))
tom = {}
for r in kq:
    tom.setdefault(r['ban'], {}).setdefault(r['bam_anh1'], []).append(r['phien'])
print('NHOM ANH THEO MA BAM:', json.dumps(tom, ensure_ascii=False, indent=1))
json.dump({'so_cap': N, 'phien': kq, 'nhom': tom}, open(os.path.join(HERE, 'ket-qua_ph59.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
