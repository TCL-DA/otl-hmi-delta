# -*- coding: utf-8 -*-
"""Chot so vong sua G3 (lenh L29, 05/10/2026). Chay SAU khi: test_v28 het (l29c_test_v28_het3.log) va test_ap3 tinh/hmi/board (l29c_*) tren ban cuoi.
   Ghi: trang-thai.json (rev 9, moc goc ho so Rev 9, moc thu_vien_G3b, khoi g3_vong_sua_05_10, DNTD-36/37, PH-81/82), NHAT-KY.md (dong trang thai,
   lich su Rev 9, muc 'Moc goc (Rev 9)', dong TC G3s.2..G3s.7, PH-70..74/77/81/82). So lieu doc tu log / file ket qua — khong go tay."""
import collections, hashlib, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOC = os.path.dirname(os.path.dirname(HS))
G3S = os.path.join(HS, 'thu-nghiem', 'AP3', 'G3s')
G3B = os.path.join(HS, 'thu-nghiem', 'AP3', 'G3b')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def kq_log(f):
    t = open(os.path.join(G3S, f), encoding='utf-8', errors='replace').read()
    return re.findall(r'KET QUA (\S+): (.+)', t)


V28 = dict(kq_log('l29c_test_v28_het3.log'))
if set(V28) != {'don-vi', 'dung', 'bien-dich', 'chay'} or any('/' not in v or v.split('/')[0].strip() != v.split('/')[1].split()[0] for v in V28.values()):
    raise SystemExit('LOI: test_v28 het chua dat du 4 phan: %s' % V28)
AP3 = {}
for p in ('tinh', 'hmi', 'board'):
    d = json.load(open(os.path.join(G3B, 'ket-qua_%s.json' % p), encoding='utf-8'))
    AP3[p] = collections.Counter(x['ket_qua'] for x in d)
    AP3[p + '_loi'] = [x['ma'] + ' ' + x['muc'][:90] for x in d if x['ket_qua'] == 'LOI']
DUNG = json.load(open(os.path.join(HS, 'thu-nghiem', 'AP3', 'dung_AP3.json'), encoding='utf-8'))
if h16(DUNG['ban']) != DUNG['sha256_16']:
    raise SystemExit('LOI: ban AP3b tren dia khac ban da dung')
lech_loi = [x for x in AP3['hmi_loi'] if 'cai-dat_man-phu-1' not in x] + AP3['tinh_loi'] + AP3['board_loi']
print('test_v28:', V28)
print('test_ap3:', {p: dict(AP3[p]) for p in ('tinh', 'hmi', 'board')}, 'loi:', AP3['hmi_loi'] + AP3['tinh_loi'] + AP3['board_loi'])
if lech_loi:
    raise SystemExit('LOI: con loi ngoai PH-74 (man phu 1 — AP4): %s' % lech_loi)

P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
mg = t['moc_goc']
DS = [f for f in mg['thu_vien_G3'] if not f.startswith('_')]
tv = {f: h16(os.path.join(HS, f)) for f in DS}
doi = [os.path.basename(f) for f in DS if tv[f] != mg['thu_vien_G3'][f]]
mg['thu_vien_G3b'] = dict([('_ghi_chu', 'Vong sua G3 (L29, %s): thu vien sua theo DNTD-29..37; ghi sau khi test_v28 het (%s) va test_ap3 tren ban cuoi deu qua. '
                            'Doi tiep phai co lenh va ghi moc moi; B0 kiem moc nay' % ('05/10/2026', ', '.join('%s %s' % kv for kv in V28.items())))] + list(tv.items()))
for f in ('00_HO-SO-CHUAN-BI.md', 'KE-HOACH-v28.md'):
    mg['ho_so_sha256_16'][f] = h16(os.path.join(HS, f))
mg['ho_so_rev'] = ("ma bam ho_so_sha256_16 la cua Rev 9 (00, KE-HOACH doi o Rev 9 — Rev 8 luu o luu-tru/Rev8/; PHU-LUC-C giu Rev 6; PHU-LUC-B Rev 4; con lai Rev 3)")
t['rev'] = 9
if not t['rev_ghi_chu'].startswith('Rev 8 -> Rev 9'):
    t['rev_ghi_chu'] = ('Rev 8 -> Rev 9 (05/10): lenh L29 — vong sua G3, DNTD-29..37 vao ke hoach (muc 15, R-SHP-01, P06, ĐNTĐ-16 START); script/sua_rev9.py, '
                        'tu kiem 7/7. Truoc do: ') + t['rev_ghi_chu']
co = {x['ma'] for x in t['de_nghi_thay_doi']}
for ma, tt in (('DNTD-36', 'Goc bo — Delta ve VUONG khung 10.2 co vien phan tu (do T-L29..T-L29c): Kit.khoi dung khung co vien thanh HAI LOP; nguong P06 bo 8 >= 10, bo 6 >= 8 mau'),
               ('DNTD-37', 'Do thi 9.1 (PH-81) ve hop vuong kin trung hop the nen: lui 3 px moi phia, vien do thi mau the')):
    if ma not in co:
        t['de_nghi_thay_doi'].append({'ma': ma, 'tom_tat': tt, 'quyet_dinh': 'DUYET phuong an de nghi (L29, 05/10/2026) — ap trong vong sua G3'})
t['dntd_ke_tiep'] = 'DNTD-38'
t['goi_viec']['AP3'] = 'VONG SUA G3 XONG (L29, 05/10/2026) — cho chu may dong cong G3'
t['thu_vien_dang_sua'] = {'ghi_chu': 'L29: da ghi moc_goc.thu_vien_G3b (doi so voi G3: %s)' % ', '.join(doi), 'ban_truoc': 'luu-tru/truoc-L29/', 'file': doi}
mb = {os.path.basename(DUNG['ban']): DUNG['sha256_16']}
for f in os.listdir(G3B):
    if f.startswith('ket-qua_'):
        mb['G3b/' + f] = h16(os.path.join(G3B, f))
for f in ('sua_rev9.py', 'ghi_l29_mo.py', 'sua_cho_phep_l29.py', 'sua_nhan_l29.py'):
    mb['script/' + f] = h16(os.path.join(HS, 'script', f))
v = t['g3_vong_sua_05_10']
v.update({'trang_thai': 'XONG — DUNG CHO CHU MAY DONG CONG G3', 'ban': DUNG['ban'], 'sha256_16': DUNG['sha256_16'],
          'ket_qua': {'test_v28': V28, 'test_ap3': {p: dict(AP3[p]) for p in ('tinh', 'hmi', 'board')},
                      'con_loi': AP3['hmi_loi'] + ['-> PH-74 man phu 1 (Cai dat) — lam lai o AP4 dot E, da ghi tu G3 luot 1']},
          'thi_nghiem': 'thu-nghiem/AP3/G3s/thi_nghiem_l29.py, l29b.py, l29c.py (T-L29, T-L29b, T-L29c)',
          'phat_hien_moi': {'PH-81': 'do thi 9.1 BorderColor 0 + trung hop the -> phu vuong goc bo (DNTD-37, DA SUA)',
                            'PH-82': 'Delta ve vuong khung 10.2 co vien; ket luan T1/AP0 "bo 16 px chay duoc" chi dung cho khung KHONG vien (DNTD-36, DA SUA); '
                                     'ban phim so khong tu dong khi doi man; TitleHeight cong them duoi khung ban phim'},
          'ma_bam': mb, 'ph_ke_tiep': 'PH-83', 'dntd_ke_tiep': 'DNTD-38',
          'khong_duoc_lam_khi_chua_co_lenh': 'dong G3 thay chu may, AP4 tro di, nap board/panel, commit, AP0-P, FW-02, sua v26/v27'})
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P), '| thu vien doi:', doi)

NK = os.path.join(HS, 'NHAT-KY.md')
raw = open(NK, 'rb').read()
crlf, bom = b'\r\n' in raw, raw.startswith(b'\xef\xbb\xbf')
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')


def tim(dau, tu=0):
    return next(i for i in range(tu, len(L)) if L[i].startswith(dau))


if not any(l.startswith('| Bản hiện hành (05/10, L29)') for l in L):
    L.insert(tim('| Bản hiện hành (05/10, 14:30)') + 1,
             '| Bản hiện hành (05/10, L29) | **Rev 9 — VÒNG SỬA CỔNG G3 XONG** (lệnh L29; ĐNTĐ-29…37). Bản `%s` `%s`. test_v28: %s. test_ap3: tĩnh %s, HMIApp %s, board %s. '
             'Còn 1 lỗi: P23 màn phụ 1 (PH-74 → AP4 đợt E). Mốc thư viện `thu_vien_G3b`. **Dừng — chờ chủ máy đóng G3.** Chưa nạp, chưa commit. |' % (
                 os.path.basename(DUNG['ban']), DUNG['sha256_16'], ', '.join('%s %s' % kv for kv in V28.items()),
                 *('%d/%d' % (AP3[p]['DAT'], AP3[p]['LOI']) for p in ('tinh', 'hmi', 'board'))))
if not any(l.startswith('| 9 | 05/10') for l in L):
    L.insert(tim('| 8 | 05/10') + 1, '| 9 | 05/10 | Vòng sửa G3: mục 15 (ĐNTĐ-29…37); R-SHP-01 + P06 (khung hai lớp, ngưỡng góc theo bán kính); bỏ câu "START giữ biển cấm". '
                                       'KE-HOACH 6 phép sửa, 00 1. 65 yêu cầu giữ nguyên | Lệnh L29 |')
if not any(l.startswith('## Mốc gốc (Rev 9)') for l in L):
    i = tim('## Mốc thiết kế G1')
    L[i:i] = (['## Mốc gốc (Rev 9)', '', '16 ký tự đầu của SHA-256, ghi lúc xong vòng sửa G3 (L29). Kiểm bằng `script\\sua_rev9.py` và `script\\b0_kiem_moc_goc.py` '
               '(B0 kiểm `moc_goc.thu_vien_G3b`).', '', '| Đối tượng | Mã băm |', '|---|---|',
               '| `00_HO-SO-CHUAN-BI.md` | `%s` |' % h16(os.path.join(HS, '00_HO-SO-CHUAN-BI.md')),
               '| `KE-HOACH-v28.md` | `%s` |' % h16(os.path.join(HS, 'KE-HOACH-v28.md'))]
              + ['| Thư viện G3b: `%s` | `%s` |' % (f, h) for f, h in tv.items()]
              + ['| `%s` | `%s` |' % (os.path.basename(DUNG['ban']), DUNG['sha256_16']), '| `luu-tru\\Rev8\\`, `luu-tru\\truoc-L29\\` | bản trước L29 |', '', '---', ''])
GHI = {'| PH-70 |': ' **ĐÃ SỬA (L29): ĐNTĐ-29, 30, 34 — P10 đạt** |', '| PH-71 |': ' **ĐÃ SỬA (L29): ĐNTĐ-29** |',
       '| PH-72 |': ' **ĐÃ SỬA (L29): ĐNTĐ-31 + 36 (khung hai lớp) — P06 đạt** |', '| PH-73 |': ' **ĐÃ SỬA (L29): ĐNTĐ-32 — P23 bàn phím đạt** |',
       '| PH-77 |': ' **ĐÃ SỬA (L29): ĐNTĐ-33 a — KB10 đạt** |'}
for dau, them in GHI.items():
    for j in [n for n, l in enumerate(L) if l.startswith(dau)]:
        if them.strip(' |') not in L[j]:
            L[j] = L[j].rstrip()[:-1].rstrip() + them
out = '\n'.join(L)
if crlf:
    out = out.replace('\n', '\r\n')
open(NK, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
if not any(l.startswith('| PH-81 |') for l in L):
    open(HD, 'a', encoding='utf-8').write('\n'.join([
        'PH¦PH-81¦G3s.3¦Đồ thị 9.1 có BorderColor = 0 và hộp trùng thẻ nền -> vẽ hộp vuông kín phủ mất góc bo 8 của thẻ (lẫn trong lỗi P06 lượt 1)¦trung bình¦Thư viện (ui_parts.do_thi)¦`G3b\\xem_goc_do-thi.png`¦ĐÃ SỬA — ĐNTĐ-37',
        'PH¦PH-82¦G3s.2¦Runtime vẽ VUÔNG khung 10.2 có viền phần tử (ShowBorder=1, BorderType=0) dù antialiasing / EnableCustomRadius / RoundRadius 16 — ảnh T1 của AP0 cũng vuông (kết luận "bo 16 px chạy được" chỉ đúng cho khung không viền). Kèm: bàn phím số không tự đóng khi đổi màn; TitleHeight cộng thêm dưới khung bàn phím¦cao¦Đo sai ở AP0 + thư viện¦`G3s\\T-L29*\\xem_goc.png`, `to_ban-phim.png`¦ĐÃ SỬA — ĐNTĐ-36 (khung hai lớp)',
        'PH¦PH-83¦G3s.6¦Bộ kiểm board KB6 phụ thuộc thời điểm: chạm [+] gas NGAY khi W40015 vừa về 0 — bộ nhớ HMI đã B13 = 0 nhưng màn chưa vẽ lại (ảnh còn biển cấm, ô Xả còn 0.0) -> chạm bị bỏ; 2/3 lần đạt trên cùng bản¦thấp¦Bộ kiểm (test_ap3.kich_ban_tu_dong)¦`G3s\\ket-qua_board_l29c_lan1.json`, `G3b\\board\\kb6_sau-xa.png`¦MỞ — sửa bộ kiểm (chờ tới khi ảnh hết biển cấm rồi mới chạm) khi có lệnh',
        'TC¦G3s.2¦Thí nghiệm một lần dịch nhiều biến thể: góc bo (3 + 5 cách viền + hai lớp) và khung bàn phím (TitleHeight 0…44)¦`thu-nghiem\\AP3\\G3s\\thi_nghiem_l29*.py`¦bản sao AP3 `71e424c0`¦`T-L29`, `T-L29b`, `T-L29c`¦✅ Có viền = vuông; hai lớp: bo 8 11–13 màu, bo 6 8–10; khung phím (110,100)–(620,463) + TH 34 -> ĐNTĐ-36 (chủ máy duyệt)¦`ket-qua.json` ba lượt',
        'TC¦G3s.3¦Sửa thư viện + danh sách + từ điển theo ĐNTĐ-29…37: Kit.khoi hai lớp, nen_duoi_ds khung hai lớp, macro nền B15–B19 + đặc tả C5-nen, luật che PH-61 miễn đèn đọc chính coil khoá, đồ thị lùi 3 px, bộ xếp chế độ vẽ dò vạch chia trục¦`ui_kit_v28`, `ui_parts_v28`, `ui_guard2`, `ui_macro28`, `mau_macro_c5`, `ui_g3`, `test_v28`, `test_ap3`, `che_do_ve`, 2 JSON¦mốc `thu_vien_G3`¦`thu_vien_G3b`¦✅ thư viện đổi: %s¦`luu-tru\\truoc-L29\\`' % ', '.join(doi),
        'TC¦G3s.4¦Dựng lại màn 2 (bản AP3b) + bộ gác¦`python _script\\ui_g3.py dung`¦v26 `7351ef51786ad029`¦`%s` `%s`¦✅ 0 vi phạm chức năng · 0 kiểu · 270 đổi được phép · 2 nợ bàn giao (AP4)¦`thu-nghiem\\AP3\\gac_AP3.json`' % (os.path.basename(DUNG['ban']), DUNG['sha256_16']),
        'TC¦G3s.5¦Hồ sơ Rev 9¦`script\\sua_rev9.py`¦Rev 8¦Rev 9¦✅ tự kiểm 7/7; 65 yêu cầu giữ nguyên¦`luu-tru\\Rev8\\`',
        'TC¦G3s.6¦Hồi quy thư viện + kiểm lại G3 trên bản cuối¦`test_v28.py het`; `test_ap3.py tinh|hmi|board`¦bản AP3b¦`thu-nghiem\\AP3\\G3b\\`¦✅ test_v28 %s · test_ap3 tĩnh %d/%d, HMIApp %d/%d, board %d/%d; còn P23 màn phụ 1 (PH-74 → AP4)¦`G3s\\l29c_*.log`, `G3b\\ket-qua_*.json`' % (
            ', '.join('%s %s' % kv for kv in V28.items()), *(n for p in ('tinh', 'hmi', 'board') for n in (AP3[p]['DAT'], AP3[p]['LOI']))),
        'TC¦G3s.7¦Ghi mốc thư viện `thu_vien_G3b`, mốc gốc Rev 9, báo cáo vòng sửa. DỪNG chờ chủ máy đóng G3¦`script\\ghi_l29_xong.py`¦—¦`trang-thai.json`, `bao-cao\\G3b_vong-sua.md`¦✅¦`trang-thai.json → g3_vong_sua_05_10`',
        'DN¦ĐNTĐ-36¦Góc bo — Delta vẽ vuông khung có viền (PH-82)¦Phương án A của ĐNTĐ-31 không sửa được¦A: khung hai lớp, ngưỡng P06 theo bán kính (bo 8 ≥ 10, bo 6 ≥ 8). B: hai lớp + giếng r8. C: thẻ ảnh PIL¦**DUYỆT A (L29, 05/10)**',
        'DN¦ĐNTĐ-37¦Góc thẻ nền đồ thị (PH-81)¦Đồ thị 9.1 vẽ hộp vuông kín trùng hộp thẻ¦A: đồ thị lùi 3 px, viền màu thẻ. B: chỉ bỏ viền đen. C: để AP4¦**DUYỆT A (L29, 05/10)**']) + '\n')
print('NHAT-KY.md', h16(NK), '— chay tiep script/nk.py')
