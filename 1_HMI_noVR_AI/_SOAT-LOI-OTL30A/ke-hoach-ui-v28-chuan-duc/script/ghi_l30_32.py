# -*- coding: utf-8 -*-
"""Chot so L30 (sua PH-75/76/78/79/83), L31 (AP4 buoc 0: thiet ke bo sung), L32 (duyet dot A, bo 6 o can, dieu huong, sua PH-85).
   Chay SAU khi l32_test_ap3_{tinh,hmi,board}.log da xong. Ghi moc_goc.thu_vien_G3c (thu vien sau L30/L32) neu kiem lai dat
   (con dung 1 loi PH-74 man phu Cai dat). Chay lai duoc."""
import collections, hashlib, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G3S = os.path.join(HS, 'thu-nghiem', 'AP3', 'G3s')
G3B = os.path.join(HS, 'thu-nghiem', 'AP3', 'G3b')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


V28 = dict(re.findall(r'KET QUA (\S+): (.+)', open(os.path.join(G3S, 'l30_test_v28_het.log'), encoding='utf-8', errors='replace').read()))
AP3, LOI = {}, []
for p in ('tinh', 'hmi', 'board'):
    d = json.load(open(os.path.join(G3B, 'ket-qua_%s.json' % p), encoding='utf-8'))
    AP3[p] = dict(collections.Counter(x['ket_qua'] for x in d))
    LOI += [x['ma'] + ' ' + x['muc'][:80] for x in d if x['ket_qua'] == 'LOI']
DUNG = json.load(open(os.path.join(HS, 'thu-nghiem', 'AP3', 'dung_AP3.json'), encoding='utf-8'))
la = [x for x in LOI if 'cai-dat_man-phu-1' not in x]
print('test_v28 L30:', V28, '| test_ap3 L32:', AP3, '| loi:', LOI)
if la or h16(DUNG['ban']) != DUNG['sha256_16']:
    raise SystemExit('LOI: kiem lai chua dat (%s) hoac ban da doi' % la)

P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['lenh_thi_cong']['L31'] = ("chon 'Thiet ke bo sung truoc' (05/10/2026) => AP4 buoc 0: mockup cho kieu man chua co bo cuc duyet o G1 (UI/UX Pro Max, token G1), "
                             "bang anh xa v26 -> v28, danh sach DNTD; dung cho chu may duyet roi moi dung .dpa. Lam dot A truoc (man 5, 24, 25, 9, 30)")
t['lenh_thi_cong']['L32'] = ("tra loi 4 cau (06/10/2026) => duyet thiet ke dot A (DNTD-39..42, 44 phuong an A; them icon do-sang); DNTD-43 bo 6 o can $M38..$M43 "
                             "(firmware khong doc); DNTD-45 'thu them roi quyet' -> E-NAV2 dat -> Claude quyet cach 1 (man phu 1024x514 + CLOSESUBSCREEN tren nut "
                             "dieu huong man nen; ABW-05); PH-85 sua ngay. KHONG gom: dung dot B-E khi chua co thiet ke duyet, nap, commit")
DN = [('DNTD-38', 'O "Cai" nhiet nap (PH-78) khong du cho 1 chu so le (28 px < 34,5) — giu so nguyen', 'DUYET (L30): giu so nguyen; so day du xem o man Ho so'),
      ('DNTD-39', 'Man cai dat day 3x3 (24, 25, 9, 30), o nhap 116x56 (ABW-04)', 'DUYET A (L32)'),
      ('DNTD-40', 'Ly do khoa tren man cai dat: o khoa B2 thanh o hien thi + "Khoa khi dang co me", an bien cam Delta', 'DUYET A (L32)'),
      ('DNTD-41', 'Cong tac bat/tat: cham + chu Bat/Tat, 2 dong hau qua', 'DUYET A (L32)'),
      ('DNTD-42', 'Man 9 he thong: the nut mo chuc nang, xa khay, cam bien ap, do PID gio; icon do-sang moi', 'DUYET A (L32)'),
      ('DNTD-43', 'PH-84: 6 o can $M38..$M43 firmware 3.13 khong doc', 'DUYET A (L32): bo 6 o, man 30 con $M44'),
      ('DNTD-44', 'Bang chu moi dot A (bao-cao/AP4_thiet-ke-bo-sung_dot-A.md muc 3)', 'DUYET (L32)'),
      ('DNTD-45', 'Dieu huong man cai dat: man phu 1024x514 + CLOSESUBSCREEN (E-NAV, E-NAV2)', 'DUYET (L32, Claude quyet theo lenh "thu them roi quyet"): cach 1; ABW-05')]
co = {x['ma'] for x in t['de_nghi_thay_doi']}
for ma, tt, qd in DN:
    if ma not in co:
        t['de_nghi_thay_doi'].append({'ma': ma, 'tom_tat': tt, 'quyet_dinh': qd})
t['dntd_ke_tiep'] = 'DNTD-46'
mg = t['moc_goc']
DS = [f for f in mg['thu_vien_G3b'] if not f.startswith('_')]
tv = {f: h16(os.path.join(HS, f)) for f in DS}
doi = [os.path.basename(f) for f in DS if tv[f] != mg['thu_vien_G3b'][f]]
mg['thu_vien_G3c'] = dict([('_ghi_chu', 'Sau L30 (PH-76, 79, 83) va L32 (PH-85): test_v28 het L30 %s; test_ap3 L32 tren ban %s %s. Doi tiep phai co lenh va ghi moc moi'
                            % (', '.join('%s %s' % kv for kv in V28.items()), os.path.basename(DUNG['ban']), DUNG['sha256_16']))] + list(tv.items()))
mg['cong_cu_mcp_doi'] = {'F:/Project/112_Quanly/mcp-dpa/dpa_exact.py': h16('F:/Project/112_Quanly/mcp-dpa/dpa_exact.py'),
                         '_ghi_chu': 'PH-75 (L30): mo hinh lint chu nhieu dong + X4/X9 thay nhau hien; ban truoc dung lai o luu-tru/truoc-L30/dpa_exact.py; test_v7 15/15, test_cau_truc 3/3'}
t['l30_05_10'].update({'trang_thai': 'XONG (L30: PH-75, 76, 78 giu so nguyen, 79, 83; L32: PH-85)', 'ban_AP3b': [DUNG['ban'], DUNG['sha256_16']],
                       'ket_qua': {'test_v28_L30': V28, 'test_ap3_L32': AP3, 'con_loi': LOI}})
t['ap4_buoc0_06_10'] = {
    'lenh': 'L31, L32', 'trang_thai': 'DOT A THIET KE DA DUYET (L32) — chua dung .dpa',
    'ho_so': 'bao-cao/AP4_thiet-ke-bo-sung_dot-A.md', 'mockup': 'thiet-ke/ap4/mockup/ (9 PNG + JSON, K1-K12 dat, ABW-04)', 've': 'thiet-ke/ap4/ve_ap4.py',
    'thi_nghiem': {'E-NAV': 'man phu 514 px: dock man nen cham duoc; nut dieu huong khong dong man phu',
                   'E-NAV2': 'CLOSESUBSCREEN tren nut dieu huong: dong duoc man phu'},
    'kiem_ke': 'thu-nghiem/AP4/kiem-ke_v26_20-man.txt',
    'phat_hien': {'PH-84': '6 o can $M38..$M43 firmware khong doc (DNTD-43 bo)',
                  'PH-85': 'macro nhip AP3: bo dem dung yen tinh ca truoc nap -> chop MAT KET NOI luc nap (DA SUA L32)'},
    'abw_de_nghi': {'ABW-04': 'o nhap / nut 116x56 man cai dat day', 'ABW-05': 'o "Cai dat" thanh duoi khong to sang tren man cai dat (nut cua man nen)'},
    'viec_tiep': 'dung dot A (ui_g4.py) theo thiet ke duyet; thiet ke bo sung dot B-E truoc khi dung cac dot do',
    'ph_ke_tiep': 'PH-86', 'dntd_ke_tiep': 'DNTD-46'}
t['goi_viec']['AP4'] = 'DANG LAM — buoc 0 thiet ke bo sung: dot A duyet (L32); dot B-E chua'
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P), '| thu vien doi so voi G3b:', doi)
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
NK = open(os.path.join(HS, 'NHAT-KY.md'), encoding='utf-8-sig').read()
if '| PH-84 |' not in NK:
    open(HD, 'a', encoding='utf-8').write('\n'.join([
        'TC¦L30.2¦Sửa PH-79 (chú thích), PH-83 (KB6 chờ màn hết biển cấm rồi mới chạm, đọc trạng thái sau), PH-76 (luật phát hành bỏ báo "mất phần tử" đã xoá theo mục duyệt), PH-75 (lint chữ nhiều dòng + thay nhau hiện — mcp-dpa dpa_exact.py); PH-78 giữ số nguyên (ĐNTĐ-38)¦`test_v28`, `test_ap3`, `ui_guard2`, `dpa_exact`¦mốc `thu_vien_G3b`¦mốc `thu_vien_G3c`¦✅ test_v28 %s; mcp-dpa test_v7 15/15, test_cau_truc 3/3; X1 giả ở nhãn dock hết¦`G3s\\l30_*.log`, `luu-tru\\truoc-L30\\dpa_exact.py`' % ', '.join('%s %s' % kv for kv in V28.items()),
        'TC¦AP4.0a¦Kiểm kê 20 màn v26 còn lại; UI/UX Pro Max; mockup đợt A (màn 24, 25, 9, 30, EN + VI + bản đang có mẻ) bằng bộ vẽ G1¦`thiet-ke\\ap4\\ve_ap4.py`¦v26, `v28_layout` (G1)¦`thiet-ke\\ap4\\mockup\\`¦✅ 9 mockup K1–K12 đạt (ABW-04 đề nghị); chủ máy duyệt (L32)¦`bao-cao\\AP4_thiet-ke-bo-sung_dot-A.md`',
        'TC¦AP4.0b¦Thí nghiệm điều hướng E-NAV, E-NAV2 (màn phụ 1024×514, CLOSESUBSCREEN trên nút điều hướng màn nền)¦`thu-nghiem\\AP4\\thi_nghiem_enav*.py`¦bản sao AP3b¦`T-ENAV`, `T-ENAV2`¦✅ dock chạm được dưới màn phụ; CLOSESUBSCREEN đóng được màn phụ -> ĐNTĐ-45 cách 1, ABW-05¦`ket-qua.json`',
        'TC¦L32.1¦Sửa PH-85 (macro nhịp: khởi động lại bộ đếm khi chưa rang) + dựng lại AP3b + kiểm lại¦`_script\\ui_g3.py dung`; `test_ap3.py tinh|hmi|board`¦AP3b `020bed7b`¦`%s` `%s`¦✅ test_ap3 tĩnh %s, HMIApp %s, board %s; còn PH-74¦`G3s\\l32_*.log`' % (os.path.basename(DUNG['ban']), DUNG['sha256_16'], AP3['tinh'], AP3['hmi'], AP3['board']),
        'PH¦PH-84¦AP4.0a¦Màn 30: firmware 3.13 chỉ đọc `$M44` (Program.h:2483); 6 ô `$M38…$M43` (ngưỡng / dung sai cân) không chỗ nào đọc — cắt hút đã chuyển sang dif tự học¦trung bình¦Thiết kế (ô nhập vô tác dụng)¦`include\\Program.h`, `Define.h:712-718`¦ĐÃ QUYẾT — ĐNTĐ-43 bỏ 6 ô',
        'PH¦PH-85¦L30.2¦Macro báo mất nhịp (AP3): bộ đếm "giây rang đứng yên" chạy cả trước khi nạp -> lúc nạp cờ $970 bật < 1 s (board L30: 2/2075 lần đọc, đúng lúc nạp)¦trung bình¦Macro (ui_g3.MACRO_NHIP)¦`G3s\\l30_test_ap3_board.log`¦ĐÃ SỬA (L32) — khởi động lại bộ đếm ngoài lúc đang rang',
        'DN¦ĐNTĐ-38¦Ô "Cài" nhiệt nạp 1 chữ số lẻ (PH-78)¦Chỗ cho số 28 px < 34,5 px kể cả font hẹp¦A: giữ số nguyên. B: bỏ chữ "Cài". C: để AP4¦**DUYỆT A (L30)**',
        'DN¦ĐNTĐ-39¦Màn cài đặt dày 3×3 (24, 25, 9, 30)¦G1 chỉ có lưới 3×2 cho màn 5¦A: lưới 3×3, ô 116 × 56 (ABW-04). B: tách 2 trang¦**DUYỆT A (L32)**',
        'DN¦ĐNTĐ-40…42, 44¦Lý do khoá B2 trên màn cài đặt; công tắc bật/tắt; màn 9 hệ thống; bảng chữ đợt A¦Chưa có thiết kế G1¦Theo `bao-cao\\AP4_thiet-ke-bo-sung_dot-A.md` §2–§3¦**DUYỆT A (L32)**',
        'DN¦ĐNTĐ-43¦Bỏ 6 ô cân không dùng (PH-84)¦Ô nhập vô tác dụng gây hiểu nhầm¦A: bỏ. B: giữ, ghi "không dùng". C: giữ¦**DUYỆT A (L32)**',
        'DN¦ĐNTĐ-45¦Điều hướng màn cài đặt¦E-NAV / E-NAV2¦Cách 1: màn phụ 1024×514 + CLOSESUBSCREEN (ABW-05). Cách 2: màn chính chép dock¦**L32 "thử thêm rồi quyết" -> cách 1**']) + '\n')
    print('hang doi nhat ky: + dong (chay nk.py)')
