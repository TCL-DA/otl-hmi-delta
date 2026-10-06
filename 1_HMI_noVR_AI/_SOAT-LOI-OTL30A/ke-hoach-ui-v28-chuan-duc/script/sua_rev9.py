# -*- coding: utf-8 -*-
"""Rev 8 -> Rev 9 (05/10/2026, lenh L29 — vong sua cong G3): ghi DNTD-29..37 vao ke hoach; R-SHP-01 + P06 theo ket qua do (DNTD-36:
   Delta ve VUONG khung co vien phan tu -> khoi hai lop, nguong goc theo ban kinh); bo cau "Nut START giu bien cam Delta" (DNTD-29).
   Sao luu Rev 8 vao luu-tru/Rev8. Moi phep sua khop dung mot cho; tu kiem cuoi file."""
import difflib, hashlib, json, os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev8')
REV8 = {f: h for f, h in json.load(open(os.path.join(HS, 'trang-thai.json'), encoding='utf-8'))['moc_goc']['ho_so_sha256_16'].items()
        if f in ('KE-HOACH-v28.md', '00_HO-SO-CHUAN-BI.md')}


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


for f, mb in REV8.items():
    if h16(os.path.join(HS, f)) != mb:
        raise SystemExit('LOI: %s khong con la ban Rev 8 (%s)' % (f, h16(os.path.join(HS, f))))
os.makedirs(LT, exist_ok=True)
for f in list(REV8) + ['NHAT-KY.md', 'trang-thai.json']:
    shutil.copy2(os.path.join(HS, f), os.path.join(LT, f))

k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('**Rev 8 (05/10/2026) — rút lại kết luận PH-58; bộ đo HMIApp chịu hai chế độ vẽ; cổng G2 duyệt có điều kiện (lệnh L25).**',
             '**Rev 9 (05/10/2026) — vòng sửa cổng G3: ĐNTĐ-29…37 (lệnh L29).** Rev 8 (05/10/2026) — rút lại kết luận PH-58; bộ đo HMIApp chịu hai chế độ vẽ; cổng G2 duyệt có điều kiện (lệnh L25).')
k.thay_chuoi('Rev 7: 05/10/2026 · Rev 8: 05/10/2026 |', 'Rev 7: 05/10/2026 · Rev 8: 05/10/2026 · Rev 9: 05/10/2026 |')
k.thay_chuoi('Nút START giữ biển cấm Delta (nhãn nằm sát, không lấn).',
             '~~Nút START giữ biển cấm Delta (nhãn nằm sát, không lấn).~~ Rev 9 (ĐNTĐ-29): START cũng ẩn biển cấm Delta — biển cấm đè nhãn và bị lớp che dòng hậu quả cắt (PH-71); thay bằng icon khoá 24 px + dòng lý do.')
k.thay_chuoi('| R-SHP-01 | Thẻ bo 8 px, nút bo 6 px, `antialiasing=1`. | Thử T1 | Đếm màu ở góc ≥ 10 | A |',
             '| R-SHP-01 | Thẻ bo 8 px, nút và giếng bo 6 px, `antialiasing=1`. Rev 9 (ĐNTĐ-36): runtime vẽ VUÔNG khung 10.2 có viền phần tử — khung có viền dựng hai lớp (lớp ngoài tô màu viền, lớp trong lùi 1 px, đều không viền). | Thử T1; T-L29…T-L29c (L29) | Đếm màu ở góc: bo 8 ≥ 10, bo 6 ≥ 8 | A |')
k.thay_chuoi('| P06 | Khử răng cưa; chữ đậm thật; nét icon | Đếm màu vùng chữ/góc; đo nét | ≥ 10 màu; 0 ô nền lệch; nét 2 ± 0,5 px |',
             '| P06 | Khử răng cưa; chữ đậm thật; nét icon | Đếm màu vùng chữ/góc; đo nét | Chữ ≥ 10 màu; góc bo 8 ≥ 10, bo 6 ≥ 8 màu (Rev 9, ĐNTĐ-36); 0 ô nền lệch; nét 2 ± 0,5 px |')
k.chen_sau('    - **Cổng G2 duyệt có điều kiện:**',
           '''15. **Rev 9 — lệnh L29 (05/10/2026), vòng sửa cổng G3 (Q5):** cổng G3 chưa đóng; chủ máy duyệt phương án A của ĐNTĐ-29…35 và phương án đề nghị của ĐNTĐ-36, ĐNTĐ-37.
    - **ĐNTĐ-29 — lý do khoá START.** START giữ khoá B3 của v26 nhưng ẩn biển cấm Delta; icon khoá 24 px ở giữa nút (đèn đọc B3) và dòng lý do ở chỗ dòng hậu quả (trống khi rảnh): "Chưa nạp hồ sơ" (coil B15) hoặc "Cửa xả đang mở" (B16). Macro nền tính B15, B16 với B3 = B15 hoặc B16.
    - **ĐNTĐ-30 + ĐNTĐ-34 — lý do khoá Tay đảo / Quạt làm nguội (B6, firmware ghi).** Dưới dock chỉ còn 8 px nên không đặt "dưới hai ô" được: khi B6 = 1 một dải chung che phần nhãn của hai ô, ghi "Bộ điều khiển đang khoá" / "Locked by controller"; ẩn biển cấm Delta của hai ô. Lý do chi tiết chờ FW-02. Luật che của bộ gác (PH-61) miễn đúng một trường hợp: đèn đọc CHÍNH coil khoá của nút, State 0 trong suốt.
    - **ĐNTĐ-31 + ĐNTĐ-36 — góc bo.** Đo trên HMIApp: `antialiasing` / `EnableCustomRadius` không làm khung có viền bo được (ảnh T1 của AP0 cũng vuông); khung không viền thì bo, mượt. `Kit.khoi` dựng khung có viền thành hai lớp; ngưỡng P06 theo bán kính (bo 8 ≥ 10 màu, bo 6 ≥ 8).
    - **ĐNTĐ-37 (PH-81)** — đồ thị 9.1 vẽ hộp vuông kín (viền + nền) nên trùng hộp thẻ thì phủ mất góc bo: đồ thị lùi 3 px mỗi phía trong thẻ nền, viền đồ thị lấy màu thẻ.
    - **ĐNTĐ-32 — bàn phím số** trên 6 ô nhập màn 2: khung (110, 100)–(620, 463) + `TitleHeight` 34 (thanh tiêu đề cộng thêm dưới khung, tổng tới y 497) — trong vùng đồ thị, không che BT, ET, đồng hồ mẻ, chế độ. Các màn AP4 đặt ở AP4.
    - **ĐNTĐ-33 — chỗ trống thiết kế:** (a) "Hồ sơ lỗi" ở dòng 1 ô hồ sơ khi đang có mẻ tự động và W40119 ≠ 1 (B17); (b) "Mẻ x/y" chờ FW-02; (c) chấm mốc TP (B18 = W40070 ≠ 0) và Xả (B19 = W40083 ≠ 0); (d) đồ thị một thang; (e) theo ĐNTĐ-35; (f) huy hiệu cảnh báo ở AP4.
    - **ĐNTĐ-35** — nhãn "Áp hút" dùng Arial Narrow đậm (chuỗi Latin-1, như "Vacuum"); khe tới chữ nguồn "Hồ sơ" 12 px (K5).
    - Năm coil B15…B19 chỉ để hiển thị; firmware đọc B1–B20 nhưng chỉ dùng coil 1–6 (`Define.h:918-923`).''')
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_chuoi('Mã băm các file hồ sơ Rev 8: `NHAT-KY.md`, mục "Mốc gốc (Rev 8)". Bản Rev 7 lưu',
             'Mã băm các file hồ sơ Rev 9: `NHAT-KY.md`, mục "Mốc gốc (Rev 9)". Bản Rev 8 lưu ở `luu-tru\\Rev8\\`, Rev 7')
k.luu()
h.luu()

ok = True


def kiem(ten, dat, ct=''):
    global ok
    ok = ok and dat
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — ' + str(ct)) if ct else ''))


def doc(p):
    return open(p, encoding='utf-8-sig').read().replace('\r\n', '\n')


def yeu_cau(t):
    return set(re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', t.split('\n## 5.')[0], re.M))


for f, (thay, them) in {'KE-HOACH-v28.md': (5, 9), '00_HO-SO-CHUAN-BI.md': (1, 0)}.items():
    kiem('ban luu Rev 8 %s khop ma bam' % f, h16(os.path.join(LT, f)) == REV8[f])
    a, b = doc(os.path.join(LT, f)).split('\n'), doc(os.path.join(HS, f)).split('\n')
    bot = [x for x in difflib.ndiff(a, b) if x.startswith('- ')]
    co = [x for x in difflib.ndiff(a, b) if x.startswith('+ ')]
    kiem('%s: %d dong thay, %d dong them, khong dong nao khac doi' % (f, thay, them), len(bot) == thay and len(co) == thay + them, 'bot %d co %d' % (len(bot), len(co)))
t = doc(os.path.join(HS, 'KE-HOACH-v28.md'))
kiem('bo 65 ma yeu cau khong doi', yeu_cau(doc(os.path.join(LT, 'KE-HOACH-v28.md'))) == yeu_cau(t) and len(yeu_cau(t)) == 65)
con = [l[:80] for l in t.split('\n') if 'START giữ biển cấm' in l and '~~' not in l]
kiem('het cho noi START giu bien cam Delta nhu con hieu luc', not con, con)
kiem('du 9 DNTD-29..37 trong muc 15', all(('ĐNTĐ-%d' % n) in t.split('15. **Rev 9')[1][:4500] for n in range(29, 38)))
print('ma bam Rev 9:', {f: h16(os.path.join(HS, f)) for f in REV8})
sys.exit(0 if ok else 1)
