# Đo lại tương phản theo phân vị độ sáng (chống ánh màu ClearType) + mẫu điểm viền
from ui_measure import img, lum, contrast, hx, dist, REF, V27, R1, R2, R3, R5, V2
from collections import Counter

def fg_robust(p, box, pct=0.08):
    im = img(p).crop(box)
    px = list(im.getdata())
    bg = Counter(px).most_common(1)[0][0]
    ink = [q for q in px if dist(q, bg) > 60]
    if not ink:
        return bg, bg, 1.0, None
    dark_text = lum(bg) > 0.35
    ink.sort(key=lum, reverse=not dark_text)
    fg = ink[int(len(ink) * pct)]
    chroma = max(ink, key=lambda c: max(c) - min(c))
    return bg, fg, contrast(fg, bg), chroma

rows = [
    ("REF header dòng phụ đỏ", R1, (280, 42, 482, 62)),
    ("REF header ngày giờ", R1, (836, 42, 1000, 62)),
    ("REF số lớn 167,8", R1, (258, 622, 372, 670)),
    ("REF số KPI 193,5", R1, (244, 140, 372, 162)),
    ("REF SP 215,0 trong giếng", R1, (378, 632, 454, 670)),
    ("REF tab dưới tắt 'MÁY RANG'", R1, (230, 760, 300, 778)),
    ("REF tab dưới tắt 'HỒ SƠ'", R1, (390, 760, 440, 778)),
    ("REF 'KẾT THÚC MẺ'", R1, (1150, 760, 1240, 778)),
    ("REF 'ĐÈN'", R1, (850, 760, 885, 778)),
    ("REF bước 03 mờ", R1, (22, 330, 110, 352)),
    ("REF cài đặt dòng khoá", R3, (56, 594, 260, 612)),
    ("REF cảnh báo chữ trên dòng đỏ", R5, (326, 202, 520, 220)),
    ("REF sơ đồ mã M-002", R2, (60, 208, 104, 222)),
    ("REF sơ đồ tab con tắt", R2, (146, 120, 196, 138)),
    ("REF 'Bước ±5%'", R1, (800, 696, 870, 714)),
    ("REF 'Ror [°C/phút]:'", R1, (300, 694, 400, 714)),
    ("V27 đơn vị % xám", V2, (976, 300, 994, 320)),
    ("V27 ET đỏ", V2, (798, 154, 836, 178)),
    ("V27 burner hồng", V2, (870, 460, 900, 486)),
]
for name, p, box in rows:
    bg, fg, cr, ch = fg_robust(p, box)
    flag = "OK " if cr >= 4.5 else ("lon" if cr >= 3 else "KEM")
    extra = f"  (mau dam nhat {hx(ch)} -> {contrast(ch, bg):.2f})" if ch and max(ch) - min(ch) > 60 else ""
    print(f"{flag} {cr:5.2f} fg {hx(fg)} / bg {hx(bg)}  {name}{extra}")

print("\n-- diem vien / nen --")
for name, p, xy in [
    ("REF vien the trai (x=18,y=650)", R1, (18, 650)), ("REF the trai trong (x=25)", R1, (25, 650)),
    ("REF vien the chinh x=238", R1, (238, 650)), ("REF vien the chinh x=239", R1, (239, 650)),
    ("REF khung lon x=229", R1, (229, 650)), ("REF khung lon x=230", R1, (230, 650)),
    ("REF nen trang (5,400)", R1, (5, 400)), ("REF nen khung lon (234,400)", R1, (234, 400)),
    ("REF vien nut tab dưới x=184", R1, (184, 769)), ("REF vien nut active x=32", R1, (32, 769)),
    ("REF vien KET THUC x=1111", R1, (1111, 769)), ("REF nen KET THUC", R1, (1130, 760)),
    ("REF vien DEN x=784", R1, (784, 769)), ("REF nen DEN", R1, (800, 760)),
    ("REF thanh duoi nen", R1, (700, 769)), ("REF header nen", R1, (600, 12)),
    ("REF vong DUNG ngoai", R1, (50, 640)), ("REF vong DUNG trong", R1, (65, 640)),
    ("REF nut DUNG mat", R1, (115, 680)), ("REF vuong DUNG do", R1, (115, 622)),
    ("REF gieng 20,0", R1, (800, 640)), ("REF nut +", R1, (900, 640)), ("REF vien nut +", R1, (891, 656)),
    ("REF luoi do thi", R1, (500, 300)), ("REF nen do thi", R1, (520, 290)),
    ("REF segment % chon", R2, (0, 0)),
    ("V27 nen trang", V2, (5, 300)), ("V27 the", V2, (900, 230)), ("V27 nut", V2, (60, 540)),
    ("V27 vien the x=792", V2, (792, 300)), ("V27 vien nut x=16", V2, (16, 540)),
    ("V27 do thi tren", V2, (300, 90)), ("V27 do thi duoi", V2, (300, 460)),
]:
    print(f"{hx(img(p).getpixel(xy))}  {name}")
