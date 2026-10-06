# -*- coding: utf-8 -*-
"""Rev 5 -> Rev 6 (05/10/2026, lenh L22): chu may quyet 5 de nghi DNTD-15 (A), 16 (B), 17 (ca 5), 18 (A), 19 (A).
   Sua 3 file: KE-HOACH-v28.md, 00_HO-SO-CHUAN-BI.md, PHU-LUC-C_che-do-rang-man-chung.md. Thiet ke G1 (thiet-ke/) KHONG doi.
   Sao luu ban Rev 5 vao luu-tru/Rev5 truoc khi sua. Moi phep sua phai khop DUNG MOT vi tri (rev3_lib); chi ghi khi moi phep deu khop.
   Chay xong tu kiem: bo ma yeu cau giu 65, moi file da doi, ban luu khop ma bam Rev 5."""
import hashlib, os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev5')
REV5 = {'KE-HOACH-v28.md': 'c9c890d7f011a1ce', '00_HO-SO-CHUAN-BI.md': 'd7c2bc710b28bd2b', 'PHU-LUC-C_che-do-rang-man-chung.md': '2c94e2e52171734f'}


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


for f, mb in REV5.items():
    if h16(os.path.join(HS, f)) != mb:
        raise SystemExit('LOI: %s khong con la ban Rev 5 (%s)' % (f, h16(os.path.join(HS, f))))
os.makedirs(LT, exist_ok=True)
for f in list(REV5) + ['NHAT-KY.md', 'trang-thai.json']:
    shutil.copy2(os.path.join(HS, f), os.path.join(LT, f))

# ===================================================================================== 1. KE-HOACH-v28.md
k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('**Rev 5 — CỔNG G1 ĐẠT (04/10/2026).** Rev 5 chốt thiết kế AP1',
             '**Rev 6 (05/10/2026) — áp 5 đề nghị thay đổi ĐNTĐ-15…19 do chủ máy quyết ở lệnh L22; cổng G2 đang chờ Codex review lại ([trả lời Codex](bao-cao/G2_tra-loi-Codex_2026-10-05.md)).** Rev 5 — cổng G1 đạt (04/10/2026): chốt thiết kế AP1')
k.thay_dong('| Ngày lập | 03/10/2026', '| Ngày lập | 03/10/2026 · Rev 3: 04/10/2026 · Rev 4: 04/10/2026 · Rev 5: 04/10/2026 · Rev 6: 05/10/2026 |')
k.chen_sau('    Thiết kế đóng băng: mã băm ở',
           '''
12. **Rev 6 — sau khi dựng thư viện AP2 và review G2** ([báo cáo G2](bao-cao/G2_review-codex.md), [trả lời Codex](bao-cao/G2_tra-loi-Codex_2026-10-05.md)): chủ máy quyết 5 đề nghị ở lệnh L22 (05/10/2026). Chỗ nào bản này khác chi tiết của mockup G1 thì bản này thắng; mockup và `STYLEGUIDE.md` giữ nguyên mã băm G1.
    - **ĐNTĐ-15, phương án A — chữ tĩnh vẽ lúc chạy.** Chữ tĩnh 10.6 đặt `UseBMPText=0`; khử răng cưa nhờ `ElementSmoothFont=1` (R-TXT-02 viết lại). Lý do đo ở AP2: ảnh chữ kiểu thường chỉ 2 màu, rộng hơn mockup 7–10 %, Arial Narrow vô hiệu. Còn nợ: kiểm dấu tiếng Việt và Arial Narrow của chữ vẽ lúc chạy trên panel thật (AP0-P).
    - **ĐNTĐ-16, phương án B — nút chế độ ẩn biển cấm của Delta.** Biển cấm thật 38 × 38 px đè lên dòng lý do (3 px) và nhãn chế độ (1 px). Nút chế độ màn vận hành khoá bằng coil B12 nhưng không hiện biển cấm Delta; thay bằng icon khoá 24 px ở giữa nút (đèn đọc cùng coil) và dòng lý do "Đang có mẻ". Nút START giữ biển cấm Delta (nhãn nằm sát, không lấn). Nút "Switch to AUTO" ở màn 1 giữ biển cấm Delta.
    - **ĐNTĐ-17 — duyệt 5 chỗ bản dựng khác mockup G1:** thẻ số con trỏ không có icon con trỏ; dòng "Thực" có ô số căn phải; dòng hậu quả của START đặt theo chữ dài nhất; tốc độ trống thực hiện số nguyên (bỏ ngoại lệ 5 px của ĐNTĐ-14); ô cài gas khi khoá không hiện biển cấm (biển cấm ở hai nút ±).
    - **ĐNTĐ-18, phương án A — gộp nút nhãn đôi theo nút icon.** Năm nút nhãn của màn 2 không cùng chức năng với nút icon (PH-51). Sau khi gộp: quạt làm nguội và cào trộn luôn theo khoá B6 (hết lối bấm vòng qua nút nhãn); nút Cài đặt giữ `SetLowSecurity = 1`; lệnh gas giữ `Order = 1`. Danh sách cho phép: DOCK-01b, 01c, 01d, DOCK-02.
    - **ĐNTĐ-19, phương án A — không dùng nhấp nháy của Delta.** `Twinkles` là đảo màu (nền trắng thành đen, viền xanh thành tím) nên trái R-COL-07; màn có ảnh chữ mượt cùng một phần tử `Twinkles` còn bị vẽ nhoè (PH-57, PH-58). 15 phần tử của v26 đang mang `Twinkles = 1` được đưa về 0 khi dựng lại (mục COL-07); trạng thái hiện bằng mặt nút, màu và chữ.
    - Bộ gác sau review G2: so mọi khoá (mặc định chặn), macro kiểm theo đặc tả C.5 trên toàn bảng chân trị, xoá phải có điều kiện máy kiểm được. Công cụ `dpa_writer._rebuild_screen` đã sửa để giữ mục `[AuxKeyElement]` (PH-52).''')
k.thay_dong('| R-TXT-02 | Khử răng cưa:',
            '| R-TXT-02 | Khử răng cưa: `ElementSmoothFont=1` cấp project; **chữ tĩnh 10.6 vẽ lúc chạy (`UseBMPText=0`)** như số, ô nhập và nút — không dùng ảnh chữ `SmoothFont=1` (Rev 6, ĐNTĐ-15: ảnh chữ kiểu thường chỉ 2 màu, rộng hơn mockup 7–10 %, Arial Narrow vô hiệu, dải nền sơn theo `FgColor`). | Thử T2/T3 (Phụ lục B); AP2: `thu-nghiem\\AP2\\thi_nghiem_chu.py`, `_font.py`, `_rt.py` | ≥ 10 màu/vùng chữ; 0 ô nền lệch màu | A, T |')
k.thay_chuoi('1–2 lần/giây, không quá 3 lần/giây. (Rev 3: thêm §10.3.3, D10)',
             '1–2 lần/giây, không quá 3 lần/giây. (Rev 3: thêm §10.3.3, D10) **Rev 6 (ĐNTĐ-19): không dùng khoá `Twinkles` của Delta — nó đảo màu chứ không nhấp nháy cùng màu; v28 không có phần tử nhấp nháy, trạng thái hiện bằng mặt nút, màu và chữ. Muốn nhấp nháy cùng màu về sau phải lập đề nghị riêng (hai mặt ảnh + coil nhịp).**')
k.thay_chuoi('(`W40001` = 1), có biển cấm và lý do bằng chữ.',
             '(`W40001` = 1), có dấu khoá và lý do bằng chữ (Rev 6, ĐNTĐ-16: nút chế độ màn vận hành hiện icon khoá 24 px đọc cùng coil, không hiện biển cấm 38 px của Delta vì nó đè chữ; nút ở màn 1 giữ biển cấm Delta).')
k.thay_chuoi('**Gas:** khoá (biển cấm + nhãn "TỰ ĐỘNG") khi `W40015` = 2, mở khi = 0.',
             '**Gas:** khoá (biển cấm + nhãn "TỰ ĐỘNG") khi `W40015` = 2, mở khi = 0 (Rev 6, ĐNTĐ-17: biển cấm ở hai nút ±; ô cài cũng khoá nhưng không hiện biển cấm để khỏi đè số cài).')

# ===================================================================================== 2. 00_HO-SO-CHUAN-BI.md
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_dong('| DG6 | Chữ tĩnh `SmoothFont=1`',
            '| DG6 | (Rev 6, ĐNTĐ-15) Chữ tĩnh 10.6 **vẽ lúc chạy**: `UseBMPText=0`, mượt nhờ `ElementSmoothFont=1` (cùng cơ chế với số, ô nhập, nút, trục). Không dùng ảnh chữ `SmoothFont=1`; nếu buộc phải dùng thì dải nền của ảnh chữ sơn bằng `FgColor` (không phải `BgColor`) và cả 6 khoá màu phải bằng màu nền ngay dưới (PH-40). Không đặt `Twinkles` trên màn v28 (ĐNTĐ-19). | Phụ lục B, T2/T3; AP2 PH-40…PH-45, PH-57, PH-58 |')
h.thay_dong('| Hồ sơ | Mã băm các file hồ sơ Rev 5',
            '| Hồ sơ | Mã băm các file hồ sơ Rev 6: `NHAT-KY.md`, mục "Mốc gốc (Rev 6)". Bản Rev 5 lưu ở `luu-tru\\Rev5\\`, Rev 4 ở `luu-tru\\Rev4\\`, Rev 3 ở `luu-tru\\Rev3\\`, Rev 2 ở `luu-tru\\Rev2\\` |')
h.chen_sau('| `luu-tru\\Rev4\\` |', '| `luu-tru\\Rev5\\` | Bản Rev 5 của các file đã sửa ở Rev 6 |')
h.thay_dong('| `bao-cao\\` |', '| `bao-cao\\` | Báo cáo cổng: `G0_kha-thi.md` (Rev 4), `G1_thiet-ke.md` (Rev 5), `G2_review-codex.md` + `G2_phan-hoi-Codex_2026-10-05.md` + `G2_tra-loi-Codex_2026-10-05.md` (Rev 6) |')

# ===================================================================================== 3. PHU-LUC-C
c = Doc(os.path.join(HS, 'PHU-LUC-C_che-do-rang-man-chung.md'))
c.thay_chuoi('**Khoá khi `W40001` = 1 bằng coil riêng** (R-MOD-04, Rev 3)',
             '**Khoá khi `W40001` = 1 bằng coil riêng** (R-MOD-04, Rev 3). Rev 6 (ĐNTĐ-16): khi khoá hiện icon khoá 24 px + dòng lý do, không hiện biển cấm của Delta')
c.thay_chuoi('**Gas:** khoá có biển cấm khi W40015 = 2.',
             '**Gas:** khoá có biển cấm khi W40015 = 2 (Rev 6, ĐNTĐ-17: biển cấm ở hai nút ±, ô cài khoá không hiện biển cấm).')
c.thay_chuoi('| Biển cấm + lý do; W40023 không đổi.',
             '| Dấu khoá + lý do (màn 2: icon khoá và dòng "Đang có mẻ"; màn 1: biển cấm của Delta); W40023 không đổi.')
c.thay_chuoi('→ ô ± **gas** khoá có biển cấm; % thực chạy theo hồ sơ',
             '→ ô ± **gas** khoá (biển cấm ở hai nút ±, chữ nguồn "Tự động"); % thực chạy theo hồ sơ')

k.luu()
h.luu()
c.luu()

# ===================================================================================== tu kiem
ok = True


def kiem(ten, dat, ct=''):
    global ok
    ok = ok and dat
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — ' + str(ct)) if ct else ''))


def doc(p):
    return open(p, encoding='utf-8-sig').read().replace('\r\n', '\n')


def yeu_cau(t):
    return set(re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', t.split('\n## 5.')[0], re.M))


for f, mb in REV5.items():
    kiem('ban luu Rev 5 cua %s khop ma bam Rev 5' % f, h16(os.path.join(LT, f)) == mb)
    cu, moi = doc(os.path.join(LT, f)), doc(os.path.join(HS, f))
    kiem('%s da doi; khong mat dong nao cua Rev 5 ngoai cac dong duoc thay' % f, cu != moi and len(moi.split('\n')) >= len(cu.split('\n')),
         '%d -> %d dong' % (len(cu.split('\n')), len(moi.split('\n'))))
a, b = yeu_cau(doc(os.path.join(LT, 'KE-HOACH-v28.md'))), yeu_cau(doc(os.path.join(HS, 'KE-HOACH-v28.md')))
kiem('bo ma yeu cau khong doi (%d)' % len(b), a == b and len(b) == 65)
t = doc(os.path.join(HS, 'KE-HOACH-v28.md'))
kiem('KE-HOACH co du 5 quyet dinh DNTD-15..19 va R-TXT-02 moi', all(('ĐNTĐ-%d' % n) in t for n in range(15, 20)) and 'UseBMPText=0' in t)
print('ma bam Rev 6:', {f: h16(os.path.join(HS, f)) for f in REV5})
print('so phep sua: KE-HOACH %d, 00 %d, PHU-LUC-C %d' % (k.n, h.n, c.n))
sys.exit(0 if ok else 1)
