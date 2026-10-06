# -*- coding: utf-8 -*-
"""Kiem Rev 6 sau khi chay sua_rev6.py: so voi ban Rev 5 da luu o luu-tru/Rev5.
   Ma thoat 1 neu co muc khong dat."""
import difflib, hashlib, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LT = os.path.join(HS, 'luu-tru', 'Rev5')
kq = []


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def doc(p):
    return open(p, encoding='utf-8-sig').read().replace('\r\n', '\n')


def kiem(ten, dat, chi_tiet=''):
    kq.append(dat)
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — ' + chi_tiet) if chi_tiet else ''))


# file: (ma bam Rev 5, so dong duoc thay, so dong duoc them)
FILES = {'KE-HOACH-v28.md': ('c9c890d7f011a1ce', 6, 8),
         '00_HO-SO-CHUAN-BI.md': ('d7c2bc710b28bd2b', 3, 1),
         'PHU-LUC-C_che-do-rang-man-chung.md': ('2c94e2e52171734f', 4, 0)}
cu, moi = {}, {}
for f, (mb, thay, them) in FILES.items():
    p = os.path.join(LT, f)
    kiem('ban luu Rev 5 %s khop ma bam Rev 5' % f, os.path.exists(p) and h16(p) == mb)
    cu[f], moi[f] = doc(p), doc(os.path.join(HS, f))
    a, b = cu[f].split('\n'), moi[f].split('\n')
    bot = [x[2:] for x in difflib.ndiff(a, b) if x.startswith('- ')]
    co = [x[2:] for x in difflib.ndiff(a, b) if x.startswith('+ ')]
    kiem('%s: dung %d dong Rev 5 duoc thay, %d dong them; khong dong nao khac doi' % (f, thay, them),
         len(bot) == thay and len(co) == thay + them, 'bot %d, co %d' % (len(bot), len(co)))


def yeu_cau(t):
    return set(re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', t.split('\n## 5.')[0], re.M))


a, b = yeu_cau(cu['KE-HOACH-v28.md']), yeu_cau(moi['KE-HOACH-v28.md'])
kiem('bo ma yeu cau khong doi (%d)' % len(b), a == b and len(b) == 65, 'them %s bot %s' % (sorted(b - a), sorted(a - b)))

CO = {
    'KE-HOACH-v28.md': ['**Rev 6 (05/10/2026)', 'Rev 6: 05/10/2026', '12. **Rev 6 — sau khi dựng thư viện AP2 và review G2**',
                        '**ĐNTĐ-15, phương án A', '**ĐNTĐ-16, phương án B', '**ĐNTĐ-17 — duyệt 5 chỗ', '**ĐNTĐ-18, phương án A', '**ĐNTĐ-19, phương án A',
                        '**chữ tĩnh 10.6 vẽ lúc chạy (`UseBMPText=0`)**', 'Rev 6 (ĐNTĐ-19): không dùng khoá `Twinkles`', 'icon khoá 24 px đọc cùng coil',
                        'ô cài cũng khoá nhưng không hiện biển cấm'],
    '00_HO-SO-CHUAN-BI.md': ['| DG6 | (Rev 6, ĐNTĐ-15) Chữ tĩnh 10.6 **vẽ lúc chạy**', 'Mã băm các file hồ sơ Rev 6', '| `luu-tru\\Rev5\\` |', '`G2_tra-loi-Codex_2026-10-05.md` (Rev 6)'],
    'PHU-LUC-C_che-do-rang-man-chung.md': ['Rev 6 (ĐNTĐ-16): khi khoá hiện icon khoá 24 px', 'Rev 6, ĐNTĐ-17: biển cấm ở hai nút ±', '| Dấu khoá + lý do (màn 2: icon khoá',
                                           'chữ nguồn "Tự động"'],
}
KHONG = {
    'KE-HOACH-v28.md': ['mọi Text 10.6 `SmoothFont=1`', 'có biển cấm và lý do bằng chữ.'],
    '00_HO-SO-CHUAN-BI.md': ['Mã băm các file hồ sơ Rev 5'],
    'PHU-LUC-C_che-do-rang-man-chung.md': ['| Biển cấm + lý do; W40023 không đổi.'],
}
for f, ds in CO.items():
    thieu = [s for s in ds if s not in moi[f]]
    kiem('%s: du %d chuoi moi' % (f, len(ds)), not thieu, str(thieu))
for f, ds in KHONG.items():
    con = [s for s in ds if s in moi[f]]
    kiem('%s: het %d chuoi cu' % (f, len(ds)), not con, str(con))

# thiet ke G1 khong doi (B0 kiem ma bam; o day chi nhac lai 2 file chinh)
for f, mb in (('thiet-ke/STYLEGUIDE.md', 'd6a5578ecfe591f0'), ('thiet-ke/tokens.json', '4651f18bb8e920b7'), ('thiet-ke/NGU-NGHIA.md', 'f8d4dc10bbe97e42')):
    kiem('%s giu ma bam G1' % f, h16(os.path.join(HS, f)) == mb)

print('KET QUA kiem_rev6: %d/%d dat' % (sum(kq), len(kq)))
sys.exit(0 if all(kq) else 1)
