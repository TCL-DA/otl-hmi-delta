# -*- coding: utf-8 -*-
"""Dung o cong G3 (L26; L27 DNTD-24 "ghi moc thu vien moi o G3"): ghi moc_goc.thu_vien_G3 = ma bam thu vien AP2 da sua
theo L27/L28 + hai file moi cua AP3 (ui_g3.py, test_ap3.py) + hai danh sach + bo xep che do ve. B0 kiem moc MOI NHAT.
Chay SAU khi test_v28.py het (thu vien da doi) va test_ap3.py da chay tren chinh cac file nay.
   python script/ghi_moc_G3.py <ghi chu ket qua het>"""
import hashlib
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TT = os.path.join(HS, 'trang-thai.json')
DS = ['../../_script/ui_kit_v28.py', '../../_script/ui_parts_v28.py', '../../_script/ui_guard2.py', '../../_script/ui_macro28.py',
      '../../_script/mau_macro_c5.py', '../../_script/test_v28.py', '../../_script/ui_g3.py', '../../_script/test_ap3.py',
      'thiet-ke/cho-phep-doi-chuc-nang.json', 'thiet-ke/nhan-chuc-nang.json', 'thu-nghiem/AP2/che_do_ve.py']


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


st = json.load(open(TT, encoding='utf-8'))
mg = st['moc_goc']
g2 = mg.get('thu_vien_G2', {})
moc = {'_ghi_chu': ('Dung o cong G3 %s (lenh L26; L27 DNTD-24): thu vien AP2 sua theo L27 (DNTD-21..24) va L28 (DNTD-25, 27) + ui_g3.py, '
                    'test_ap3.py cua AP3. %s. Doi tiep phai co lenh cua chu may va ghi moc moi; B0 kiem moc nay thay thu_vien_G2'
                    % (time.strftime('%d/%m/%Y %H:%M'), ' '.join(sys.argv[1:]) or 'test_v28 het: xem nhat ky'))}
doi = []
for f in DS:
    moc[f] = h16(os.path.join(HS, f))
    if f in g2 and g2[f] != moc[f]:
        doi.append(f)
    print('%s  %s%s' % (moc[f], f, '' if f not in g2 else ('  (G2 %s — DOI)' % g2[f] if g2[f] != moc[f] else '  (khong doi tu G2)')))
mg['thu_vien_G3'] = moc
tvs = st.get('thu_vien_dang_sua')
if isinstance(tvs, dict):
    tvs['da_ghi_moc'] = 'moc_goc.thu_vien_G3 %s — doi so voi G2: %s' % (time.strftime('%d/%m %H:%M'), ', '.join(os.path.basename(x) for x in doi))
json.dump(st, open(TT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
open(TT, 'a', encoding='utf-8').write('\n')
print('da ghi moc_goc.thu_vien_G3 (%d file, %d doi so voi G2)' % (len(DS), len(doi)))
