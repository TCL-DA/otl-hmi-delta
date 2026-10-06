# -*- coding: utf-8 -*-
"""Kiem tinh nhat quan cua ho so Rev 4 (sau khi ap DNTD-01..09). In tung muc DAT/LOI; ma thoat 1 neu co LOI.
   Phan 1-10: cac muc cua kiem_rev3.py, doi 64 -> 65 yeu cau. Phan 11-18: muc rieng cua Rev 4."""
import os, re, sys, json, math, hashlib

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda n: open(os.path.join(HS, n), encoding='utf-8-sig').read()
kh, hs, pc, so = rd('KE-HOACH-v28.md'), rd('00_HO-SO-CHUAN-BI.md'), rd('PHU-LUC-C_che-do-rang-man-chung.md'), rd('SOAT-KE-HOACH-Rev2.md')
pb, g0, nk = rd('PHU-LUC-B_nang-luc-Delta-binary.md'), rd('bao-cao/G0_kha-thi.md'), rd('NHAT-KY.md')
loi = []
SO_YC = 65


def chk(ten, ok, ct=''):
    print(('DAT ' if ok else 'LOI ') + ten + (' — ' + str(ct) if ct else ''))
    if not ok:
        loi.append(ten)


def muc(t, dau, cuoi):
    a = t.index(dau)
    b = t.index(cuoi, a) if cuoi else len(t)
    return t[a:b]


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# 1. Yeu cau
m4 = muc(kh, '## 4. Bảng yêu cầu', '## 5. Khái niệm thiết kế')
req = re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', m4, re.M)
chk('%d yeu cau, khong trung ma' % SO_YC, len(req) == SO_YC and len(set(req)) == SO_YC, '%d ma, %d khac nhau' % (len(req), len(set(req))))
nhom = {}
for r in req:
    nhom[r.split('-')[1]] = nhom.get(r.split('-')[1], 0) + 1
print('    theo nhom:', ' '.join('%s=%d' % kv for kv in sorted(nhom.items())))

# 2. Ca kiem P01..P24
m8 = muc(kh, '## 8. Kế hoạch kiểm và nghiệm thu', '### 8.1')
ps = re.findall(r'^\| (P\d\d) \|', m8, re.M)
chk('24 ca kiem P01-P24 lien tuc', ps == ['P%02d' % i for i in range(1, 25)], len(ps))

# 3. Bang truy vet
m81 = muc(kh, '### 8.1', '## 9. Rủi ro')
rows = [l for l in m81.split('\n') if l.startswith('| R-')]
phu = set()
for l in rows:
    cot = [c.strip() for c in l.strip('|').split('|')]
    for r in re.findall(r'R-[A-Z]+-[A-Z]?\d+', cot[0]):
        phu.add(r)
    for p in re.findall(r'P\d\d', cot[1]):
        if p not in ps:
            loi.append('RTM dan %s khong ton tai' % p)
    if not cot[2]:
        loi.append('RTM thieu cong: ' + cot[0])
thieu = [r for r in req if r not in phu]
thua = [r for r in phu if r not in req]
chk('Bang truy vet phu du %d yeu cau' % SO_YC, not thieu and not thua, 'thieu %s; thua %s' % (thieu, thua))

dan = set()
for l in m8.split('\n'):
    if not re.match(r'^\| P\d\d \|', l):
        continue
    c = l.strip('|').split('|')[-1]
    for a, b, e in re.findall(r'(R-[A-Z]+)-(\d+)…(\d+)', c):
        for i in range(int(b), int(e) + 1):
            dan.add('%s-%02d' % (a, i))
    for r in re.findall(r'R-[A-Z]+-[A-Z]?\d+', c):
        dan.add(r)
la = sorted(r for r in dan if r not in req)
chk('Bang P chi dan yeu cau co that', not la, la)
khong_p = sorted(r for r in req if r not in dan and r not in ('R-CHT-02', 'R-ALM-01', 'R-ALM-02', 'R-CUS-B9'))
chk('Moi yeu cau trong v28 deu co it nhat 1 ca kiem P', khong_p == [], khong_p)

# 4. FMEA
m9 = muc(kh, '## 9. Rủi ro', '## 10.')
fs = re.findall(r'^\| (F\d+) \|', m9, re.M)
chk('FMEA F1-F17', fs == ['F%d' % i for i in range(1, 18)], len(fs))

# 5. Quyet dinh D1..D20 o ca 3 noi
for ten, t, dau, cuoi in (('KE-HOACH §10', kh, '## 10. Sổ quyết định', '## 11.'), ('00 §4', hs, '## 4. Sổ quyết định', '## 5.'), ('SOAT §3', so, '## 3. Sổ quyết định', '## 4.')):
    ds = re.findall(r'^\| (D\d+)[ |(]', muc(t, dau, cuoi), re.M)
    chk('D1-D20 trong ' + ten, ds == ['D%d' % i for i in range(1, 21)], len(ds))

# 6. Kich ban C.6 = 13; thu nghiem AP0 = 15
kb = re.findall(r'^\| (\d+) \|', muc(pc, '## C.6', '## C.7'), re.M)
chk('C.6 co 13 kich ban', kb == [str(i) for i in range(1, 14)], len(kb))
tn = re.findall(r'^   \| (T-[A-Z]+)', muc(hs, '### AP0 — Thử khả thi', '### AP0-P'), re.M)
chk('AP0 co 15 thu nghiem (00 §5)', len(tn) == 15 and len(set(tn)) == 15, tn)
tn2 = set(re.findall(r'\*\*(T-[A-Z]+)\*\*', muc(kh, '| **AP0** Thử khả thi', '| **AP0-P**')))
chk('AP0 15 thu nghiem khop giua KE-HOACH va 00', tn2 == set(tn), sorted(tn2 ^ set(tn)))

# 7. Chu cu con sot (Rev 3 + Rev 4)
sot = {
    'KE-HOACH': (kh, ['CHỜ CHỦ MÁY DUYỆT', 'chờ D15', 'thêm tiếng Đức?', '8 gói việc', '44×44', '8/8 kịch bản', 'P01–P15', 'Cần chủ máy quyết',
                      'dùng SVG gốc nếu thử T-SVG đạt', 'Đường nền vẽ nhạt hoặc nét đứt', 'Đường REF nét đứt', 'nếu T-CURSOR đạt',
                      'Delta chắc chắn có Arial/Tahoma/Verdana/DeltaSans', '31 làm ngay', 'Ba kỹ thuật không làm được', '| 56 | 8,67 mm',
                      'chú thích mốc, dải pha. Cần firmware. |']),
    '00': (hs, ['⏳ CHỜ', 'P01–P15', '**13** thử nghiệm', '8 kịch bản', 'EN ISO 13850/13849-1/EN 746-2', '17 quyết định đang chờ', 'G4_22-man',
                'B8 nếu T-CURSOR đạt', 'bảng truy vết 64 yêu cầu', '**64 yêu cầu**', 'CHƯA THI CÔNG — chỉ làm khi']),
    'PHU-LUC-C': (pc, ['Chip chế độ có thể chạm', 'thử trước', 'Khoá có biển cấm khi W40015 = 2 (R-MOD-06)']),
    'PHU-LUC-B': (pb, ['(thử T-DASH)', '(thử T-ARC)', '(thử T-SVG)', '(thử T-POS)', '(thử T-CURVE)', '(thử T-ALM)', 'DeltaSans có sẵn',
                       '48/51 (94 %) làm được', 'ví dụ Delta `Style=770` (T-DASH)', 'kiểm lại ở AP0 (có thể dùng']),
}
for ten, (t, ds) in sot.items():
    con = [s for s in ds if s in t]
    chk('Khong sot chu cu trong ' + ten, not con, con)

# 8. So lieu luoi 5.4 va goc nhin
chk('Luoi: doc 8+500+14+70+8=600', 8 + 500 + 14 + 70 + 8 == 600)
chk('Dien tich 710x460=326600 (-0,2 %)', 710 * 460 == 326600 and round((326600 / 327168 - 1) * 100, 1) == -0.2)
mm = 0.2162
goc = lambda co, d: math.degrees(2 * math.atan(co * 0.716 * mm / (2 * d * 1000))) * 60
tam = lambda co, phut: co * 0.716 * mm / math.tan(math.radians(phut / 60)) / 1000
chk("Goc nhin co 48 o 1,5 m = %.1f'" % goc(48, 1.5), abs(goc(48, 1.5) - 17.0) < 0.1)
chk("Dong co 64 (Rev 4): cao %.2f mm; %.1f' o 0,5 m; %.1f' o 1,5 m; doc toi %.2f / %.2f m" % (64 * 0.716 * mm, goc(64, 0.5), goc(64, 1.5), tam(64, 16), tam(64, 20)),
    abs(64 * 0.716 * mm - 9.91) < 0.005 and abs(goc(64, 0.5) - 68.1) < 0.05 and abs(goc(64, 1.5) - 22.7) < 0.05 and abs(tam(64, 16) - 2.13) < 0.005 and abs(tam(64, 20) - 1.70) < 0.005
    and '| 64 | 9,91 mm | 68,1′ | 22,7′ | 2,13 / 1,70 m |' in kh)
chk("T-FONT: 35 px = %.2f mm -> %.1f' o 1,5 m; le (138-117)/2 = %.1f px" % (35 * mm, math.degrees(2 * math.atan(35 * mm / 3000)) * 60, (138 - 117) / 2),
    abs(35 * mm - 7.57) < 0.005 and abs(math.degrees(2 * math.atan(35 * mm / 3000)) * 60 - 17.3) < 0.05 and (138 - 117) / 2 == 10.5)

# 9. Lien ket file (ca thu muc con)
for ten, t in (('KE-HOACH', kh), ('00', hs), ('SOAT', so), ('PHU-LUC-C', pc), ('PHU-LUC-B', pb)):
    hong = [f for f in re.findall(r'\]\(([A-Za-z0-9_\-\./]+\.(?:md|json))\)', t) if not os.path.exists(os.path.join(HS, f))]
    chk('Lien ket file trong ' + ten, not hong, hong)

# 10. SOAT: 26 phat hien
ss = re.findall(r'^\| (S-\d\d) \|', so, re.M)
chk('SOAT co S-01..S-26', ss == ['S-%02d' % i for i in range(1, 27)], len(ss))

# ---------------------------------------------------------------- Rev 4
KH = '✅🟨❌🔷'


def trang_thai(o):
    o = o.replace('*', '').strip()
    return next((c for c in o if c in KH), '?')


# 11. Bang 51 ky thuat: PHU-LUC-B B.8 khop bao cao G0 muc 4
b8 = {}
for m in re.finditer(r'^\| (K\d\d) \| [^|]* \| ([^|]*) \|', muc(pb, '## B.8', '## B.9').replace('\\|', '¦'), re.M):  # dong K31 co dau | da thoat
    b8[m.group(1)] = trang_thai(m.group(2))
g4 = {}
for m in re.finditer(r'^\| (K\d\d) \| [^|]* \| [^|]* \| ([^|]*) \|', muc(g0, '## 4. Bảng 51', '## 5.'), re.M):
    g4[m.group(1)] = trang_thai(m.group(2))
chk('B.8 co du K01-K51', sorted(b8) == ['K%02d' % i for i in range(1, 52)], len(b8))
lech = sorted(k for k in b8 if b8[k] != g4.get(k))
chk('B.8 khop tung dong voi bao cao G0 muc 4', not lech and len(g4) == 51, lech)
dem = {c: list(b8.values()).count(c) for c in KH}
chk('B.8 dem duoc: goc %d, cach khac %d, khong %d, chua thu %d' % (dem['✅'], dem['🟨'], dem['❌'], dem['🔷']),
    (dem['✅'], dem['🟨'], dem['❌'], dem['🔷']) == (34, 8, 7, 2))
chk('B.8 bang tong ghi 34 / 2 / 8 / 7',
    all(s in pb for s in ('| ✅ Làm ngay bằng phần tử gốc | 34 |', '| 🔷 Có trong binary/định dạng, chưa thử (K41, K44) | 2 |', '| 🟨 Cách khác | 8 |', '| ❌ Không làm được | 7 |')))
m0 = muc(kh, '## 0. Tóm tắt điều hành', '## 1.')
chk('KE-HOACH muc 0 ghi 34 / 2 / 8 / 7',
    all(s in m0 for s in ('đã chứng minh | **34** |', 'chưa chạy thử | **2** |', '(ảnh, macro) | **8** |', '| Không làm được | **7** |')))
chk('KE-HOACH muc 6 ghi 34 / 8 / 7 / 2', '34 làm bằng phần tử gốc · 8 cách khác · 7 không làm được · 2 chưa thử (K41, K44)' in kh)

# 12. R-ALM-05 co o 4 noi
chk('R-ALM-05: yeu cau, ca kiem P21, bang truy vet, so tay AP4',
    '| R-ALM-05 | **Cảnh báo nghiêm trọng' in m4 and 'R-ALM-05, R-CUS-B4 |' in m8 and '| R-ALM-05 | P21 | G4 |' in m81 and 'R-ALM-05)** Giữ cảnh báo nghiêm trọng' in hs)

# 13. 9 DNTD deu co dau vet trong ho so va da ghi nhat ky
dau_vet = {'ĐNTĐ-01': kh, 'ĐNTĐ-02': kh, 'ĐNTĐ-03': kh, 'ĐNTĐ-04': kh, 'ĐNTĐ-05': kh, 'ĐNTĐ-06': kh, 'ĐNTĐ-07': kh, 'ĐNTĐ-08': kh, 'ĐNTĐ-09': kh}
thieu_dv = [d for d, t in dau_vet.items() if d not in t]
chk('KE-HOACH dan du DNTD-01..09', not thieu_dv, thieu_dv)
thieu_st = [d for d in ('ĐNTĐ-06', 'ĐNTĐ-07', 'ĐNTĐ-08', 'ĐNTĐ-09') if d not in muc(hs, '### AP1 — Thiết kế', '### AP6')]
chk('So tay AP1-AP4 dan DNTD-06..09', not thieu_st, thieu_st)
dn = re.findall(r'^\| (ĐNTĐ-\d\d) \|', nk, re.M)
chk('Nhat ky co ĐNTĐ-01..09', dn[:9] == ['ĐNTĐ-%02d' % i for i in range(1, 10)], dn)

# 14. Dau Rev 4 va lenh L14-L16
chk('KE-HOACH, 00, PHU-LUC-B mang dau Rev 4', '**Rev 4 — CỔNG G0 ĐẠT' in kh and '| Bản hồ sơ | **Rev 4**' in hs and '**Rev 4 (04/10/2026):**' in pb)
ls = re.findall(r'^\| (L\d+) \|', muc(hs, '## 1. Lệnh của chủ máy', '## 2.'), re.M)
chk('00 §1 co L1-L16 lien tuc', ls == ['L%d' % i for i in range(1, 17)], ls)

# 15. Ban luu Rev 3 khop moc goc Rev 3; v26, v27 khong doi
mg3 = {'00_HO-SO-CHUAN-BI.md': 'cc46bd460d8bf64f', 'KE-HOACH-v28.md': '749c5ee10e529603', 'PHU-LUC-B_nang-luc-Delta-binary.md': 'd0cbbf1563d1ffd9'}
sai = [f for f, h in mg3.items() if h16(os.path.join(HS, 'luu-tru', 'Rev3', f)) != h]
chk('luu-tru/Rev3 khop moc goc Rev 3', not sai, sai)
st = json.load(open(os.path.join(HS, 'trang-thai.json'), encoding='utf-8'))
mg = st['moc_goc']
sai = [k for k in ('nguon_v26', 'hien_trang_v27') if h16(mg[k]['file']) != mg[k]['sha256_16']]
chk('v26, v27 khong doi ma bam', not sai, sai)

# 16. File khong doi o Rev 4 van giu ma bam Rev 3
giu = {'SOAT-KE-HOACH-Rev2.md': 'ff7e9786f3770d54', 'PHU-LUC-A_phan-tich-giao-dien-Sang.md': 'ed4a24d9295f641c',
       'PHU-LUC-C_che-do-rang-man-chung.md': '2c94e2e52171734f', 'PHU-LUC-D_y-kien-Codex.md': 'bfc8e2c99545340d'}
sai = [f for f, h in giu.items() if h16(os.path.join(HS, f)) != h]
chk('4 file ho so khong sua van giu ma bam Rev 3', not sai, sai)

# 17. Bang Markdown: moi dong bang trong 3 file da sua co cung so cot voi dong tieu de cua bang do
def bang_lech(t):
    ra, cot, dau = [], None, None
    for i, l in enumerate(t.split('\n'), 1):
        s = l.strip()
        if s.startswith('|') and s.endswith('|'):
            n = len(re.sub(r'`[^`]*`', '', s.replace('\\|', '¦')).strip('|').split('|'))
            if cot is None:
                cot, dau = n, i
            elif n != cot:
                ra.append('dong %d: %d cot (bang tu dong %d co %d)' % (i, n, dau, cot))
        else:
            cot = None
    return ra
for ten, t in (('KE-HOACH', kh), ('00', hs), ('PHU-LUC-B', pb), ('bao cao G0', g0)):
    bl = bang_lech(t)
    chk('Bang Markdown deu cot trong ' + ten, not bl, bl[:6])

print('\nKET QUA: %s' % ('DAT TOAN BO' if not loi else '%d LOI: %s' % (len(loi), loi)))
sys.exit(1 if loi else 0)
