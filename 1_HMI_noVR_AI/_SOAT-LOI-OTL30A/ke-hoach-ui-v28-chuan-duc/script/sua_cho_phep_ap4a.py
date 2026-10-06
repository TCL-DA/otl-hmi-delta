# -*- coding: utf-8 -*-
"""L33 (dựng AP4 đợt A): bổ sung thiet-ke/cho-phep-doi-chuc-nang.json + tệp bằng chứng CAN-01. Chạy lại được (bỏ qua phần đã có).
   doi_man MP-01 · xoa_trang_tri TT-AP4A · them_phan_tu VH-01 · NAV-01 (+ luat_macro) · doi_phan_tu NAV-02, KHOA-B2, DOT-01 · xoa_phan_tu CAN-01"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
raw = open(P, 'rb').read()
d = json.loads(raw.decode('utf-8-sig'))
MAN_A = ['5', '24', '25', '9', '30']
SK = [['CLOSESUBSCREEN', int(s)] for s in MAN_A]
LUAT_NAV = {'BeforeExecMacroLen': {'chi_noi_cuoi': True, 'duoc_ghi': [], 'su_kien': SK}}

d.setdefault('doi_man', [])
if not any(m['ma'] == 'MP-01' for m in d['doi_man']):
    d['doi_man'].append({'ma': 'MP-01', 'yeu_cau': 'DNTD-45 (L32, E-NAV / E-NAV2)', 'goi': 'AP4', 'man': MAN_A,
                         'khoa': {'Width': '1024', 'Height': '514', 'CenterSubScreen': '0', 'SubScreenX': '0', 'SubScreenY': '0'},
                         'ly_do': 'man phu cai dat 1024 x 514 o (0, 0): thanh duoi (dieu huong + dock) cua man nen lo ra va cham duoc (E-NAV)'})
if not any(m['ma'] == 'TT-AP4A' for m in d['xoa_trang_tri']):
    d['xoa_trang_tri'].append({'ma': 'TT-AP4A', 'yeu_cau': 'DNTD-39..42 (L32); luat DNTD-21', 'goi': 'AP4', 'man': MAN_A,
                               'ly_do': 'man 5, 24, 25, 9, 30 dung lai theo mockup G1 (03) va mockup AP4 dot A: khung, chu, vach cua v26 khong con cho'})
if not any(m['ma'] == 'VH-01' for m in d['them_phan_tu']):
    d['them_phan_tu'].append({'ma': 'VH-01', 'yeu_cau': 'R-NAV-01; DNTD-46 (L33)', 'goi': 'AP4', 'man': MAN_A, 'nhu_pt': '5:24',
                              'khac': {'GoToScreenID': ['2']},
                              'ly_do': "nut 'Van hanh' tren man phu cai dat = ban sao nut Exit 5:24 (goto, CloseScreen = 1), chi khac dich: man 2"})
for m in d['them_phan_tu']:
    if m['ma'] == 'NAV-01' and 'luat_macro' not in m:
        m['luat_macro'] = LUAT_NAV
        m['ly_do'] += ' · L33 (DNTD-45): mang Before Execute CLOSESUBSCREEN cho 5 man phu cai dat'
NEW = [
    {'ma': 'NAV-02', 'yeu_cau': 'DNTD-45 (L32, E-NAV2)', 'goi': 'AP4', 'pt': ['2:75', '2:87'], 'macro': ['BeforeExecMacroLen'], 'luat_macro': LUAT_NAV,
     'ly_do': 'nut dieu huong man nen dong man phu cai dat truoc khi chuyen man (CloseScreen = 1 khong dong duoc man phu — skill dopsoft-dpa buttons.md)'},
    {'ma': 'KHOA-B2', 'yeu_cau': 'R-MOD-03, R-SEM-04; DNTD-40 (L32)', 'goi': 'AP4',
     'pt': ['25:12', '25:16', '25:19', '25:21', '25:24', '25:26', '9:57', '9:2', '9:5', '9:7', '9:11', '9:16', '9:17', '9:27'],
     'khoa': {'InterLockViewMode': '0'},
     'ly_do': 'giu khoa B2 (dang co me) cua v26, an bien cam Delta; ly do = dong "Khoa khi dang co me" hien theo B2 + lop che lam gieng thanh o hien thi'},
    {'ma': 'DOT-01', 'yeu_cau': 'NGU-NGHIA muc 2.3 #6 ($M30 thang 0,1 C); Program.h:2483 ($M44 thang 0,1 kg); DNTD-44', 'goi': 'AP4',
     'pt': ['24:23', '30:16'], 'khoa': {'DotNum': '1'},
     'ly_do': 'o nhap hien 1 so le dung thang luu (0,1 C / 0,1 kg); gia tri luu khong doi'}]
co = {m['ma'] for m in d['doi_phan_tu']}
for m in NEW:
    if m['ma'] not in co:
        d['doi_phan_tu'].append(m)
if not any(m['ma'] == 'CAN-01' for m in d['xoa_phan_tu']):
    d['xoa_phan_tu'].append({'ma': 'CAN-01', 'yeu_cau': 'DNTD-43 (L32), PH-84', 'goi': 'AP4', 'pt': ['30:%s' % p for p in ('4', '6', '8', '10', '12', '14')],
                             'ly_do': 'o nhap $M38..$M43 (nguong / dung sai can) firmware 3.13 khong doc o dau ca (chi $M44)',
                             'dieu_kien': 'grep firmware: khong cho nao doc wThreshold*_R, dif*_R',
                             'dieu_kien_may': {'bang_chung': {'tep': 'thu-nghiem/AP4/CAN-01_M38-M43.json', 'truong': ['firmware', 'cach_do', 'so_do']}}})
if 'L33' not in d['ban']:
    d['ban'] += '; AP4 dot A L33 06/10/2026 (MP-01, TT-AP4A, VH-01, NAV-02, KHOA-B2, DOT-01, CAN-01)'
txt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
if b'\r\n' in raw:
    txt = txt.replace('\n', '\r\n')
open(P, 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + txt.encode('utf-8'))

# ---- bằng chứng CAN-01: đếm chỗ đọc trong firmware (đọc thật, không gõ tay)
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao'
TEN = ['wThresholdHigh_R', 'wThresholdMedium_R', 'wThresholdLow_R', 'difHigh_R', 'difMedium_R', 'difLow_R', 'vacuumTraction_R']
dem = {t: [] for t in TEN}
for root, _ds, fs in os.walk(FW):
    if any(x in root for x in ('.pio', '.git', 'tools', 'docs', 'html')):
        continue
    for f in fs:
        if not f.endswith(('.h', '.cpp')) or 'v3.5' in f:
            continue
        p = os.path.join(root, f)
        for n, l in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
            code = l.split('//')[0]
            for t in TEN:
                if re.search(r'\b%s\b' % t, code) and '#define' not in code:
                    # chỉ CHÉP từ bản đọc HMI vào RAM (Modbus_Master.h: 'if (X_R != X_R_CP) { X_R = X_R_CP; }') — không phải dùng
                    chep = re.search(r'\b%s\s*(!=|=)\s*%s_CP\b' % (t, t), code) is not None
                    dem[t].append(('chep' if chep else 'dung', '%s:%d' % (os.path.relpath(p, FW).replace('\\', '/'), n)))
so_do = [{'ten': t, 'cho_chep_tu_hmi': [c for k_, c in v if k_ == 'chep'], 'cho_dung': [c for k_, c in v if k_ == 'dung'],
          'dat': (not [1 for k_, _c in v if k_ == 'dung']) if t != 'vacuumTraction_R' else any(k_ == 'dung' for k_, _c in v)} for t, v in dem.items()]
bc = {'ma': 'CAN-01', 'ket_qua': 'DAT' if all(x['dat'] for x in so_do) else 'LOI', 'nguon_sha256_16': '7351ef51786ad029',
      'firmware': 'cay ma %s (commit ca36125 + thay doi chua commit), bo .pio, tools, Define v3.5.h' % FW,
      'cach_do': 'tim moi cho dung ten macro doc o $M38..$M44 trong .h/.cpp, bo dong #define va chu thich; 6 o dau phai 0 cho doc, $M44 phai co',
      'so_do': so_do}
os.makedirs(os.path.join(HS, 'thu-nghiem', 'AP4'), exist_ok=True)
json.dump(bc, open(os.path.join(HS, 'thu-nghiem', 'AP4', 'CAN-01_M38-M43.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok —', bc['ket_qua'], {x['ten']: (len(x['cho_chep_tu_hmi']), x['cho_dung']) for x in so_do})
