# -*- coding: utf-8 -*-
"""Rev 7 -> Rev 8 (05/10/2026, lenh L25): rut lai ket luan PH-58 ("anh chu muot + Twinkles lam HMIApp ve nhoe") — sai, do la che do
   ve cua HMIApp (PH-59, PH-68); ghi muc 14 (bo do HMIApp chiu hai che do ve, ban phat hanh tu kiem kieu moi man co doi — PH-67;
   cong G2 duyet co dieu kien). Sao luu Rev 7 vao luu-tru/Rev7. Moi phep sua khop dung mot cho; tu kiem cuoi file."""
import difflib, hashlib, os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev7')
REV7 = {'KE-HOACH-v28.md': '8325011d24820c1a', '00_HO-SO-CHUAN-BI.md': '51fa156805ef319e'}


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


for f, mb in REV7.items():
    if h16(os.path.join(HS, f)) != mb:
        raise SystemExit('LOI: %s khong con la ban Rev 7 (%s)' % (f, h16(os.path.join(HS, f))))
os.makedirs(LT, exist_ok=True)
for f in list(REV7) + ['NHAT-KY.md', 'trang-thai.json']:
    shutil.copy2(os.path.join(HS, f), os.path.join(LT, f))

k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('**Rev 7 (05/10/2026) — ĐNTĐ-20 (không nhấp nháy, kể cả cảnh báo chưa xác nhận) và bộ gác sau review G2 lần 2, lệnh L24.**',
             '**Rev 8 (05/10/2026) — rút lại kết luận PH-58; bộ đo HMIApp chịu hai chế độ vẽ; cổng G2 duyệt có điều kiện (lệnh L25).** Rev 7 (05/10/2026) — ĐNTĐ-20 (không nhấp nháy, kể cả cảnh báo chưa xác nhận) và bộ gác sau review G2 lần 2, lệnh L24.')
k.thay_chuoi('Rev 7: 05/10/2026 |', 'Rev 7: 05/10/2026 · Rev 8: 05/10/2026 |')
k.thay_chuoi('màn có ảnh chữ mượt cùng một phần tử `Twinkles` còn bị vẽ nhoè (PH-57, PH-58).',
             '(PH-57). ~~Màn có ảnh chữ mượt cùng một phần tử `Twinkles` còn bị vẽ nhoè (PH-58).~~ Rev 8: câu này rút lại — "nhoè" là một trong hai chế độ vẽ của HMIApp, không do `Twinkles` (PH-59, PH-68); lý do đảo màu vẫn đủ cho quyết định.')
k.chen_sau('    - Bộ gác thêm phần C — giao diện mang nghĩa (PH-60 … PH-64):',
           '''14. **Rev 8 — lệnh L25 (05/10/2026):**
    - **PH-58 rút lại (PH-68).** HMIApp có hai chế độ vẽ, chọn theo từng phiên: S — nét ngang 1 px rơi đúng một hàng; X — nét ngang và mép chữ lệch nửa điểm theo chiều dọc. Ảnh "nhoè" của PH-58 chỉ là ảnh chế độ X. Đây là đặc điểm của bộ mô phỏng (E3); chế độ của panel thật kiểm ở AP0-P.
    - **Bộ đo HMIApp (`test_v28.py chay`) chịu được hai chế độ (PH-59):** xếp chế độ từng phiên bằng nét ngang của khung đồ thị (`thu-nghiem\\AP2\\che_do_ve.py`); chỉ so ảnh thật với ảnh đối chứng cùng chế độ — lệch thì chụp lại phiên đối chứng, tối đa 3 lần, số lần ghi vào kết quả; ở chế độ X lề dọc tối thiểu tính 1 px thay cho 2 px (lệch nửa điểm), lề ngang không đổi.
    - **Bản phát hành tự kiểm kiểu mọi màn có thay đổi (PH-67):** `ui_guard2 --phat-hanh` đưa mọi màn có byte thay đổi, kể cả chỉ đổi màu, vào phần B — kiểu (bắt chữ trùng màu nền). Hai chỗ hở còn lại của luật nghĩa — nhãn đặt ngoài hộp nút, đèn đọc địa chỉ có sẵn nhưng sai nghĩa — là giới hạn đã biết, bù bằng soát ảnh P10.
    - **Cổng G2 duyệt có điều kiện:** đạt khi bộ đo đã sửa và hai lượt `test_v28.py het` liền nhau đều đạt; khi đó mã băm thư viện AP2 và hai danh sách vào mốc gốc, B0 kiểm (PH-65).''')
h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_chuoi('| Phụ lục B, T2/T3; AP2 PH-40…PH-45, PH-57, PH-58 |', '| Phụ lục B, T2/T3; AP2 PH-40…PH-45, PH-57 (PH-58 rút lại ở Rev 8 — PH-68) |')
h.thay_chuoi('Mã băm các file hồ sơ Rev 7: `NHAT-KY.md`, mục "Mốc gốc (Rev 7)". Bản Rev 6 lưu',
             'Mã băm các file hồ sơ Rev 8: `NHAT-KY.md`, mục "Mốc gốc (Rev 8)". Bản Rev 7 lưu ở `luu-tru\\Rev7\\`, Rev 6')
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


for f, (mb, thay, them) in {'KE-HOACH-v28.md': ('8325011d24820c1a', 3, 5), '00_HO-SO-CHUAN-BI.md': ('51fa156805ef319e', 2, 0)}.items():
    kiem('ban luu Rev 7 %s khop ma bam' % f, h16(os.path.join(LT, f)) == mb)
    a, b = doc(os.path.join(LT, f)).split('\n'), doc(os.path.join(HS, f)).split('\n')
    bot = [x for x in difflib.ndiff(a, b) if x.startswith('- ')]
    co = [x for x in difflib.ndiff(a, b) if x.startswith('+ ')]
    kiem('%s: %d dong thay, %d dong them, khong dong nao khac doi' % (f, thay, them), len(bot) == thay and len(co) == thay + them, 'bot %d co %d' % (len(bot), len(co)))
t = doc(os.path.join(HS, 'KE-HOACH-v28.md'))
kiem('bo 65 ma yeu cau khong doi', yeu_cau(doc(os.path.join(LT, 'KE-HOACH-v28.md'))) == yeu_cau(t) and len(yeu_cau(t)) == 65)
con = [l[:70] for l in (t + doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))).split('\n') if 'PH-58' in l and 'rút lại' not in l and '~~' not in l]
kiem('het cho dung ket luan PH-58 nhu con hieu luc', not con, con)
print('ma bam Rev 8:', {f: h16(os.path.join(HS, f)) for f in REV7})
sys.exit(0 if ok else 1)
