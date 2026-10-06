# Đo định lượng: màu nền/chữ + tương phản WCAG, cỡ chữ (chiều cao nét), độ dày nét icon, lưới khoảng cách
import os
from collections import Counter
from PIL import Image

REF = "F:/Kho-anh/images-giao diện 30kg hiện đại/"
V27 = "F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/anh-ket-qua-261003/08_v27_UI-moi/"
OUT = "C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/a0cf71a0-5eba-40fa-aa40-8af008817c2b/scratchpad/"

_cache = {}
def img(p):
    if p not in _cache:
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]

def lum(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def hx(c):
    return "#%02X%02X%02X" % c

def dist(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))

def fg_bg(p, box):
    """bg = màu nhiều nhất; fg = màu xuất hiện >=2% số điểm mực có tương phản lớn nhất với bg"""
    im = img(p).crop(box)
    px = list(im.getdata())
    c = Counter(px)
    bg = c.most_common(1)[0][0]
    ink = [q for q in px if dist(q, bg) > 60]
    if not ink:
        return bg, bg, 1.0
    ci = Counter(ink)
    need = max(2, len(ink) * 0.02)
    cands = [k for k, v in ci.items() if v >= need] or [ci.most_common(1)[0][0]]
    fg = max(cands, key=lambda k: contrast(k, bg))
    return bg, fg, contrast(fg, bg)

def ink_bbox(p, box, thr=90):
    im = img(p).crop(box)
    bg = Counter(im.getdata()).most_common(1)[0][0]
    w, h = im.size
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if dist(im.getpixel((x, y)), bg) > thr:
                xs.append(x); ys.append(y)
    if not xs:
        return None
    return (min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)

def stroke(p, box, thr=90):
    """mode của độ dài các đoạn mực theo hàng + cột ≈ độ dày nét (icon nét)"""
    im = img(p).crop(box)
    bg = Counter(im.getdata()).most_common(1)[0][0]
    w, h = im.size
    m = [[dist(im.getpixel((x, y)), bg) > thr for x in range(w)] for y in range(h)]
    runs = []
    for y in range(h):
        n = 0
        for x in range(w + 1):
            if x < w and m[y][x]:
                n += 1
            elif n:
                runs.append(n); n = 0
    for x in range(w):
        n = 0
        for y in range(h + 1):
            if y < h and m[y][x]:
                n += 1
            elif n:
                runs.append(n); n = 0
    small = [r for r in runs if r <= 12]
    fill = sum(sum(r) for r in m) / (w * h)
    if not small:
        return None, round(fill, 2)
    return Counter(small).most_common(1)[0][0], round(fill, 2)

def scan(p, y=None, x=None, tol=18, minrun=3):
    """chuỗi đoạn màu dọc 1 đường quét: (bắt đầu, dài, màu)"""
    im = img(p)
    w, h = im.size
    pts = [(i, im.getpixel((i, y))) for i in range(w)] if y is not None else [(i, im.getpixel((x, i))) for i in range(h)]
    segs = []
    s, cur = pts[0][0], pts[0][1]
    for i, c in pts[1:]:
        if dist(c, cur) > tol:
            segs.append((s, i - s, hx(cur)))
            s, cur = i, c
    segs.append((s, pts[-1][0] - s + 1, hx(cur)))
    return [g for g in segs if g[1] >= minrun]

# ---------------- 1) màu + tương phản ----------------
R1 = REF + "tong-quan.png"; R2 = REF + "so-do-may.png"; R3 = REF + "cai-dat.png"
R4 = REF + "lam-nong-popup.png"; R5 = REF + "canh-bao.png"; R6 = REF + "ho-so.png"
V2 = V27 + "man02_PROGRAM-MANUAL.png"; V1 = V27 + "man01_SELECT_setup.png"; V5 = V27 + "man05_CONFIG-trang1.png"
V6 = V27 + "man06_PROFILE-trang1.png"

pairs = [
    ("REF header: tên máy", R1, (80, 16, 200, 40)),
    ("REF header: dòng phụ ĐỎ (chế độ/mẻ)", R1, (280, 42, 482, 62)),
    ("REF header: ngày giờ", R1, (836, 42, 1000, 62)),
    ("REF thẻ KPI: nhãn 'Nạp liệu'", R1, (244, 100, 300, 120)),
    ("REF thẻ KPI: số 193,5", R1, (244, 140, 372, 162)),
    ("REF thẻ: nhãn 'Nhiệt độ hạt [°C]'", R1, (252, 586, 360, 606)),
    ("REF thẻ: số lớn 167,8", R1, (258, 622, 372, 670)),
    ("REF thẻ: SP 215,0 (giếng)", R1, (378, 632, 454, 670)),
    ("REF bước 03 mờ 'Làm mát'", R1, (22, 330, 110, 352)),
    ("REF thanh dưới: nhãn tab tắt 'MÁY RANG'", R1, (230, 760, 300, 778)),
    ("REF thanh dưới: tab đang chọn 'TỔNG QUAN'", R1, (70, 760, 150, 778)),
    ("REF thanh dưới: 'KẾT THÚC MẺ'", R1, (1150, 760, 1240, 778)),
    ("REF thanh dưới: 'THÔNG SỐ'", R1, (990, 760, 1065, 778)),
    ("REF trục đồ thị số", R1, (244, 205, 272, 225)),
    ("REF sơ đồ: nhãn 'Gió' thẻ", R2, (60, 192, 92, 210)),
    ("REF sơ đồ: mã 'M-002'", R2, (60, 208, 104, 222)),
    ("REF sơ đồ: tab con chọn 'Máy rang'", R2, (34, 120, 98, 138)),
    ("REF sơ đồ: tab con tắt 'Xả liệu'", R2, (146, 120, 196, 138)),
    ("REF cài đặt: nhãn tham số", R3, (56, 252, 270, 272)),
    ("REF cài đặt: số trong giếng", R3, (298, 250, 360, 276)),
    ("REF cài đặt: dòng mờ (bị khoá)", R3, (56, 594, 260, 612)),
    ("REF cảnh báo: chữ trắng trên dòng đỏ", R5, (326, 202, 520, 220)),
    ("REF popup làm nóng: bước chưa tới", R4, (440, 116, 520, 134)),
    ("REF popup làm nóng: số 29,6", R4, (28, 236, 145, 290)),
    ("REF hồ sơ: nút 'Dùng làm nền' (teal)", R6, (992, 668, 1136, 702)),
    ("V27 man02: nhãn 'Bean temperature'", V2, (798, 84, 930, 102)),
    ("V27 man02: BT xanh 0.0", V2, (798, 106, 836, 130)),
    ("V27 man02: ET đỏ 0.0", V2, (798, 154, 836, 178)),
    ("V27 man02: đơn vị °C xanh", V2, (884, 110, 906, 128)),
    ("V27 man02: số trống xanh lá 60", V2, (868, 296, 908, 324)),
    ("V27 man02: burner hồng 0", V2, (870, 460, 900, 486)),
    ("V27 man02: nhãn nút 'Setup'", V2, (36, 516, 90, 534)),
    ("V27 man02: chữ 'MANUAL'", V2, (30, 12, 140, 40)),
    ("V27 man02: nhãn mốc 'DE'", V2, (284, 8, 310, 22)),
    ("V27 man02: đơn vị '%' xám", V2, (976, 300, 994, 320)),
    ("V27 man02: chú giải trục '300.0'", V2, (18, 140, 56, 158)),
    ("V27 man05: nhãn tham số", V5, (72, 132, 270, 152)),
    ("V27 man05: tiêu đề trang trắng/đen", V5, (64, 12, 420, 40)),
    ("V27 man05: 'PAGE 1 OF 3'", V5, (64, 46, 160, 60)),
    ("V27 man06: 'Invalid' đỏ", V6, (782, 316, 836, 336)),
]
print("== MAU + TUONG PHAN (WCAG: chu thuong >=4.5, chu lon >=3) ==")
for name, p, box in pairs:
    bg, fg, cr = fg_bg(p, box)
    flag = "OK " if cr >= 4.5 else ("lon" if cr >= 3 else "KEM")
    print(f"{flag} {cr:5.2f}  fg {hx(fg)} / bg {hx(bg)}  {name}")

# ---------------- 2) cỡ chữ (chiều cao nét) ----------------
print("\n== CO CHU: chieu cao net muc (px) ==")
glyph = [
    ("REF số lớn 167,8 (chữ số)", R1, (258, 618, 372, 672)),
    ("REF SP 215,0", R1, (382, 632, 452, 670)),
    ("REF đồng hồ 08 : 59", R1, (1140, 132, 1240, 170)),
    ("REF số KPI 193,5", R1, (244, 140, 300, 162)),
    ("REF nhãn thẻ 'Nhiệt độ hạt' (chữ hoa N)", R1, (252, 588, 262, 606)),
    ("REF nhãn tab dưới 'TỔNG QUAN' (chữ T)", R1, (74, 762, 84, 778)),
    ("REF header 'OTL Roaster' (O)", R1, (82, 16, 98, 40)),
    ("REF ô điều khiển gió 60,0", R1, (1080, 630, 1146, 672)),
    ("REF trục đồ thị '300'", R1, (244, 205, 272, 225)),
    ("V27 BT 0.0", V2, (798, 106, 836, 130)),
    ("V27 Roasting time 00:00", V2, (910, 226, 990, 254)),
    ("V27 số trống 60", V2, (868, 296, 908, 324)),
    ("V27 nhãn 'Bean temperature' (B)", V2, (798, 84, 810, 102)),
    ("V27 nhãn nút 'Setup' (S)", V2, (38, 516, 50, 534)),
    ("V27 MANUAL", V2, (30, 10, 140, 42)),
    ("V27 nhãn tham số man05 (C)", V5, (72, 134, 84, 152)),
    ("V27 số ô nhập man05 '15'", V5, (460, 178, 500, 208)),
    ("V27 trục '300.0'", V2, (18, 140, 56, 158)),
]
for name, p, box in glyph:
    bb = ink_bbox(p, box)
    if bb:
        # chữ số / chữ hoa Arial cao ~0.716 em → cỡ phông ước tính
        print(f"{bb[3]:3d}px cao  ~font {round(bb[3] / 0.716):3d}px   {name}")
    else:
        print("  -   ", name)

# ---------------- 3) icon: cỡ + độ dày nét + độ phủ mực ----------------
print("\n== ICON: bbox (w x h), net (px), do phu muc ==")
icons = [
    ("REF tab dưới: Tổng quan", R1, (36, 752, 70, 786)),
    ("REF tab dưới: Máy rang", R1, (194, 750, 230, 788)),
    ("REF tab dưới: Hồ sơ", R1, (344, 750, 382, 788)),
    ("REF tab dưới: Cảnh báo", R1, (494, 750, 532, 788)),
    ("REF tab dưới: Đèn", R1, (796, 752, 830, 786)),
    ("REF tab dưới: Thông số", R1, (958, 752, 990, 786)),
    ("REF tab con: Máy rang", R2, (46, 88, 84, 116)),
    ("REF tab con: Công thức", R2, (370, 84, 408, 118)),
    ("REF tab con: Cài đặt", R2, (586, 84, 622, 118)),
    ("REF thẻ KPI: Nạp liệu (phễu)", R1, (342, 98, 372, 128)),
    ("REF thẻ KPI: Thời gian rang", R1, (1222, 96, 1256, 130)),
    ("REF thẻ: nhiệt độ hạt", R1, (424, 580, 464, 616)),
    ("REF thẻ quy trình: Rang", R1, (24, 248, 76, 296)),
    ("REF header: bánh răng", R1, (234, 18, 278, 62)),
    ("REF sơ đồ: thẻ Gió", R2, (26, 192, 56, 216)),
    ("V27 nút dưới: Setup", V2, (40, 552, 84, 590)),
    ("V27 nút dưới: Ignition", V2, (142, 550, 182, 592)),
    ("V27 nút dưới: Charge", V2, (242, 552, 282, 588)),
    ("V27 nút dưới: Afterburner", V2, (440, 548, 484, 592)),
    ("V27 nút dưới: Cooling", V2, (740, 548, 784, 592)),
    ("V27 nút dưới: Loop.", V2, (840, 548, 884, 592)),
    ("V27 popup màn1: Loader", V1, (180, 400, 280, 495)),
    ("V27 popup màn1: Drum+Air", V1, (522, 404, 622, 494)),
    ("V27 popup màn1: Profile", V1, (612, 262, 676, 312)),
    ("V27 man05: Accounts", V5, (80, 512, 108, 544)),
]
for name, p, box in icons:
    bb = ink_bbox(p, box, thr=70)
    sw, fill = stroke(p, box, thr=70)
    if bb:
        print(f"{bb[2]:3d}x{bb[3]:<3d} net {sw}  phu {fill}   {name}")

# ---------------- 4) lưới: đường quét ----------------
print("\n== LUOI (doan mau doc duong quet) ==")
for name, p, kw in [
    ("REF tong-quan y=650 (hàng thẻ dưới)", R1, dict(y=650)),
    ("REF tong-quan y=140 (dải mốc)", R1, dict(y=140)),
    ("REF tong-quan x=300 (dọc)", R1, dict(x=300)),
    ("REF tong-quan y=769 (thanh dưới)", R1, dict(y=769)),
    ("V27 man02 y=300 (cột phải)", V2, dict(y=300)),
    ("V27 man02 y=540 (nút dưới)", V2, dict(y=540)),
    ("V27 man02 x=900 (dọc cột phải)", V2, dict(x=900)),
]:
    segs = scan(p, **kw)
    print(name, ":", " ".join(f"{s}+{l}{c}" for s, l, c in segs[:40]))

# ---------------- 5) ảnh phóng icon để soi bằng mắt ----------------
def sheet(items, fname, scale=4, cell=60):
    n = len(items)
    W = cell * scale
    out = Image.new("RGB", (W * n + 8 * (n + 1), W + 16), (255, 255, 255))
    for i, (_, p, box) in enumerate(items):
        c = img(p).crop(box)
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
        out.paste(c, (8 + i * (W + 8), 8))
    out.save(OUT + fname)

sheet([i for i in icons if i[0].startswith("REF")][:8], "icon_ref_a.png", scale=4, cell=52)
sheet([i for i in icons if i[0].startswith("REF")][8:], "icon_ref_b.png", scale=4, cell=52)
sheet([i for i in icons if i[0].startswith("V27")], "icon_v27.png", scale=3, cell=100)
print("\nsheet ok")
