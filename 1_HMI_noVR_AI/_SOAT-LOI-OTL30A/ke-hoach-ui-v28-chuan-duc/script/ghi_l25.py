# -*- coding: utf-8 -*-
"""Ghi so sach sau lenh L25 (05/10/2026): trang-thai.json (L25, Rev 8, moc goc ho so + thu_vien_G2, cong G2 DAT, khoi ap2_l25_05_10),
   NHAT-KY.md (dong trang thai, lich su Rev 8, muc 'Moc goc (Rev 8)', cap nhat dong PH-58/59/65/67/68). Chay SAU script/nk.py. Chay lai duoc."""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LUC = '2026-10-05 14:30'


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


THU_VIEN = ['../../_script/ui_kit_v28.py', '../../_script/ui_parts_v28.py', '../../_script/ui_guard2.py', '../../_script/ui_macro28.py',
            '../../_script/mau_macro_c5.py', '../../_script/test_v28.py', 'thiet-ke/cho-phep-doi-chuc-nang.json', 'thiet-ke/nhan-chuc-nang.json',
            'thu-nghiem/AP2/che_do_ve.py']
CHOT = {'ui_kit_v28.py': '6d8979e57bcc4167', 'ui_parts_v28.py': 'c71fbc2cf0324232', 'ui_guard2.py': '218c19295ff67eba', 'ui_macro28.py': 'b0b8b5891738862f',
        'mau_macro_c5.py': 'c72e247a196c1550', 'test_v28.py': 'f5c08d989fd8d30c', 'cho-phep-doi-chuc-nang.json': 'e09d4d6b6f60e5a4',
        'nhan-chuc-nang.json': '3cf5b2ebe58bb111', 'che_do_ve.py': '067a08a7046a5620'}
tv = {f: h16(os.path.join(HS, f)) for f in THU_VIEN}
lech = [f for f in THU_VIEN if tv[f] != CHOT[os.path.basename(f)]]
if lech:
    raise SystemExit('LOI: thu vien da doi so voi ma da chay hai luot het: %s' % lech)

P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['rev'] = 8
if not t['rev_ghi_chu'].startswith('Rev 7 -> Rev 8'):
    t['rev_ghi_chu'] = ("Rev 7 -> Rev 8 (05/10 14:30): lenh L25 — rut lai ket luan PH-58 (PH-68); muc 14 (bo do HMIApp hai che do ve, PH-67, G2 co dieu kien); "
                        "script/sua_rev8.py (6 phep sua), tu kiem 5/5. Truoc do: ") + t['rev_ghi_chu']
t['lenh_thi_cong']['L25'] = ("hoi di  (05/10/2026) => Claude hoi 4 cau; chu may chon: G2 duyet CO DIEU KIEN (dat khi bo do da sua va hai luot het lien nhau deu dat; "
                             "khi do dong bang thu vien — PH-65); sua bo do chiu hai che do ve (PH-59, PH-68); PH-67 ep phan chu vo hinh bang cong cu; "
                             "lam xong thi DUNG, bao chu may. KHONG gom: AP3 tro di, nap, commit, AP0-P, FW-02, sua v26/v27")
mg = t['moc_goc']
for f in ('00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md'):
    mg['ho_so_sha256_16'][f] = h16(os.path.join(HS, f))
mg['ho_so_rev'] = ("ma bam ho_so_sha256_16 la cua Rev 8 (00, KE-HOACH doi o Rev 8 — Rev 7: 00 51fa156805ef319e, KE-HOACH 8325011d24820c1a; "
                   "PHU-LUC-C giu Rev 6 d8bb507cd68ba866; PHU-LUC-B Rev 4; con lai Rev 3)")
mg['luu_tru_rev7'] = "luu-tru/Rev7/ (00, KE-HOACH — khop moc goc Rev 7; trang-thai.json, NHAT-KY luc sao luu 05/10 ~14:05)"
mg['thu_vien_G2'] = dict([('_ghi_chu', 'PH-65 (L24, L25): thu vien AP2 + hai danh sach + bo xep che do ve dong bang khi cong G2 dat (05/10/2026 14:30) — '
                           'ma da chay hai luot test_v28 het deu dat. Doi phai co lenh cua chu may va ghi moc moi; B0 kiem tu Rev 8')] + list(tv.items()))
t['cong']['G2'] = ("DAT (05/10/2026 14:30, lenh L25 — duyet co dieu kien, dieu kien da thoa: bo do sua xong, hai luot het lien nhau deu dat "
                   "198/198, 18/18, 11/11, 100/100). Review: Codex lan 1 (CX-01..08), Claude tu review lan 2 (L23, L24). bao-cao/G2_review-lan2_Claude_2026-10-05.md muc 6")
t['goi_viec']['AP2'] = 'XONG — cong G2 DAT 05/10/2026 14:30 (L25). Thu vien dong bang o moc_goc.thu_vien_G2'
mb = {}
for f in ('ket-qua_don-vi.json', 'ket-qua_dung.json', 'ket-qua_bien-dich.json', 'ket-qua_chay.json', 'ket-qua_tu-kiem-do.json', 'to_AP2_chay.png', 'to_AP2_anh.png',
          'l25_het1.log', 'l25_het2.log', 'l25_che-do-1.json', 'l25_che-do-2.json'):
    mb[f] = h16(os.path.join(HS, 'bang-chung', 'L25-20261005_G2', f))
for f in ('OTL30A-T-AP2.dpa', 'OTL30A-T-AP2-0.dpa', 'OTL30A-T-AP2A.dpa', 'OTL30A-T-AP2A-0.dpa'):
    mb[f] = h16(os.path.join(HS, 'thu-nghiem', f))
mb['script/sua_rev8.py'] = h16(os.path.join(HS, 'script', 'sua_rev8.py'))
mb['script/b0_kiem_moc_goc.py'] = h16(os.path.join(HS, 'script', 'b0_kiem_moc_goc.py'))
t['ap2_l25_05_10'] = {
    'luc': LUC, 'lenh': 'L25: hoi di (4 cau tra loi)',
    'ket_qua': ("Cong G2 DAT. Bo do HMIApp chiu hai che do ve; ban phat hanh tu kiem kieu moi man co doi (PH-67 c); ho so Rev 8 (rut lai PH-58). "
                "Hai luot het lien nhau tren cung ma: 198/198, 18/18, 11/11, 100/100 (luot 1: ban anh chup lai doi chung 2 lan; luot 2: 1 lan). "
                "Thu vien dong bang (moc_goc.thu_vien_G2); B0 dat. Khong con HMIApp / DIAScreen"),
    'phat_hien_cap_nhat': {'PH-58': 'RUT LAI (PH-68)', 'PH-59': 'DA XU LY o bo do (so cung che do, chup lai, dung sai le doc o X); nguyen nhan chon che do chua ro',
                           'PH-65': 'DONG — thu_vien_G2', 'PH-67': '(c) DONG bang --phat-hanh; (a)(b) gioi han da biet, bu bang soat anh P10',
                           'PH-68': 'DONG — Rev 8 + phep tu kiem moi'},
    'ma_bam': mb,
    'cho_chu_may': 'lenh "lam AP3" (dung o cong G3). Khi AP3 can doi thu vien / danh sach: phai co lenh va ghi moc thu_vien_G2 moi',
    'khong_duoc_lam_khi_chua_co_lenh': 'AP3 tro di, nap board/panel, commit, AP0-P, FW-02, sua v26/v27, sua thu vien da dong bang',
    'dntd_ke_tiep': 'DNTD-21', 'ph_ke_tiep': 'PH-69', 'tien_trinh_con_chay': 'khong (da kiem)'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P))

NK = os.path.join(HS, 'NHAT-KY.md')
raw = open(NK, 'rb').read()
crlf, bom = b'\r\n' in raw, raw.startswith(b'\xef\xbb\xbf')
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')


def tim(dau, tu=0):
    return next(i for i in range(tu, len(L)) if L[i].startswith(dau))


if not any(l.startswith('| Bản hiện hành (05/10, 14:30)') for l in L):
    L.insert(tim('| Bản hiện hành (05/10, 13:54)') + 1,
             '| Bản hiện hành (05/10, 14:30) | **Rev 8 — CỔNG G2 ĐẠT** (lệnh L25, duyệt có điều kiện; điều kiện đã thoả). Bộ đo HMIApp chịu hai chế độ vẽ; bản phát hành tự kiểm kiểu '
             'mọi màn có đổi; PH-58 rút lại. Hai lượt `het` liền nhau: đơn vị 198/198, dựng 18/18, biên dịch 11/11, HMIApp 100/100. Thư viện AP2 đóng băng ở '
             '`moc_goc.thu_vien_G2`; B0 đạt. **AP2 XONG. Dừng — AP3 chờ lệnh "làm AP3".** Chưa nạp, chưa commit; v26, v27 không đổi. |')
if not any(l.startswith('| 8 | 05/10 14:30') for l in L):
    L.insert(tim('| 7 | 05/10') + 1, '| 8 | 05/10 14:30 | Rút lại kết luận PH-58 (ĐNTĐ-19, DG6); mục 14: bộ đo HMIApp hai chế độ vẽ, bản phát hành tự kiểm kiểu mọi màn có đổi, G2 có điều kiện. '
                    'KE-HOACH 4 phép sửa, 00 2. 65 yêu cầu giữ nguyên | Lệnh L25 |')
if not any(l.startswith('## Mốc gốc (Rev 8)') for l in L):
    i = tim('## Mốc thiết kế G1')
    L[i:i] = (['## Mốc gốc (Rev 8)', '',
               '16 ký tự đầu của SHA-256, tính lúc cổng G2 đạt (05/10/2026 14:30). Kiểm bằng `script\\sua_rev8.py` (tự kiểm 5/5) và `script\\b0_kiem_moc_goc.py` — '
               'từ Rev 8 B0 kiểm thêm **thư viện AP2 đóng băng ở G2** (`moc_goc.thu_vien_G2`).', '',
               '| Đối tượng | Mã băm |', '|---|---|',
               '| `OTL-30A-AI-1002-v26.dpa`, `-v27.dpa` | không đổi |',
               '| `00_HO-SO-CHUAN-BI.md` | `%s` (Rev 7: `51fa156805ef319e`) |' % h16(os.path.join(HS, '00_HO-SO-CHUAN-BI.md')),
               '| `KE-HOACH-v28.md` | `%s` (Rev 7: `8325011d24820c1a`) |' % h16(os.path.join(HS, 'KE-HOACH-v28.md')),
               '| Phụ lục C; các file hồ sơ khác; thiết kế G1 | không đổi |',
               '| `trang-thai.json` | `%s` |' % h16(P)]
              + ['| Thư viện G2: `%s` | `%s` |' % (f, h) for f, h in tv.items()]
              + ['| `script\\sua_rev8.py` | `%s` |' % mb['script/sua_rev8.py'],
                 '| `script\\b0_kiem_moc_goc.py` | `%s` (Rev 8: kiểm thêm `moc_goc.thu_vien_G2`) |' % mb['script/b0_kiem_moc_goc.py'],
                 '| `luu-tru\\Rev7\\` | 4 file; 00 và KE-HOACH khớp mốc gốc Rev 7 |', '',
                 'Từ Rev 8, bước B0 so với **mốc gốc Rev 8**, **mốc thiết kế G1** và **thư viện G2**. Lệch là dừng.', '', '---', ''])
i = tim('| `trang-thai.json` |', tim('## Mốc gốc (Rev 8)'))
L[i] = '| `trang-thai.json` | `%s` |' % h16(P)
GHI = {'| PH-58 |': ' **RÚT LẠI 05/10 (L25, Rev 8): kết luận sai — xem PH-68** |',
       '| PH-59 |': ' **ĐÃ XỬ LÝ Ở BỘ ĐO 05/10 (L25, G2.24):** chỉ so cùng chế độ, chụp lại đối chứng, dung sai lề dọc ở X; nguyên nhân chọn chế độ chưa rõ |',
       '| PH-65 |': ' **ĐÓNG 05/10 (L25):** `moc_goc.thu_vien_G2` |',
       '| PH-67 |': ' **(c) ĐÓNG 05/10 (L25, G2.25)** bằng `--phat-hanh`; (a), (b) giới hạn đã biết |',
       '| PH-68 |': ' **ĐÓNG 05/10 (L25):** Rev 8 + phép tự kiểm mới |'}
for dau, them in GHI.items():
    for j in [n for n, l in enumerate(L) if l.startswith(dau)]:
        if them.strip(' |') not in L[j]:
            L[j] = L[j].rstrip()[:-1].rstrip() + them
out = '\n'.join(L)
if crlf:
    out = out.replace('\n', '\r\n')
open(NK, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
print('NHAT-KY.md', h16(NK))
