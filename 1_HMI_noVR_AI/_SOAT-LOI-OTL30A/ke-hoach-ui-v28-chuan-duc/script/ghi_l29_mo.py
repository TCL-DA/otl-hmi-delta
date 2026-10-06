# -*- coding: utf-8 -*-
"""Mo vong sua G3 theo lenh L29 (05/10/2026): ghi lenh + quyet dinh DNTD-29..35 vao trang-thai.json va NHAT-KY.md, sao luu thu vien
   (luu-tru/truoc-L29/) va bang chung G3 luot 1 (thu-nghiem/AP3/G3_lan1/). CHAY MOT LAN, truoc moi phep sua; chay lai thi bo qua phan da co."""
import hashlib, json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOC = os.path.dirname(os.path.dirname(HS))                       # 1_HMI_noVR_AI


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
TV = t['moc_goc']['thu_vien_G3']
lech = [f for f, h in TV.items() if not f.startswith('_') and h16(os.path.join(HS, f)) != h]
if lech and not os.path.isdir(os.path.join(HS, 'luu-tru', 'truoc-L29')):
    raise SystemExit('LOI: thu vien da lech moc thu_vien_G3 truoc khi sao luu: %s' % lech)

# ---------------------------------------------------------------- sao luu
LT = os.path.join(HS, 'luu-tru', 'truoc-L29')
if not os.path.isdir(LT):
    os.makedirs(LT)
    for f in TV:
        if not f.startswith('_'):
            shutil.copy2(os.path.join(HS, f), os.path.join(LT, os.path.basename(f)))
    for f in ('trang-thai.json', 'NHAT-KY.md', 'KE-HOACH-v28.md', '00_HO-SO-CHUAN-BI.md'):
        shutil.copy2(os.path.join(HS, f), os.path.join(LT, f))
    print('sao luu thu vien + ho so -> luu-tru/truoc-L29/ (%d file)' % len(os.listdir(LT)))
G1 = os.path.join(HS, 'thu-nghiem', 'AP3', 'G3_lan1')
if not os.path.isdir(G1):
    shutil.copytree(os.path.join(HS, 'thu-nghiem', 'AP3', 'G3'), G1)
    shutil.copy2(os.path.join(HS, 'thu-nghiem', 'AP3', 'dung_AP3.json'), os.path.join(G1, 'dung_AP3.json'))
    print('bang chung G3 luot 1 -> thu-nghiem/AP3/G3_lan1/')

# ---------------------------------------------------------------- trang-thai.json
t['lenh_thi_cong']['L29'] = (
    "lam tiep (05/10/2026, phien moi) => Claude hoi cong G3; chu may chon: 'Cho sua roi kiem lai' (chua dong G3), DNTD-29 A (START an bien cam, "
    "icon khoa + dong ly do 'Chua nap ho so' / 'Cua xa dang mo', 2 coil macro nen), DNTD-31 A (sua Kit.khoi: antialiasing=1, EnableCustomRadius=0), "
    "DNTD-30, 32, 33 A. Hai cho A khong lam dung chu duoc -> hoi them: DNTD-34 'mot dong chung, che nhan' (thay cho DNTD-30 'duoi hai o' — duoi dock chi "
    "con 8 px), DNTD-35 'nhan Ap hut font hep' (cach lam DNTD-33 e). Vong sua G3 (Q5): sua thu vien + ho so Rev 9, dung lai man 2, kiem lai P06, P10, P23 "
    "va hoi quy toan bo test_ap3 + test_v28; ghi moc thu vien moi. KHONG gom: nap board/panel, commit, push, AP4 tro di, AP0-P, FW-02, sua v26/v27, "
    "PH-78 (o 'Cai' 1 chu so le), PH-79 (chu thich test_v28), PH-75/76 (sua lint, bo gac)")
DN = [('DNTD-29', 'Ly do khoa START — A: an bien cam Delta, icon khoa 24 px doc B3, dong ly do (cho dong hau qua) theo 2 coil macro nen'),
      ('DNTD-30', 'Ly do khoa Tay dao / Quat lam nguoi (B6) — A: dong chu "Locked by controller / Bo dieu khien dang khoa"; cho dat: DNTD-34'),
      ('DNTD-31', 'Goc bo hinh khoi (PH-72) — A: Kit.khoi antialiasing=1, EnableCustomRadius=0, RoundRadius 8/6; dung lai man 2 + man thu AP2'),
      ('DNTD-32', 'Khung ban phim so (PH-73) — A: KeyPadLeft/Top/Right/Bottom + TitleHeight, ban phim trong vung do thi (x 54-678); 6 o nhap man 2'),
      ('DNTD-33', 'Cho trong thiet ke AP3 — A: (a) "Profile invalid / Ho so loi" o dong 1 o ho so khi tu dong; (b) Me x/y -> FW-02; (c) cham moc TP / Xa qua 2 coil; '
                  '(d) giu mot thang; (e) khe Ap hut–Ho so (cach lam: DNTD-35); (f) huy hieu -> AP4'),
      ('DNTD-34', 'Cho dat ly do khoa B6 (thay "duoi hai o" cua DNTD-30, duoi dock chi con 8 px) — mot dong chung giua hai o, che nhan hai o khi B6 = 1, an bien cam '
                  'Delta cua hai o (nhu nut che do); icon + cham trang thai van thay'),
      ('DNTD-35', 'Cach lam DNTD-33 (e) — "Ho so" co o, o khong dung font hep duoc: nhan "Ap hut" dung Arial Narrow dam (Latin-1, nhu "Vacuum" EN — STYLEGUIDE 3); '
                  'khe 2 -> 12 px')]
co = {x['ma'] for x in t['de_nghi_thay_doi']}
for ma, tt in DN:
    if ma not in co:
        t['de_nghi_thay_doi'].append({'ma': ma, 'tom_tat': tt, 'quyet_dinh': 'DUYET A (L29, 05/10/2026) — ap trong vong sua G3'})
t['dntd_ke_tiep'] = 'DNTD-36'
t['goi_viec']['AP3'] = 'VONG SUA G3 (L29, 05/10/2026) — dang lam; cong G3 chua dong'
t['thu_vien_dang_sua'] = {
    'ghi_chu': 'L29 (vong sua G3): thu vien moc thu_vien_G3 duoc sua theo DNTD-29..35; moc moi ghi sau khi test_v28 het + test_ap3 het qua (B0 bao LECH toi luc do)',
    'ban_truoc': 'luu-tru/truoc-L29/', 'file': []}
t['g3_vong_sua_05_10'] = {
    'lenh': 'L29', 'bat_dau': '2026-10-05', 'trang_thai': 'DANG LAM',
    'bang_chung_luot_1': 'thu-nghiem/AP3/G3_lan1/ (ban AP3 71e424c0f22fa247 giu nguyen tren dia)',
    'viec': ['ho so Rev 9 (DNTD-29..35)', 'thu vien: Kit.khoi, C5-nen (B15-B19), danh sach cho phep', 'ui_g3 dung lai -> OTL-30A-AI-<MMDD>-v28-AP3b.dpa',
             'test_v28 het', 'test_ap3 tinh/hmi/board', 'moc thu vien moi', 'bao cao G3 vong sua'],
    'ph_ke_tiep': 'PH-81', 'dntd_ke_tiep': 'DNTD-36'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P))

# ---------------------------------------------------------------- NHAT-KY.md: dong DN 29..33 -> duyet; hang doi DN 34, 35 + TC
NK = os.path.join(HS, 'NHAT-KY.md')
raw = open(NK, 'rb').read()
crlf, bom = b'\r\n' in raw, raw.startswith(b'\xef\xbb\xbf')
L = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')
n = 0
for j, l in enumerate(L):
    for so in range(29, 34):
        if l.startswith('| ĐNTĐ-%d |' % so) and l.rstrip().endswith('| chờ chủ máy |'):
            L[j] = l.rstrip()[:-len('| chờ chủ máy |')] + '| **DUYỆT A (L29, 05/10)**%s |' % (
                ' — chỗ đặt theo ĐNTĐ-34' if so == 30 else ' — mục (e) làm theo ĐNTĐ-35' if so == 33 else '')
            n += 1
out = '\n'.join(L)
if crlf:
    out = out.replace('\n', '\r\n')
open(NK, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
print('NHAT-KY: %d dong DNTD doi sang DUYET' % n)
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')
if not any(l.startswith('| ĐNTĐ-34 |') for l in L):
    open(HD, 'a', encoding='utf-8').write('\n'.join([
        'DN¦ĐNTĐ-34¦Chỗ đặt lý do khoá Tay đảo / Quạt làm nguội (B6) — thay "dòng nhỏ dưới hai ô" của ĐNTĐ-30¦Dưới dock chỉ còn 8 px tới mép màn (dock y 522–592, màn cao 600)¦'
        'A: một dòng chung giữa hai ô, che nhãn hai ô khi B6 = 1, ẩn biển cấm Delta của hai ô (như nút chế độ); icon + chấm trạng thái vẫn thấy. B: lý do trong từng ô, VI đổi thành "Board / đang khoá". C: dời AP4¦**DUYỆT A (L29, 05/10)**',
        'DN¦ĐNTĐ-35¦Cách làm ĐNTĐ-33 (e): khe "Áp hút"–"Hồ sơ" 2 px (K5 ≥ 6)¦"Hồ sơ" có ồ, ơ — Arial Narrow không có (PH-37), không rút ngắn được¦'
        'A: nhãn "Áp hút" Arial Narrow đậm (chuỗi Latin-1, như "Vacuum" EN — STYLEGUIDE §3), khe 12 px. B: chữ nguồn VI cỡ 14 (khe 7,5 px). C: giữ¦**DUYỆT A (L29, 05/10)**',
        'TC¦G3s.1¦Nhận lệnh L29: vòng sửa G3 theo ĐNTĐ-29…35 (phương án A); sao lưu thư viện + hồ sơ, giữ bằng chứng G3 lượt 1¦`script\\ghi_l29_mo.py`¦thư viện mốc `thu_vien_G3` (B0 đạt 05/10)¦'
        '`luu-tru\\truoc-L29\\`, `thu-nghiem\\AP3\\G3_lan1\\`¦✅ ĐNTĐ-29…33 duyệt A; ĐNTĐ-34, 35 mới, duyệt A; mã kế ĐNTĐ-36, PH-81¦`trang-thai.json → g3_vong_sua_05_10`']) + '\n')
    print('da them 3 dong vao hang doi nhat ky (chay script/nk.py)')
