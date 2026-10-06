# -*- coding: utf-8 -*-
"""Kiem tinh nhat quan cua ho so Rev 3. In ra tung muc DAT/LOI; ma thoat 1 neu co LOI."""
import os, re, sys, json

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda n: open(os.path.join(HS, n), encoding='utf-8-sig').read()
kh, hs, pc, so = rd('KE-HOACH-v28.md'), rd('00_HO-SO-CHUAN-BI.md'), rd('PHU-LUC-C_che-do-rang-man-chung.md'), rd('SOAT-KE-HOACH-Rev2.md')
loi = []


def chk(ten, ok, ct=''):
    print(('DAT ' if ok else 'LOI ') + ten + (' — ' + str(ct) if ct else ''))
    if not ok:
        loi.append(ten)


def muc(t, dau, cuoi):
    a = t.index(dau)
    b = t.index(cuoi, a) if cuoi else len(t)
    return t[a:b]


# 1. Yeu cau: dem ma o muc 4 (dong bang bat dau bang "| R-")
m4 = muc(kh, '## 4. Bảng yêu cầu', '## 5. Khái niệm thiết kế')
req = re.findall(r'^\| (R-[A-Z]+-[A-Z]?\d+) \|', m4, re.M)
chk('64 yeu cau, khong trung ma', len(req) == 64 and len(set(req)) == 64, '%d ma, %d khac nhau' % (len(req), len(set(req))))
nhom = {}
for r in req:
    nhom[r.split('-')[1]] = nhom.get(r.split('-')[1], 0) + 1
print('    theo nhom:', ' '.join('%s=%d' % kv for kv in sorted(nhom.items())))

# 2. Ca kiem P01..P24
m8 = muc(kh, '## 8. Kế hoạch kiểm và nghiệm thu', '### 8.1')
ps = re.findall(r'^\| (P\d\d) \|', m8, re.M)
chk('24 ca kiem P01-P24 lien tuc', ps == ['P%02d' % i for i in range(1, 25)], len(ps))

# 3. Bang truy vet: moi yeu cau co dong; ca kiem dan toi phai ton tai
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
chk('Bang truy vet phu du 64 yeu cau', not thieu and not thua, 'thieu %s; thua %s' % (thieu, thua))

# 3b. Yeu cau ghi o cot "Yeu cau" cua bang P phai ton tai (mo rong dang R-MOD-01…08)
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
chk('Moi yeu cau trong v28 deu co it nhat 1 ca kiem P (tru T-CURSOR cho B8)', khong_p in ([], ), khong_p)

# 4. FMEA F1..F17 co cot AP
m9 = muc(kh, '## 9. Rủi ro', '## 10.')
fs = re.findall(r'^\| (F\d+) \|', m9, re.M)
chk('FMEA F1-F17', fs == ['F%d' % i for i in range(1, 18)], len(fs))
ap_sai = []
for l in m9.split('\n'):
    if re.match(r'^\| F\d+ \|', l):
        c = [x.strip() for x in l.strip('|').split('|')]
        s, o, dd, rpn, ap = int(c[3]), int(c[4]), int(c[5]), int(c[6].replace('*', '')), c[7].replace('*', '')
        if s * o * dd != rpn:
            ap_sai.append('%s RPN' % c[0])

        def bang(s, o, d):
            di = 0 if d >= 7 else 1 if d >= 5 else 2 if d >= 2 else 3
            if s >= 9:
                t = {4: 'HHHH', 3: 'HHHH', 2: 'HHHM', 1: 'HMLL', 0: 'LLLL'}
            elif s >= 7:
                t = {4: 'HHHH', 3: 'HHHM', 2: 'HMMM', 1: 'MMLL', 0: 'LLLL'}
            elif s >= 4:
                t = {4: 'HHMM', 3: 'MMML', 2: 'MLLL', 1: 'LLLL', 0: 'LLLL'}
            elif s >= 2:
                t = {4: 'MMLL', 3: 'LLLL', 2: 'LLLL', 1: 'LLLL', 0: 'LLLL'}
            else:
                return 'L'
            oi = 4 if o >= 8 else 3 if o >= 6 else 2 if o >= 4 else 1 if o >= 2 else 0
            return t[oi][di]
        if bang(s, o, dd) != ap:
            ap_sai.append('%s AP %s≠%s' % (c[0], ap, bang(s, o, dd)))
chk('FMEA: RPN = SxOxD va AP dung bang', not ap_sai, ap_sai)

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

# 7. Soat cac chu cu con sot
sot = {
    'KE-HOACH': (kh, ['CHỜ CHỦ MÁY DUYỆT', 'chờ D15', 'thêm tiếng Đức?', '8 gói việc', '44×44', '8/8 kịch bản', 'P01–P15', 'Cần chủ máy quyết', 'Chủ máy xác nhận khoảng cách thực tế']),
    '00': (hs, ['⏳ CHỜ', 'P01–P15', '**13** thử nghiệm', '8 kịch bản', 'EN ISO 13850/13849-1/EN 746-2', 'chờ chủ máy\n', '17 quyết định đang chờ', 'G4_22-man']),
    'PHU-LUC-C': (pc, ['Chip chế độ có thể chạm', 'thử trước', 'Khoá có biển cấm khi W40015 = 2 (R-MOD-06)']),
}
for ten, (t, ds) in sot.items():
    con = [s for s in ds if s in t]
    chk('Khong sot chu cu trong ' + ten, not con, con)

# 8. So lieu luoi 5.4
chk('Luoi: doc 8+500+14+70+8=600', 8 + 500 + 14 + 70 + 8 == 600)
chk('Luoi: cot phai 70+14+116+14+70=284 va 100+14+170=284', 70 + 14 + 116 + 14 + 70 == 284 and 100 + 14 + 170 == 284 and 1016 - 732 == 284)
chk('Luoi: thanh duoi 280+20+700=1000<=1008', 3 * 84 + 2 * 14 == 280 and 7 * 88 + 6 * 14 == 700)
chk('Luoi: cot phai ket thuc 476<=508', 56 + 84 + 14 + 70 + 14 + 70 + 14 + 70 + 14 + 70 == 476)
chk('Dien tich 710x460=326600 (-0,2 %) ; 710x422=299620 (-8,4 %)', 710 * 460 == 326600 and 710 * 422 == 299620 and round((326600 / 327168 - 1) * 100, 1) == -0.2 and round((299620 / 327168 - 1) * 100, 1) == -8.4)
mm = 0.2162
chk('Quy doi: 70 px=%.1f mm, 14 px=%.1f mm, 56 px=%.1f mm, 93 px=%.1f mm' % (70 * mm, 14 * mm, 56 * mm, 93 * mm), 70 * mm > 15 and 14 * mm >= 3 and 93 * mm > 20)
import math
goc = lambda co, d: math.degrees(2 * math.atan(co * 0.716 * mm / (2 * d * 1000))) * 60
chk("Goc nhin: co 48 o 1,5 m = %.1f' ; co 28 = %.1f' ; co 40 = %.1f'" % (goc(48, 1.5), goc(28, 1.5), goc(40, 1.5)), abs(goc(48, 1.5) - 17.0) < 0.1 and abs(goc(28, 1.5) - 9.9) < 0.1)

# 9. Lien ket file trong ho so
for ten, t in (('KE-HOACH', kh), ('00', hs), ('SOAT', so), ('PHU-LUC-C', pc)):
    hong = [f for f in re.findall(r'\]\(([A-Za-z0-9_\-\.]+\.(?:md|json))\)', t) if not os.path.exists(os.path.join(HS, f))]
    chk('Lien ket file trong ' + ten, not hong, hong)

# 10. SOAT: 26 phat hien
ss = re.findall(r'^\| (S-\d\d) \|', so, re.M)
chk('SOAT co S-01..S-26', ss == ['S-%02d' % i for i in range(1, 27)], len(ss))

print('\nKET QUA: %s' % ('DAT TOAN BO' if not loi else '%d LOI: %s' % (len(loi), loi)))
sys.exit(1 if loi else 0)
