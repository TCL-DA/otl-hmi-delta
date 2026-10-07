# -*- coding: utf-8 -*-
"""Buoc B0: so ma bam hien tai voi moc goc trong trang-thai.json. Ma thoat 1 neu lech.
   Tham so tuy chon: ten goi -> kiem goi do co nam trong goi_duoc_phep khong."""
import os, sys, json, hashlib

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao'
st = json.load(open(os.path.join(HS, 'trang-thai.json'), encoding='utf-8'))
mg = st['moc_goc']


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


lech = []


def so(ten, p, mong):
    try:
        co = h16(p)
    except OSError as e:
        co = 'KHONG DOC DUOC'
    ok = co == mong
    if not ok:
        lech.append(ten)
    print('%s %-46s %s%s' % ('KHOP' if ok else 'LECH', ten, co, '' if ok else '  (moc goc %s)' % mong))


for k in ('nguon_v26', 'hien_trang_v27', 'hmiapp_100'):
    so(k, mg[k]['file'], mg[k]['sha256_16'])
for f, h in mg['firmware']['file_da_doc_sha256_16'].items():
    so(f, FW + '/' + f, h)
for f, h in mg['ho_so_sha256_16'].items():
    so(f, os.path.join(HS, f), h)
for f, h in mg.get('thiet_ke_G1', {}).items():    # Rev 5: thiet ke dong bang o cong G1 (doi phai qua DNTD)
    if not f.startswith('_'):
        so(f, os.path.join(HS, f), h)
tv = next(x for x in ('thu_vien_AP4I', 'thu_vien_AP4H', 'thu_vien_AP4G','thu_vien_AP4F', 'thu_vien_AP4E', 'thu_vien_AP4C', 'thu_vien_AP4A', 'thu_vien_G3c', 'thu_vien_G3b', 'thu_vien_G3', 'thu_vien_G2') if x in mg)   # moc moi nhat: G2 (PH-65) -> G3 (L27) -> G3b (L29) -> G3c (L30/L32) -> AP4A (L33; PH-89 L33 ghi moc ma quen them vao day) -> AP4C (L40) -> AP4E (L42: dot D, E) -> AP4F (L46: dot F, o guong co HMI)
print('moc thu vien: %s' % tv)
for f, h in mg.get(tv, {}).items():               # thu vien AP2 (+ AP3) + hai danh sach dong bang (doi phai co lenh, ghi moc moi)
    if not f.startswith('_'):
        so(f, os.path.join(HS, f), h)

print('rev %s | cho_phep_thi_cong=%s | goi_duoc_phep=%s' % (st['rev'], st['cho_phep_thi_cong'], st['goi_duoc_phep']))
for g in sys.argv[1:]:
    ok = st['cho_phep_thi_cong'] and g in st['goi_duoc_phep']
    print('%s goi %s' % ('DUOC PHEP' if ok else 'CHUA DUOC PHEP', g))
    if not ok:
        lech.append('goi ' + g)
print('KET QUA B0: %s' % ('DAT' if not lech else 'DUNG — %s' % lech))
sys.exit(1 if lech else 0)
