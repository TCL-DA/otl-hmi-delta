# -*- coding: utf-8 -*-
"""Lenh L30 (05/10/2026): dong cong G3 (PH-74 sang AP4), cho sua PH-75, 76, 78, 79, 83, mo goi AP4. Chay mot lan; chay lai bo qua phan da co."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['lenh_thi_cong']['L30'] = ("hoi di (05/10/2026, tra loi 3 cau sau vong sua G3) => chu may chon: DONG cong G3 (PH-74 man phu Cai dat sang AP4 dot E); "
                             "sua luon PH-83 (bai thu KB6), PH-78 (o 'Cai' nhiet nap 1 chu so le), PH-79 (chu thich PH-58 trong test_v28), PH-75/76 (lint + bo gac "
                             "phat hanh); sau do LAM AP4, dung o cong G4. KHONG gom: nap board/panel, commit, push, AP0-P, FW-02, sua v26/v27")
t['cong']['G3'] = ('DAT (05/10/2026, lenh L30) — sau vong sua L29: test_ap3 tinh 14/0, hmi 46/1, board 21/0; test_v28 255/18/11/100. '
                   'Con PH-74 (man phu Cai dat che BT) chuyen AP4 dot E. bao-cao/G3b_vong-sua.md')
t['goi_viec']['AP3'] = 'XONG — cong G3 DAT 05/10/2026 (L30). Ban OTL-30A-AI-1005-v28-AP3b.dpa 020bed7bda3fb06d; thu vien moc_goc.thu_vien_G3b'
if 'AP4' not in t['goi_duoc_phep']:
    t['goi_duoc_phep'].append('AP4')
t['g3_vong_sua_05_10']['trang_thai'] = 'XONG — cong G3 DAT (L30)'
t['l30_05_10'] = {'lenh': 'L30', 'viec': ['PH-83', 'PH-78', 'PH-79', 'PH-75', 'PH-76', 'AP4 (dung o G4)'], 'no_tu_G3': ['PH-74 -> AP4 dot E'],
                  'trang_thai': 'DANG LAM', 'ph_ke_tiep': 'PH-84', 'dntd_ke_tiep': 'DNTD-38'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
open(HD, 'a', encoding='utf-8').write(
    'TC¦L30.1¦Nhận lệnh L30: ĐÓNG cổng G3 (PH-74 sang AP4 đợt E); sửa PH-83, 78, 79, 75, 76; mở gói AP4¦`script\\ghi_l30.py`¦cổng G3 chờ duyệt¦'
    '`trang-thai.json` (cong.G3 = ĐẠT, goi_duoc_phep + AP4)¦✅ G3 ĐẠT; AP4 được phép¦`trang-thai.json → l30_05_10`\n')
print('ok — chay script/nk.py')
