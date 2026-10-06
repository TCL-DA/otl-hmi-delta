# -*- coding: utf-8 -*-
"""Chot so L33 ('Dung dot A ngay', DNTD-46 them nut 'He thong'): dot A AP4 (man phu cai dat 5, 24, 25, 9, 30) da dung + kiem.
   Chay SAU khi: ui_g4.py dung (dung_AP4A.json), test_v28 het (ket-qua_*.json o thu-nghiem/AP2), thu-nghiem/AP4/kiem_dot_a.py (kiem-A/ket-qua.json).
   Ghi moc_goc.thu_vien_AP4A. Chay lai duoc."""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP4 = os.path.join(HS, 'thu-nghiem', 'AP4')
AP2 = os.path.join(HS, 'thu-nghiem', 'AP2')
MCP = 'F:/Project/112_Quanly/mcp-dpa/dpa_exact.py'


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def dem(p):
    d = json.load(open(p, encoding='utf-8'))
    return '%d/%d' % (sum(1 for x in d if x['dat']), len(d))


V28 = {ph: dem(os.path.join(AP2, 'ket-qua_%s.json' % ph)) for ph in ('don-vi', 'dung', 'bien-dich', 'chay')}
CHAM = dem(os.path.join(AP4, 'kiem-A', 'ket-qua.json'))
DUNG = json.load(open(os.path.join(AP4, 'dung_AP4A.json'), encoding='utf-8'))
print('test_v28:', V28, '| cham dot A:', CHAM, '| ban', os.path.basename(DUNG['ban']), DUNG['sha256_16'])
if any(a != b for a, b in (v.split('/') for v in list(V28.values()) + [CHAM])) or h16(DUNG['ban']) != DUNG['sha256_16']:
    raise SystemExit('LOI: kiem lai chua dat hoac ban da doi')

P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['lenh_thi_cong']['L33'] = ("'Dung dot A ngay' + DNTD-46 'Them nut He thong' (06/10/2026) => dung dot A AP4 (ui_g4.py) cong don tren chuoi AP3; "
                             "KHONG gom: dot B-E, nap panel/board, commit")
co = {x['ma'] for x in t['de_nghi_thay_doi']}
if 'DNTD-46' not in co:
    t['de_nghi_thay_doi'].append({'ma': 'DNTD-46', 'tom_tat': 'Hang tieu de man cai dat: nut Exit cu (-> man 9) doi thanh nut "He thong"; "Van hanh" la ban sao tro man 2',
                                  'quyet_dinh': 'DUYET (L33): them nut "He thong"'})
t['dntd_ke_tiep'] = 'DNTD-47'
mg = t['moc_goc']
DS = [f for f in mg['thu_vien_G3c'] if not f.startswith('_')] + ['../../_script/ui_g4.py', 'thu-nghiem/AP4/kiem_dot_a.py']
tv = {f: h16(os.path.join(HS, f)) for f in DS}
doi = [os.path.basename(f) for f in DS if tv[f] != mg['thu_vien_G3c'].get(f)]
mg['thu_vien_AP4A'] = dict([('_ghi_chu', 'Sau L33 (dot A AP4): test_v28 het %s; cham dot A %s tren ban %s %s; AP3b dung lai van 7305dcc22786f6ff. '
                             'Doi tiep phai co lenh va ghi moc moi' % (', '.join('%s %s' % kv for kv in V28.items()), CHAM,
                                                                      os.path.basename(DUNG['ban']), DUNG['sha256_16']))] + list(tv.items()))
mg['cong_cu_mcp_doi'] = {MCP: h16(MCP), '_ghi_chu': 'PH-75 (L30) + PH-87 (L33): X3 dung thay_nhau; X4 bo qua nut 1.x / 12.x Style 3 hoac 259. '
                                               'Ban truoc L33: luu-tru/truoc-L33/dpa_exact.py; test_v7 15/15, test_cau_truc 3/3'}
t['ap4_dot_a_06_10'] = {
    'lenh': 'L33', 'trang_thai': 'DOT A DUNG XONG + KIEM DAT — chua nap, chua commit',
    'ban': [DUNG['ban'], DUNG['sha256_16']], 'dung': '_script/ui_g4.py dung (cong don ui_g3.dung(them=dot_a))',
    'ket_qua': {'validate': 'ok, repack trung tung byte', 'bo_gac': '1 vi pham da biet: XOA 2:74 DNTD-11 (can DNTD-11b — o $M23 man ho so, dot B)',
                'bien_dich': 'dat (dpa_build)', 'lint_chinh_xac_5_man': 'EN 0, VI 0 loi that (15 cap thay nhau theo B2/B8 loai tru dung)',
                'cham_HMIApp': CHAM + ' (thu-nghiem/AP4/kiem_dot_a.py)', 'test_v28': V28, 'anh': 'thu-nghiem/AP4/xem-A/ (20 man + 4 to ghep, EN/VI, B2 = 0/1)'},
    'phat_hien': {
        'PH-86': 'Report List 12.7: byte cao cua Style chon noi luu bao cao; Style 0..4 -> "HMI does not support SMC card", khong bien dich. '
                 'Style 256 (v26) ve vien vuong de khung bo; dung 259 = 256 + 3. HMIApp khong mo phong Report List (ca v26) -> CHUA KIEM CHUC NANG, kiem tren panel that',
        'PH-87': 'Lint chinh xac (mcp-dpa): X3 chua dung luat "cung bit, muc nguoc" cua PH-75 (bao gia 15 cap ly do khoa / can quyen dich vu); '
                 'X4 chi bo qua nut Type 1 Style 3, sot 12.x — DA SUA CA LOAI',
        'PH-88': 'ui_kit_v28._lop_ngoai danh khoa theo pid -> trung giua cac man (chip trang thai man 24 bi an) — DA SUA: khoa "sid:pid"'},
    'lech_mockup_can_bao': ['man 9 o 0 = "Menu he thong panel" (12.6, nut cu cua v26), khong phai "Tai khoan"',
                            'cham cong tac mau toi theo D1 (mockup ve xanh)', 'tieu de VI rut gon cho vua 1 dong',
                            'man 5 dai duoi: chua hien ten nguoi dang nhap (chi "Tai khoan va mat khau" + Quan ly + Dang xuat)',
                            'cong tac giu hop xac nhan "Are you sure?" cua v26 (ConFirmWindow = 1)'],
    'viec_tiep': 'thiet ke bo sung dot B-E (man 19, 10, 14, 15, 17/18/20, man 1) cho chu may duyet roi moi dung; DNTD-11b o dot B',
    'ph_ke_tiep': 'PH-89', 'dntd_ke_tiep': 'DNTD-47'}
t['goi_viec']['AP4'] = 'DANG LAM — dot A dung xong + kiem dat (L33); dot B-E chua thiet ke'
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P), '| thu vien doi so voi G3c:', doi)

HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
NK = open(os.path.join(HS, 'NHAT-KY.md'), encoding='utf-8-sig').read()
if '| PH-86 |' not in NK:
    open(HD, 'a', encoding='utf-8').write('\n'.join([
        'TC¦AP4.A¦Dựng đợt A: màn phụ cài đặt 5, 24, 25, 9, 30 (1024 × 514, CLOSESUBSCREEN trên nút điều hướng màn nền, hàng tiêu đề Vận hành / Hệ thống / Trước / Sau, thẻ dày 3×3, lý do khoá B2 / B8)¦`_script\\ui_g4.py dung`¦AP3b `7305dcc2`¦`%s` `%s`¦✅ validate; bộ gác còn 1 đã biết (DNTD-11, đợt B); lint chính xác 5 màn EN/VI 0; chạm HMIApp %s; test_v28 %s¦`thu-nghiem\\AP4\\xem-A\\`, `kiem-A\\ket-qua.json`' % (
            os.path.basename(DUNG['ban']), DUNG['sha256_16'], CHAM, ', '.join('%s %s' % kv for kv in V28.items())),
        'PH¦PH-86¦AP4.A¦Report List 12.7: Style 0…4 -> DIAScreen "HMI does not support SMC card" (byte cao = nơi lưu); Style 256 vẽ viền vuông đè khung bo¦thấp¦Thư viện (ui_g4.the_nut)¦`thi_nghiem_report.py`, `thi_nghiem_report2.py`, `T-REPORT2\\man30.png`¦ĐÃ SỬA — Style 259; ⚠ HMIApp không mô phỏng Report List: kiểm chức năng trên panel thật',
        'PH¦PH-87¦AP4.A¦Lint chính xác: X3 chưa dùng luật "cùng bit, mức ngược" (PH-75 chỉ sửa X4/X9); X4 sót nút 12.x Style 3¦thấp¦Công cụ (mcp-dpa dpa_exact.py)¦lint 5 màn đợt A: 19 báo giả¦ĐÃ SỬA CẢ LOẠI — test_v7 15/15, test_cau_truc 3/3',
        'PH¦PH-88¦AP4.A¦`Kit._lop_ngoai` đánh khoá theo pid -> trùng giữa các màn, chip trạng thái màn 24 bị ẩn¦trung bình¦Thư viện (ui_kit_v28)¦`xem-A\\to_en_B2-1.png` (trước sửa)¦ĐÃ SỬA — khoá `sid:pid`; AP3b dựng lại vẫn `7305dcc2`',
        'DN¦ĐNTĐ-46¦Hàng tiêu đề màn cài đặt¦Nút Exit cũ đi màn 9; cần nút về màn vận hành¦Thêm nút "Hệ thống" (→ 9) + "Vận hành" (→ 2)¦**DUYỆT (L33)**']) + '\n')
    print('hang doi nhat ky: + 5 dong (chay nk.py)')
