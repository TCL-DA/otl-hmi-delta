# -*- coding: utf-8 -*-
"""Kiem Rev 5 sau khi chay sua_rev5.py: so voi ban Rev 4 da luu o luu-tru/Rev4.
   Ma thoat 1 neu co muc khong dat."""
import difflib, hashlib, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev4')
kq = []


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def doc(p):
    return open(p, encoding='utf-8-sig').read().replace('\r\n', '\n')


def kiem(ten, dat, chi_tiet=''):
    kq.append(dat)
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — ' + chi_tiet) if chi_tiet else ''))


FILES = {'KE-HOACH-v28.md': ('KE-HOACH-v28.md', '1ba7341df5bd3d76'),
         '00_HO-SO-CHUAN-BI.md': ('00_HO-SO-CHUAN-BI.md', '06e3b4002852a724'),
         'thiet-ke/NGU-NGHIA.md': ('NGU-NGHIA.md', 'e325d53a9332ad97')}
cu, moi = {}, {}
for f, (ban, mb) in FILES.items():
    p = os.path.join(LT, ban)
    kiem('ban luu Rev 4 %s khop ma bam Rev 4' % ban, os.path.exists(p) and h16(p) == mb, h16(p) if os.path.exists(p) else 'khong co')
    cu[f], moi[f] = doc(p), doc(os.path.join(HS, f))
    kiem('%s da doi so voi Rev 4' % f, cu[f] != moi[f])

# 1. bo yeu cau giu nguyen
def yeu_cau(t):
    phan4 = t.split('\n## 5.')[0]
    return set(re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', phan4, re.M))
a, b = yeu_cau(cu['KE-HOACH-v28.md']), yeu_cau(moi['KE-HOACH-v28.md'])
kiem('bo ma yeu cau khong doi (%d)' % len(b), a == b and len(b) == 65, 'them %s bot %s' % (sorted(b - a), sorted(a - b)))

# 2. chu moi phai co, chu cu phai het
CO = {
    'KE-HOACH-v28.md': ['**Rev 5 — CỔNG G1 ĐẠT (04/10/2026).**', '11. **Rev 5 — sau thiết kế AP1**', 'Phần tử đồ thị 710×422, nhỏ hơn v27 8,4 %',
                        'gồm cả 3 chữ đơn vị trục', '**Cỡ 18 chỉ dùng kiểu đậm**', 'Cỡ 24 (thẻ, ô lệnh máy)', 'bỏ tiêu chí số phủ mực',
                        'giếng ngưỡng DE/FCs trong hàng mốc là ô chạm 70 × 70', 'Ngoại lệ đã duyệt ở G1: ABW-02', '(Rev 5, ĐNTĐ-14)',
                        '(đã chốt ở G1, Rev 5)', 'Rev 5 (T-FONT4, AP1)', '**Rev 5: chốt ở G1 (04/10/2026)**', '| Hàng mốc | x 8–718, y 8–78 |',
                        '| Đồ thị (phần tử 9.1) | x 8–718, y 86–508 |', 'Nút chế độ 112 × 70', 'START/STOP 158 × 70', '| Thẻ số con trỏ | y 482–508 |',
                        '3 mục điều hướng 86 px', 'hàng nút 112 + 14 + 158 = 284', '3 × 86 + 2 × 14 = 286', '**Rev 5 — chốt ở G1:**',
                        '**Rev 5 (G1):** quy cách', 'Rev 5: AP0b và AP1 xong', '| G0b | Bảng nghĩa lệnh, từ điển số liệu, quy tắc nguồn từng cơ cấu, nhãn song ngữ, truy vết yêu cầu khách. **Đạt 04/10/2026**',
                        '**Đạt 04/10/2026** (lệnh L18)', '**Rev 5: phần tử đồ thị 710×422 (−8,4 %) theo ĐNTĐ-10**', 'G1_thiet-ke.md (Rev 5)', '`sua_rev5.py`, `kiem_rev5.py`'],
    '00_HO-SO-CHUAN-BI.md': ['**Rev 5 (04/10/2026) — thi công theo từng lệnh.**', '| Bản hồ sơ | **Rev 5** — chốt 04/10/2026.', '| L17 | 04/10 |', '| L18 | 04/10 | "duyệt G1" |',
                             '(Rev 5: 710×422, −8,4 % theo ĐNTĐ-10)', '3a. (Rev 5) Từ AP2 đọc thêm', '**Kết quả (Rev 5):** AP1 xong', '3b. (Rev 5, G1) Bộ gác',
                             '3c. (Rev 5, ĐNTĐ-14)', '3d. (Rev 5) Toạ độ', 'Mã băm các file hồ sơ Rev 5', '| Thiết kế (G1) |', 'đã trả lời ở G0b — Rev 5',
                             '| `luu-tru\\Rev4\\` |', '`G1_thiet-ke.md` (Rev 5)', '16 biên bản `BB_T-*.md`', 'đóng băng ở G1 (Rev 5)'],
    'thiet-ke/NGU-NGHIA.md': ['Rev 5 (cổng G1, lệnh L18)', '(tiếng Anh: Auto / PC / Hand', 'Ghi "Hồ sơ" / "Profile" chỉ khi W40023 = 1', '(Rev 5, ĐNTĐ-12:'],
}
KHONG = {
    'KE-HOACH-v28.md': ['Vùng vẽ 710×460, bằng v27 trong 0,2 % (lưới 5.4)', 'các dòng 12–32 của bảng trên chờ kết quả đó', 'Chốt bằng mockup ở G1.',
                        'Nút chế độ 100 × 70', '3 mục điều hướng 84 px', '3 × 84 + 2 × 14 = 280', '(nháp, chốt ở G1)', 'Vị trí ô nhập (trên màn này hay ở màn hồ sơ) chốt ở G1',
                        'Chữ đậm chỉ dùng các cỡ đã đo là đậm thật', '(dải trạng thái, hàng mốc) chỉ hiển thị', 'Hàng mốc y 8–40'],
    '00_HO-SO-CHUAN-BI.md': ['| **Trạng thái** | **Rev 4 (04/10/2026)', 'Báo cáo cổng. Rev 4: `G0_kha-thi.md`', 'thợ trả lời về ngưỡng DE/FCs và khoảng cách đọc số'],
    'thiet-ke/NGU-NGHIA.md': ['Ghi "Tự động (theo hồ sơ)" chỉ khi'],
}
for f, ds in CO.items():
    thieu = [s for s in ds if s not in moi[f]]
    kiem('%s: %d chuoi moi co du' % (f, len(ds)), not thieu, 'thieu: %s' % thieu)
for f, ds in KHONG.items():
    con = [s for s in ds if s in moi[f]]
    kiem('%s: %d chuoi cu da het' % (f, len(ds)), not con, 'con: %s' % con)
dong_ico = [l for l in moi['KE-HOACH-v28.md'].split('\n') if l.startswith('| R-ICO-01 | Một họ icon nét')]
kiem('R-ICO-01 khong con tieu chi phu muc 0,12-0,25', len(dong_ico) == 1 and '0,12–0,25' not in dong_ico[0])


# 3. bang markdown: khong them dong lech so cot
def lech_cot(t):
    ra, bang = set(), []
    for l in t.split('\n') + ['']:
        if l.startswith('|'):
            bang.append(l)
            continue
        if len(bang) >= 2:
            n0 = len(re.findall(r'(?<!\\)\|', bang[0]))
            for r in bang[2:]:
                if len(re.findall(r'(?<!\\)\|', r)) != n0:
                    ra.add(r[:60])
        bang = []
    return ra
for f in FILES:
    moi_lech = lech_cot(moi[f]) - lech_cot(cu[f])
    kiem('%s: khong them dong bang lech so cot' % f, not moi_lech, '%s' % sorted(moi_lech))

# 4. file ho so khac khong doi; nguon khong doi
GIU = {'SOAT-KE-HOACH-Rev2.md': 'ff7e9786f3770d54', 'PHU-LUC-A_phan-tich-giao-dien-Sang.md': 'ed4a24d9295f641c',
       'PHU-LUC-B_nang-luc-Delta-binary.md': 'ffbc62a009e1856e', 'PHU-LUC-C_che-do-rang-man-chung.md': '2c94e2e52171734f',
       'PHU-LUC-D_y-kien-Codex.md': 'bfc8e2c99545340d'}
for f, mb in GIU.items():
    kiem('%s khong doi' % f, h16(os.path.join(HS, f)) == mb)
for ten, p, mb in (('v26', 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa', '7351ef51786ad029'),
                   ('v27', 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v27.dpa', '801db5371e62a714')):
    kiem('nguon %s khong doi' % ten, h16(p) == mb)

# 5. tom tat thay doi
for f in FILES:
    sm = difflib.SequenceMatcher(None, cu[f].split('\n'), moi[f].split('\n'))
    doi = [op for op in sm.get_opcodes() if op[0] != 'equal']
    print('     %s: %d cho doi, %d -> %d dong, ma bam moi %s' % (f, len(doi), len(cu[f].split('\n')), len(moi[f].split('\n')), h16(os.path.join(HS, f))))

print('KET QUA: %d/%d muc dat' % (sum(kq), len(kq)))
sys.exit(0 if all(kq) else 1)
