# -*- coding: utf-8 -*-
"""Rev 6 -> Rev 7 (05/10/2026, lenh L24): chu may quyet DNTD-20 phuong an A — v28 khong nhap nhay o dau ca; canh bao CHUA XAC NHAN
   phan biet bang bieu tuong dac + chu "Chua xac nhan". Sua cho Rev 6 con doi nhap nhay (PH-66): R-ALM-01, P10, D10 (KE-HOACH), D10 (00).
   Ghi them muc 13 (Rev 7: bo gac sau review G2 lan 2). Sao luu Rev 6 vao luu-tru/Rev6. Thiet ke G1 KHONG doi (khong noi nhap nhay).
   Moi phep sua khop dung mot cho; tu kiem cuoi file."""
import difflib, hashlib, os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev6')
REV6 = {'KE-HOACH-v28.md': '43168809b954dcae', '00_HO-SO-CHUAN-BI.md': 'e3ff1950a830c7ef'}


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


for f, mb in REV6.items():
    if h16(os.path.join(HS, f)) != mb:
        raise SystemExit('LOI: %s khong con la ban Rev 6 (%s)' % (f, h16(os.path.join(HS, f))))
os.makedirs(LT, exist_ok=True)
for f in list(REV6) + ['NHAT-KY.md', 'trang-thai.json']:
    shutil.copy2(os.path.join(HS, f), os.path.join(LT, f))

k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('**Rev 6 (05/10/2026) — áp 5 đề nghị thay đổi ĐNTĐ-15…19 do chủ máy quyết ở lệnh L22; cổng G2 đang chờ Codex review lại',
             '**Rev 7 (05/10/2026) — ĐNTĐ-20 (không nhấp nháy, kể cả cảnh báo chưa xác nhận) và bộ gác sau review G2 lần 2, lệnh L24.** Rev 6 (05/10/2026) — áp 5 đề nghị thay đổi ĐNTĐ-15…19 do chủ máy quyết ở lệnh L22; cổng G2 đang chờ Codex review lại')
k.thay_chuoi('Rev 6: 05/10/2026 |', 'Rev 6: 05/10/2026 · Rev 7: 05/10/2026 |')
k.chen_sau('    - Bộ gác sau review G2:',
           '''13. **Rev 7 — sau review G2 lần 2** (Claude review thay Codex, lệnh L23; [báo cáo](bao-cao/G2_review-lan2_Claude_2026-10-05.md)), chủ máy quyết ở lệnh L24 (05/10/2026):
    - **ĐNTĐ-20, phương án A — v28 không nhấp nháy ở bất cứ đâu, kể cả cảnh báo chưa xác nhận.** Cảnh báo chưa xác nhận phân biệt với đã xác nhận bằng biểu tượng mức ưu tiên tô đặc + chữ "Chưa xác nhận" / "Unacknowledged"; đã xác nhận: biểu tượng viền rỗng. Sửa R-ALM-01, ca kiểm P10, quyết định D10 (các chỗ Rev 6 bỏ sót — PH-66). Lệch so với thông lệ EN 62682 (dùng nhấp nháy) được bù bằng chữ; ghi ở R-ALM-01.
    - Bộ gác thêm phần C — giao diện mang nghĩa (PH-60 … PH-64): nhãn của nút / ô nhập phải thuộc chức năng của nó (`thiet-ke\\nhan-chuc-nang.json`), nút tăng / giảm không mang dấu ngược và không dùng chung ảnh mặt, phần tử có tác động nằm trong màn, ≥ 20 px, không chồng phần tử có tác động khác, phần tử hiển thị mới chỉ đọc địa chỉ đã khai, trùng nPartsID là lỗi, và `--phat-hanh` đòi 7 mục `bat_buoc` (R-MOD-04, R-MOD-06, R-MOD-07, R-COL-07). Khi cổng G2 đạt, mã băm thư viện AP2 và hai danh sách vào mốc gốc (PH-65).''')
k.thay_dong('| R-ALM-01 |',
            '| R-ALM-01 | 3 mức ưu tiên, mỗi mức một ký hiệu khác hình. Không tô đỏ kín cả hàng. Cảnh báo chưa xác nhận: biểu tượng mức ưu tiên **tô đặc** + chữ "Chưa xác nhận" / "Unacknowledged"; đã xác nhận: biểu tượng viền rỗng, không chữ. **Không nhấp nháy** (Rev 7, ĐNTĐ-20: `Twinkles` của Delta là đảo màu — PH-57; EN 62682 dùng nhấp nháy, v28 bù bằng hình đặc/rỗng + chữ). | EN 62682 | Soát | I, T |')
k.thay_dong('| P10 |',
            '| P10 | Ma trận trạng thái | Chụp mọi State, EN + VI; bộ gác kiểm 0 State có `Twinkles` ≠ 0 | Soát đạt; phần tử bị khoá có lý do bằng chữ; **không phần tử nào nhấp nháy** (Rev 7, ĐNTĐ-20); cảnh báo chưa xác nhận phân biệt bằng hình + chữ | R-COL-03, R-COL-07, R-ICO-03, R-SEM-04, R-MOD-03, R-ALM-01 |')
k.thay_dong('| D10 |',
            '| D10 | 4 việc treo từ v27 | ~~Nhấp nháy cùng màu, 1–2 lần/giây~~ **Rev 7 (ĐNTĐ-19, 20): không nhấp nháy** · vùng vẽ đồ thị bằng v27 (±1 %) — **Rev 5: phần tử đồ thị 710×422 (−8,4 %) theo ĐNTĐ-10** · chữ trục cỡ 12 có biên bản ABW-01 · nghĩa nhãn tra firmware ở AP0b |')
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_dong('| D10 |', '| D10 | ~~Nhấp nháy cùng màu~~ không nhấp nháy (Rev 7, ĐNTĐ-19, 20) · vùng vẽ đồ thị bằng v27 (Rev 5: 710×422, −8,4 % theo ĐNTĐ-10) · chữ trục 12 có ABW-01 · nghĩa nhãn tra firmware | AP0b, AP1 |')
h.thay_chuoi('Mã băm các file hồ sơ Rev 6: `NHAT-KY.md`, mục "Mốc gốc (Rev 6)". Bản Rev 5 lưu',
             'Mã băm các file hồ sơ Rev 7: `NHAT-KY.md`, mục "Mốc gốc (Rev 7)". Bản Rev 6 lưu ở `luu-tru\\Rev6\\`, Rev 5')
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


for f, (mb, thay, them) in {'KE-HOACH-v28.md': ('43168809b954dcae', 5, 3), '00_HO-SO-CHUAN-BI.md': ('e3ff1950a830c7ef', 2, 0)}.items():
    kiem('ban luu Rev 6 %s khop ma bam' % f, h16(os.path.join(LT, f)) == mb)
    a, b = doc(os.path.join(LT, f)).split('\n'), doc(os.path.join(HS, f)).split('\n')
    bot = [x for x in difflib.ndiff(a, b) if x.startswith('- ')]
    co = [x for x in difflib.ndiff(a, b) if x.startswith('+ ')]
    kiem('%s: %d dong thay, %d dong them, khong dong nao khac doi' % (f, thay, them), len(bot) == thay and len(co) == thay + them, 'bot %d co %d' % (len(bot), len(co)))
t = doc(os.path.join(HS, 'KE-HOACH-v28.md'))
kiem('bo 65 ma yeu cau khong doi', yeu_cau(doc(os.path.join(LT, 'KE-HOACH-v28.md'))) == yeu_cau(t) and len(yeu_cau(t)) == 65)
con = [l[:60] for l in (t + doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))).split('\n')
       if re.search(r'nhấp nháy cùng màu|chỉ biểu tượng nhấp nháy|Nhấp nháy cùng màu, 1–2', l) and '~~' not in l and 'Rev 6 (ĐNTĐ-19)' not in l]
kiem('het cho doi nhap nhay con hieu luc', not con, con)
print('ma bam Rev 7:', {f: h16(os.path.join(HS, f)) for f in REV6})
sys.exit(0 if ok else 1)
