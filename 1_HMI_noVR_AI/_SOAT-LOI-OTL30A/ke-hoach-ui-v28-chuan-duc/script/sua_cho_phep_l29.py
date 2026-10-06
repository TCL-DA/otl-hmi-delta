# -*- coding: utf-8 -*-
"""L29 (vong sua G3): bo sung thiet-ke/cho-phep-doi-chuc-nang.json — 5 coil hien thi B15..B19 (macro nen MOD-07b), MOD-07c (START an bien cam,
   DNTD-29), DOCK-03 (Tay dao / Quat an bien cam, DNTD-34), KPD-01 (khung ban phim so 6 o nhap man 2, DNTD-32). Chay lai duoc (bo qua phan da co)."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
raw = open(P, 'rb').read()
d = json.loads(raw.decode('utf-8-sig'))
LK = '{Link2}1@'
COIL = {
    'B15': 'ly do khoa START "Chua nap ho so" = (W40001 == 0 va W40023 == 1 va W40119 != 1) — macro nen tinh (DNTD-29, L29). Trong trong v26; firmware chi doc B1-B20, chi dung coil 1-6',
    'B16': 'ly do khoa START "Cua xa dang mo" = (W40001 == 0 va W40008 != 0 va khong B15) — macro nen tinh (DNTD-29, L29); B3 = B15 hoac B16',
    'B17': 'ho so loi giua me tu dong = (W40001 != 0 va W40023 == 1 va W40119 != 1) — macro nen tinh (DNTD-33 a, PH-77, L29)',
    'B18': 'cham moc TP = (W40070 != 0) — macro nen tinh (DNTD-33 c, L29; NGU-NGHIA muc 12)',
    'B19': 'cham moc Xa = (W40083 != 0) — macro nen tinh (DNTD-33 c, L29; NGU-NGHIA muc 12)'}
for b, mo_ta in COIL.items():
    d['coil_moi'].setdefault(LK + b, mo_ta)
m = next(x for x in d['macro'] if x['ma'] == 'MOD-07b')
for k_ in ('phai_ghi', 'duoc_doi'):
    for b in COIL:
        if LK + b not in m['luat'][k_]:
            m['luat'][k_].append(LK + b)
if 'DNTD-29' not in m['yeu_cau']:
    m['yeu_cau'] += ', DNTD-29, DNTD-33 (L29)'
    m['ly_do'] += ' · L29: them 5 coil hien thi B15..B19 (ly do khoa START, ho so loi giua me, cham moc TP / Xa) — dung dac ta C5-nen o moi to hop'
MOI = [
    {'ma': 'MOD-07c', 'yeu_cau': 'R-MOD-03, R-SEM-04; DNTD-29 A (L29)', 'goi': 'AP3', 'pt': ['2:10'], 'khoa': {'InterLockViewMode': '0'},
     'ly_do': 'START giu khoa chieu bat B3 cua v26 (muc 0) nhung KHONG hien bien cam 38 px cua Delta (de nhan "Start batch" va bi lop che dong hau qua cat — '
              'PH-71); thay bang icon khoa 24 px (den doc B3) + dong ly do "Chua nap ho so" (B15) / "Cua xa dang mo" (B16)', 'bat_buoc': 'R-MOD-03'},
    {'ma': 'DOCK-03', 'yeu_cau': 'R-MOD-03, R-SEM-04; DNTD-30 + DNTD-34 A (L29)', 'goi': 'AP3', 'pt': ['2:11', '2:149'], 'khoa': {'InterLockViewMode': '0'},
     'ly_do': 'Tay dao / Quat lam nguoi giu khoa B6 cua v26 (firmware ghi) nhung KHONG hien bien cam Delta; khi B6 = 1 mot dong chung "Bo dieu khien dang khoa" '
              '/ "Locked by controller" che nhan hai o (duoi dock chi con 8 px — DNTD-34)', 'bat_buoc': 'R-MOD-03'},
    {'ma': 'KPD-01', 'yeu_cau': 'R-NAV-07; DNTD-32 A (L29)', 'goi': 'AP3', 'pt': ['2:64', '2:66', '2:108', '2:129', '2:137', '2:146'],
     'khoa': {'KeyPadLeft': '110', 'KeyPadTop': '100', 'KeyPadRight': '620', 'KeyPadBottom': '463', 'TitleHeight': '34'},
     'ly_do': 'ban phim so nam trong vung do thi (x 110-620, y 100-497 ke ca thanh tieu de 34 px — TitleHeight cong them duoi khung, do T-L29b), khong che BT, ET, '
              'dong ho me, chip / nut che do (R-NAV-07, PH-73). Khung do o T-L29 / T-L29b / T-L29c', 'bat_buoc': 'R-NAV-07'}]
co = {x['ma'] for x in d['doi_phan_tu']}
for x in MOI:
    if x['ma'] not in co:
        d['doi_phan_tu'].append(x)
if 'L29' not in d['ban']:
    d['ban'] += '; vong sua G3 L29 05/10/2026 (B15..B19, MOD-07c, DOCK-03, KPD-01)'
txt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
crlf = b'\r\n' in raw
if crlf:
    txt = txt.replace('\n', '\r\n')
open(P, 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + txt.encode('utf-8'))
print('ok', P)
