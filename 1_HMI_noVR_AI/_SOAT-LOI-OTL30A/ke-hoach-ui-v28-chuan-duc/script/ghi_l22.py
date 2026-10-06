# -*- coding: utf-8 -*-
"""Ghi so sach sau lenh L22 (05/10/2026): trang-thai.json (L22, Rev 6, moc goc, quyet dinh DNTD-15..19, khoi ap2_l22_05_10)
   va NHAT-KY.md (dong trang thai, lich su ban ho so, muc 'Moc goc (Rev 6)', dong dong PH-52).
   Chay SAU script/nk.py. Chay lai duoc: moi phan tu kiem da ghi chua."""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.normpath(os.path.join(HS, '..', '..', '_script'))
TN = os.path.join(HS, 'thu-nghiem')
MCP = r'F:\Project\112_Quanly\mcp-dpa'
LUC = '2026-10-05 12:05'


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ------------------------------------------------------------------ trang-thai.json
P = os.path.join(HS, 'trang-thai.json')
raw = open(P, 'rb').read()
txt = raw.decode('utf-8-sig')
t = json.loads(txt)
thut = len(txt.split('\n')[1]) - len(txt.split('\n')[1].lstrip())

t['rev'] = 6
t['ngay_chot'] = '2026-10-05'
t['rev_ghi_chu'] = ("Rev 5 -> Rev 6 (05/10 12:05): lenh L22 — chu may quyet DNTD-15 (A), 16 (B), 17 (ca 5), 18 (A), 19 (A); "
                    "script/sua_rev6.py (15 phep sua: KE-HOACH 7, 00 4, PHU-LUC-C 4), kiem_rev6.py 16/16; so yeu cau giu 65; thiet ke G1 khong doi. "
                    "Truoc do: ") + t['rev_ghi_chu'] if not t['rev_ghi_chu'].startswith('Rev 5 -> Rev 6') else t['rev_ghi_chu']
t['lenh_thi_cong']['L22'] = (
    "cai gi can toi quyet thi hoi di  (05/10/2026) => Claude hoi 7 cau; chu may chon: DNTD-15 A (chu tinh ve luc chay), DNTD-16 B (nut che do an bien cam Delta, "
    "icon khoa 24 px + dong ly do; START giu bien cam), DNTD-17 duyet ca 5, DNTD-18 A (gop nut nhan doi theo nut icon), DNTD-19 A (khong nhap nhay), "
    "PH-52 'Cho sua, kem test' (sua dpa_writer._rebuild_screen), thoi diem 'Ap ngay, Codex review mot lan' => lap ho so Rev 6, sua thu vien AP2 theo quyet dinh, "
    "chay lai bon phan test, dung o cong G2 cho Codex review ban da ap. KHONG gom: AP3 tro di, nap board/panel, commit, ban HMI va 15 dong canh bao, AP0-P, FW-02, sua v26/v27")
mg = t['moc_goc']
for f in ('00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md', 'PHU-LUC-C_che-do-rang-man-chung.md'):
    mg['ho_so_sha256_16'][f] = h16(os.path.join(HS, f))
mg['ho_so_rev'] = ("ma bam ho_so_sha256_16 la cua Rev 6 (00, KE-HOACH, PHU-LUC-C doi o Rev 6 — Rev 5 cua ba file: 00 d7c2bc710b28bd2b, KE-HOACH c9c890d7f011a1ce, "
                   "PHU-LUC-C 2c94e2e52171734f; PHU-LUC-B giu ma bam Rev 4; 3 file con lai giu ma bam Rev 3). Rev 4 cua 00 06e3b4002852a724, KE-HOACH 1ba7341df5bd3d76")
mg['luu_tru_rev5'] = "luu-tru/Rev5/ (00, KE-HOACH, PHU-LUC-C — khop moc goc Rev 5; trang-thai.json, NHAT-KY luc sao luu 05/10 ~11:50)"
qd = {'DNTD-15': 'A — chu tinh 10.6 ve luc chay (UseBMPText=0); con no: kiem dau tieng Viet + Arial Narrow tren panel that (AP0-P)',
      'DNTD-16': 'B — nut che do an bien cam Delta, icon khoa 24 px doc cung coil + dong ly do; START va nut man 1 giu bien cam Delta',
      'DNTD-17': 'duyet ca 5 cho lech mockup G1',
      'DNTD-18': 'A — gop nut nhan doi, giu cau hinh nut icon (khoa B6 luon ap dung; SetLowSecurity=1; Order theo nut icon)',
      'DNTD-19': 'A — khong nhap nhay; Twinkles cua 15 phan tu v26 dua ve 0 khi dung lai (muc COL-07)'}
for d in t['de_nghi_thay_doi']:
    if d.get('ma') in qd:
        d['quyet_dinh'] = 'DUYET (L22, 05/10/2026): %s — da ap vao ho so Rev 6 va thu vien AP2' % qd[d['ma']]
t['cong']['G2'] = ("CHO Codex REVIEW LAI (05/10/2026 12:05). Lan 1: chua dat, 8 muc CX-01..08. Claude da sua ca 8 (L21) va da ap DNTD-15..19 theo quyet dinh cua chu may (L22, ho so Rev 6). "
                   "Bao cao: bao-cao/G2_tra-loi-Codex_2026-10-05.md (muc 7 = bo sung L22). Con mo: PH-59")
t['ap2_sua_g2_05_10']['ph_ke_tiep'] = 'PH-60'
t['ap2_sua_g2_05_10']['cho_chu_may'] = 'khong con — DNTD-15..19 da quyet o L22 (xem ap2_l22_05_10)'
mb = {f: h16(os.path.join(SC, f)) for f in ('ui_kit_v28.py', 'ui_parts_v28.py', 'ui_guard2.py', 'ui_macro28.py', 'mau_macro_c5.py', 'test_v28.py', 'v28_layout.py')}
mb['cho-phep-doi-chuc-nang.json'] = h16(os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json'))
for f in ('OTL30A-T-AP2.dpa', 'OTL30A-T-AP2-0.dpa', 'OTL30A-T-AP2A.dpa', 'OTL30A-T-AP2A-0.dpa'):
    mb[f] = h16(os.path.join(TN, f))
for f in ('ket-qua_don-vi.json', 'ket-qua_dung.json', 'ket-qua_bien-dich.json', 'ket-qua_chay.json', 'to_AP2_chay.png', 'to_AP2_anh.png',
          'ket-qua_dntd16.json', 'do_dntd16.py', 'ket-qua_ph59.json', 'thi_nghiem_ph59.py'):
    mb[f] = h16(os.path.join(TN, 'AP2', f))
mb['mcp-dpa/dpa_writer.py'] = h16(os.path.join(MCP, 'dpa_writer.py'))
mb['mcp-dpa/test_writer_regressions.py'] = h16(os.path.join(MCP, 'test_writer_regressions.py'))
mb['script/sua_rev6.py'] = h16(os.path.join(HS, 'script', 'sua_rev6.py'))
mb['script/kiem_rev6.py'] = h16(os.path.join(HS, 'script', 'kiem_rev6.py'))
bc = os.path.join(HS, 'bao-cao', 'G2_tra-loi-Codex_2026-10-05.md')
mb['bao-cao/G2_tra-loi-Codex_2026-10-05.md'] = h16(bc)
t['ap2_l22_05_10'] = {
    'luc': LUC,
    'lenh': "L22: cai gi can toi quyet thi hoi di (7 cau tra loi) + 'tiep di'",
    'ket_qua': ("Da ap 5 quyet dinh DNTD-15..19 vao ho so (Rev 6) va thu vien AP2; da sua cong cu theo PH-52. Test tren ma da chot: don vi 181/181, dung 12/12, bien dich 11/11. "
                "HMIApp: chay rieng 96/96 (2 luot); luot nam trong 'het' chi 77/93 vi mot phien cua ban chu ve luc chay bi ve nhoe ca man (PH-59, khong lap lai duoc: 16/16 phien thi nghiem net). "
                "B0 dat. Khong con DIAScreen / HMIApp chay"),
    'thay_doi_chinh': ["DNTD-15: Kit28 mac dinh chu_tinh='chay'",
                       "DNTD-16: nut_che_do an bien cam Delta (ViewMode=0), icon khoa 24 px bang den bit doc cung coil; tu choi neu khoa con hien bien cam hoac den doc coil khac",
                       "DNTD-17: MOD-04a/04c, MOD-06a/06c trong danh sach cho phep (o cai gas khoa khong hien bien cam)",
                       "DNTD-18: DOCK-01b/01c/01d, DOCK-02 — xoa nut nhan doi lech chuc nang, giu cau hinh nut icon",
                       "DNTD-19: COL-07 dua Twinkles cua 15 phan tu ve 0; bo gac cho doi State cua phan tu cu chi qua muc trang_thai",
                       "Bo gac: phep 'ban sao con nguyen' chi bo qua khoa ma chinh muc cho phep cho doi (truoc do bo qua nham khoa InterLock)",
                       "PH-52: dpa_writer._rebuild_screen giu muc giua [Screen] va phan tu dau (6/6 ca hoi quy writer); Kit van giu chot()"],
    'phat_hien_moi': ["PH-59 mot phien HMIApp cua ban chu ve luc chay bi ve nhoe ca man, cham nhan o lenh khong an; 1 trong 3 luot; khong lap lai duoc; nguyen nhan chua ro — MO"],
    'ma_bam': mb,
    'cho_chu_may': 'khong co quyet dinh nao dang cho. Buoc ke: Codex review lai G2 (ban da ap). AP3 can cong G2 dat + lenh "lam AP3"',
    'khong_duoc_lam_khi_chua_co_lenh': 'AP3 tro di, nap board/panel, commit, ban HMI va 15 dong canh bao, AP0-P, FW-02, sua v26/v27',
    'no_con_lai': ["PH-59 mo", "DNTD-15: kiem dau tieng Viet + Arial Narrow tren panel that (AP0-P)", "test_writer.py 3/8 la loi co san cua cong cu (khong thuoc viec nay)",
                   "cac file .bak cua ban thu trong thu-nghiem chua xoa"],
    'dntd_ke_tiep': 'DNTD-20', 'ph_ke_tiep': 'PH-60',
    'tien_trinh_con_chay': 'khong (da kiem)'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=thut) + '\n')
print('trang-thai.json da ghi; thut %d; ma bam %s' % (thut, h16(P)))

# ------------------------------------------------------------------ NHAT-KY.md
NK = os.path.join(HS, 'NHAT-KY.md')
raw = open(NK, 'rb').read()
crlf = b'\r\n' in raw
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')
bom = raw.startswith(b'\xef\xbb\xbf')


def tim(dau, tu=0):
    return next(i for i in range(tu, len(L)) if L[i].startswith(dau))


if not any(l.startswith('| Bản hiện hành (05/10, 12:05)') for l in L):
    i = tim('| Thi công (05/10, 10:40)')
    L.insert(i + 1, '| Bản hiện hành (05/10, 12:05) | **Rev 6** — lệnh L22: chủ máy quyết ĐNTĐ-15 (A), 16 (B), 17 (cả 5), 18 (A), 19 (A), cho sửa công cụ theo PH-52, '
                    '"áp ngay, Codex review một lần". Đã áp vào hồ sơ (15 phép sửa; bộ kiểm 16/16) và thư viện AP2. Test: đơn vị 181/181, dựng 12/12, biên dịch 11/11, '
                    'HMIApp 96/96 khi chạy riêng; **một lượt 77/93 do phiên bị vẽ nhoè — PH-59, còn mở**. **Đang dừng ở cổng G2, chờ Codex review bản đã áp.** '
                    'Không còn quyết định nào chờ chủ máy. AP3 chưa được phép. v26 và v27 không đổi mã băm. |')
if not any(l.startswith('| 6 | 05/10 12:05') for l in L):
    i = tim('| 5 | 04/10 22:44')
    L.insert(i + 1, '| 6 | 05/10 12:05 | Sau review G2 và 5 quyết định của chủ máy: áp ĐNTĐ-15…19. KE-HOACH (7 phép sửa): mục 12 mới; R-TXT-02 (chữ tĩnh vẽ lúc chạy), '
                    'R-COL-07 (không dùng `Twinkles`), R-MOD-04 (icon khoá thay biển cấm ở nút chế độ), R-MOD-06 (ô cài gas khoá không hiện biển cấm). '
                    '00_HO-SO (4): DG6, mã băm, `luu-tru\\Rev5`, `bao-cao`. Phụ lục C (4). 65 yêu cầu giữ nguyên; thiết kế G1 không đổi | Lệnh L22 |')
if not any(l.startswith('## Mốc gốc (Rev 6)') for l in L):
    i = tim('## Mốc thiết kế G1')
    muc = ['## Mốc gốc (Rev 6)', '',
           '16 ký tự đầu của SHA-256, tính lúc chốt Rev 6 (05/10/2026 12:05). Kiểm bằng `script\\kiem_rev6.py` (16/16 mục đạt) và `script\\b0_kiem_moc_goc.py`.', '',
           '| Đối tượng | Mã băm |', '|---|---|',
           '| `OTL-30A-AI-1002-v26.dpa` | `7351ef51786ad029` (không đổi) |',
           '| `OTL-30A-AI-1002-v27.dpa` | `801db5371e62a714` (không đổi) |',
           '| `00_HO-SO-CHUAN-BI.md` | `%s` (Rev 5: `d7c2bc710b28bd2b`) |' % h16(os.path.join(HS, '00_HO-SO-CHUAN-BI.md')),
           '| `KE-HOACH-v28.md` | `%s` (Rev 5: `c9c890d7f011a1ce`) |' % h16(os.path.join(HS, 'KE-HOACH-v28.md')),
           '| `PHU-LUC-C_che-do-rang-man-chung.md` | `%s` (Rev 5: `2c94e2e52171734f`) |' % h16(os.path.join(HS, 'PHU-LUC-C_che-do-rang-man-chung.md')),
           '| `SOAT-KE-HOACH-Rev2.md`, Phụ lục A, B, D; `thiet-ke\\NGU-NGHIA.md` | không đổi — như mốc gốc Rev 5 |',
           '| Thiết kế G1 (13 mã băm) | không đổi — như mục "Mốc thiết kế G1" |',
           '| `trang-thai.json` | `%s` |' % h16(P),
           '| Firmware, 10 file `include\\*.h` | như `trang-thai.json`, mục `moc_goc.firmware` |',
           '| `script\\sua_rev6.py` | `%s` |' % h16(os.path.join(HS, 'script', 'sua_rev6.py')),
           '| `script\\kiem_rev6.py` | `%s` |' % h16(os.path.join(HS, 'script', 'kiem_rev6.py')),
           '| `script\\b0_kiem_moc_goc.py`, `script\\rev3_lib.py` | không đổi |',
           '| `luu-tru\\Rev5\\` | 5 file; 00, KE-HOACH, Phụ lục C khớp mốc gốc Rev 5 |', '',
           'Từ Rev 6, bước B0 của mỗi phiên thi công so với **mốc gốc Rev 6** và **mốc thiết kế G1**. Lệch là dừng.', '', '---', '']
    L[i:i] = muc
i = tim('| `trang-thai.json` |', tim('## Mốc gốc (Rev 6)'))          # chay lai: cap nhat ma bam trang-thai.json
L[i] = '| `trang-thai.json` | `%s` |' % h16(P)
i = tim('| PH-52 |')
if 'ĐÃ SỬA 05/10' not in L[i]:
    L[i] = L[i].rstrip()[:-1].rstrip() + ' **ĐÃ SỬA 05/10 (L22, G2.11):** `_rebuild_screen` giữ mục phụ; 6/6 ca hồi quy writer; Kit vẫn giữ `chot()` |'
out = '\n'.join(L)
if crlf:
    out = out.replace('\n', '\r\n')
open(NK, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
print('NHAT-KY.md da ghi; ma bam %s' % h16(NK))
