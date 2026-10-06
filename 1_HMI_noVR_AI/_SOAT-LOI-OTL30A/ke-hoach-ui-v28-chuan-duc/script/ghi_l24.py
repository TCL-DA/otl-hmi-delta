# -*- coding: utf-8 -*-
"""Ghi so sach sau lenh L24 (05/10/2026): trang-thai.json (L24, Rev 7, moc goc, DNTD-20, cong G2, khoi ap2_l24_05_10)
   va NHAT-KY.md (dong trang thai, lich su Rev 7, muc 'Moc goc (Rev 7)'). Chay SAU script/nk.py. Chay lai duoc."""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.normpath(os.path.join(HS, '..', '..', '_script'))
TN = os.path.join(HS, 'thu-nghiem')
LUC = '2026-10-05 13:54'


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['rev'] = 7
t['ngay_chot'] = '2026-10-05'
if not t['rev_ghi_chu'].startswith('Rev 6 -> Rev 7'):
    t['rev_ghi_chu'] = ("Rev 6 -> Rev 7 (05/10 13:54): lenh L24 — DNTD-20 A (khong nhap nhay, canh bao chua xac nhan = bieu tuong dac + chu); "
                        "script/sua_rev7.py (8 phep sua: KE-HOACH 6, 00 2), tu kiem 5/5; 65 yeu cau giu nguyen. Truoc do: ") + t['rev_ghi_chu']
t['lenh_thi_cong']['L24'] = ("can toi quyet gi thi hoi di  (05/10/2026) => Claude hoi 4 cau; chu may chon: sua bo gac ca 5 muc PH-60..64 + dua ca pha vao test; "
                             "DNTD-20 A; PH-65 dua thu vien vao moc goc KHI G2 dat; cong G2: 'claude tu review di, do toi het han codex roi'. "
                             "KHONG gom: duyet G2 thay chu may, sua bo do HMIApp (PH-59/68), AP3 tro di, nap, commit, AP0-P, FW-02, sua v26/v27")
mg = t['moc_goc']
for f in ('00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md'):
    mg['ho_so_sha256_16'][f] = h16(os.path.join(HS, f))
mg['ho_so_rev'] = ("ma bam ho_so_sha256_16 la cua Rev 7 (00, KE-HOACH doi o Rev 7 — Rev 6: 00 e3ff1950a830c7ef, KE-HOACH 43168809b954dcae; "
                   "PHU-LUC-C giu ma bam Rev 6 d8bb507cd68ba866; PHU-LUC-B Rev 4; con lai Rev 3)")
mg['luu_tru_rev6'] = "luu-tru/Rev6/ (00, KE-HOACH — khop moc goc Rev 6; trang-thai.json, NHAT-KY luc sao luu 05/10 ~13:30)"
for d in t['de_nghi_thay_doi']:
    if d.get('ma') == 'DNTD-20':
        d['quyet_dinh'] = 'DUYET A (L24, 05/10/2026): khong nhap nhay o dau; canh bao chua xac nhan = bieu tuong to dac + chu "Chua xac nhan" — da ap vao ho so Rev 7'
t['cong']['G2'] = ("CHO CHU MAY DUYET (05/10/2026 13:54). Claude tu review lan 2 (L23, L24): bo gac — Claude de nghi DAT (14/15 ca tan cong bi chan; PH-67 ghi gioi han); "
                   "bo do HMIApp — CHUA DAT (PH-59 hai che do ve, PH-68 ket luan PH-58 sai), de nghi sua truoc AP3. Bao cao bao-cao/G2_review-lan2_Claude_2026-10-05.md muc 5")
mb = {f: h16(os.path.join(SC, f)) for f in ('ui_kit_v28.py', 'ui_parts_v28.py', 'ui_guard2.py', 'ui_macro28.py', 'mau_macro_c5.py', 'test_v28.py', 'v28_layout.py')}
for f in ('cho-phep-doi-chuc-nang.json', 'nhan-chuc-nang.json'):
    mb[f] = h16(os.path.join(HS, 'thiet-ke', f))
for f in ('OTL30A-T-AP2.dpa', 'OTL30A-T-AP2-0.dpa', 'OTL30A-T-AP2A.dpa', 'OTL30A-T-AP2A-0.dpa'):
    mb[f] = h16(os.path.join(TN, f))
for f in ('ket-qua_don-vi.json', 'ket-qua_dung.json', 'ket-qua_bien-dich.json', 'ket-qua_chay.json', 'che_do_ve.py'):
    mb[f] = h16(os.path.join(TN, 'AP2', f))
bc = os.path.join(HS, 'bang-chung', 'Claude-G2-review-20261005')
for f in ('pha_bo_gac.py', 'pha_lan2.py', 'ket-qua_pha.json', 'ket-qua_pha_lan2.json'):
    mb['review/' + f] = h16(os.path.join(bc, f))
mb['bao-cao/G2_review-lan2_Claude_2026-10-05.md'] = h16(os.path.join(HS, 'bao-cao', 'G2_review-lan2_Claude_2026-10-05.md'))
mb['script/sua_rev7.py'] = h16(os.path.join(HS, 'script', 'sua_rev7.py'))
t['ap2_l24_05_10'] = {
    'luc': LUC, 'lenh': 'L24: can toi quyet gi thi hoi di (4 cau tra loi) + tiep',
    'ket_qua': ("Bo gac them phan C (PH-60..64 + luat che phu); 16 ca + 2 phep kiem moi trong test; ho so Rev 7 (DNTD-20 A). Test tren ma chot: don vi 198/198, "
                "dung 16/16, bien dich 11/11, HMIApp chay rieng 95/96 (loi con lai = phep tu kiem dua tren PH-58 da sai); trong 'het': 92/96 va 78/93 do PH-59. "
                "Review lan 2 cua Claude: 14/15 ca tan cong bi chan, Q7 lot (PH-67). B0 dat. Khong con HMIApp / DIAScreen"),
    'phat_hien_moi': ['PH-59 cap nhat: hai che do ve HMIApp theo phien (S / X); bo do so khac phien', 'PH-67 gioi han luat nghia (thap)',
                      'PH-68 ket luan PH-58 sai; phep tu kiem PH-58 khong con dung'],
    'loi_cua_Claude': 'chep de mat anh cua luot het 3 khi luu bang chung (con nhat ky + bang phan loai)',
    'ma_bam': mb,
    'cho_chu_may': ['duyet cong G2 (bo gac) hay chua', 'lenh sua bo do HMIApp theo PH-59 / PH-68 truoc AP3', 'khi G2 dat: dong bang ma bam thu vien vao moc goc (PH-65, da duyet o L24)'],
    'khong_duoc_lam_khi_chua_co_lenh': 'duyet G2, sua bo do, AP3 tro di, nap board/panel, commit, AP0-P, FW-02, sua v26/v27',
    'dntd_ke_tiep': 'DNTD-21', 'ph_ke_tiep': 'PH-69', 'tien_trinh_con_chay': 'khong (da kiem)'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P))

NK = os.path.join(HS, 'NHAT-KY.md')
raw = open(NK, 'rb').read()
crlf, bom = b'\r\n' in raw, raw.startswith(b'\xef\xbb\xbf')
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')


def tim(dau, tu=0):
    return next(i for i in range(tu, len(L)) if L[i].startswith(dau))


if not any(l.startswith('| Bản hiện hành (05/10, 13:54)') for l in L):
    L.insert(tim('| Review (05/10, 12:21)') + 1,
             '| Bản hiện hành (05/10, 13:54) | **Rev 7** — lệnh L24: sửa bộ gác (PH-60 … PH-64 + luật che phủ), ĐNTĐ-20 A, Claude tự review lần 2. Test: đơn vị 198/198, dựng 16/16, '
             'biên dịch 11/11, HMIApp chạy riêng 95/96. **Bộ gác: Claude đề nghị đạt. Bộ đo HMIApp: chưa đạt** — PH-59 (hai chế độ vẽ theo phiên), PH-68 (kết luận PH-58 sai). '
             '**Dừng ở cổng G2, chờ chủ máy duyệt và cho lệnh sửa bộ đo.** AP3 chưa được phép. |')
if not any(l.startswith('| 7 | 05/10 13:54') for l in L):
    L.insert(tim('| 6 | 05/10') + 1, '| 7 | 05/10 13:54 | ĐNTĐ-20 A: không nhấp nháy ở đâu, cảnh báo chưa xác nhận = biểu tượng tô đặc + chữ. KE-HOACH (6 phép sửa): R-ALM-01, P10, D10, mục 13; 00 (2): D10, mã băm. 65 yêu cầu giữ nguyên | Lệnh L24 |')
if not any(l.startswith('## Mốc gốc (Rev 7)') for l in L):
    i = tim('## Mốc thiết kế G1')
    L[i:i] = ['## Mốc gốc (Rev 7)', '',
              '16 ký tự đầu của SHA-256, tính lúc chốt Rev 7 (05/10/2026 13:54). Kiểm bằng `script\\sua_rev7.py` (tự kiểm 5/5) và `script\\b0_kiem_moc_goc.py`.', '',
              '| Đối tượng | Mã băm |', '|---|---|',
              '| `OTL-30A-AI-1002-v26.dpa`, `-v27.dpa` | không đổi |',
              '| `00_HO-SO-CHUAN-BI.md` | `%s` (Rev 6: `e3ff1950a830c7ef`) |' % h16(os.path.join(HS, '00_HO-SO-CHUAN-BI.md')),
              '| `KE-HOACH-v28.md` | `%s` (Rev 6: `43168809b954dcae`) |' % h16(os.path.join(HS, 'KE-HOACH-v28.md')),
              '| Phụ lục C | `d8bb507cd68ba866` (không đổi từ Rev 6) |',
              '| Các file hồ sơ khác, thiết kế G1 | không đổi |',
              '| `trang-thai.json` | `%s` |' % h16(P),
              '| Thư viện AP2 sau L24 (chưa đóng băng — PH-65, chờ G2) | guard `%s`, test `%s`, cho-phep `%s`, nhan `%s` |' % (mb['ui_guard2.py'], mb['test_v28.py'], mb['cho-phep-doi-chuc-nang.json'], mb['nhan-chuc-nang.json']),
              '| `script\\sua_rev7.py` | `%s` |' % mb['script/sua_rev7.py'],
              '| `luu-tru\\Rev6\\` | 4 file; 00 và KE-HOACH khớp mốc gốc Rev 6 |', '',
              'Từ Rev 7, bước B0 so với **mốc gốc Rev 7** và **mốc thiết kế G1**.', '', '---', '']
i = tim('| `trang-thai.json` |', tim('## Mốc gốc (Rev 7)'))
L[i] = '| `trang-thai.json` | `%s` |' % h16(P)
out = '\n'.join(L)
if crlf:
    out = out.replace('\n', '\r\n')
open(NK, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
print('NHAT-KY.md', h16(NK))
