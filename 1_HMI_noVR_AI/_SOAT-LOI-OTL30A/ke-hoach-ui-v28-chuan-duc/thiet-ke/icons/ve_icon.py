# -*- coding: utf-8 -*-
"""AP1 buoc 3 - bo icon v28: mot ho net (luoi 24, net 2 px, dau tron - R-ICO-01).
   Nguon: Lucide (52 icon co san o mcp-dpa/assets/lucide) + icon tu ve cung luoi, cung net (thu muc svg/).
   Ra: icons/<ten>_<co>_<mau>.png VE SAN DUNG CO (T-SVG: kho anh khong chua vector, cam keo gian len - DNTD-02),
       icons/danh-muc.csv, icons/to-tong-hop.png.
   python ve_icon.py"""
import csv, io, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz                                   # pymupdf: doi SVG -> anh
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LUCIDE = 'F:/Project/112_Quanly/mcp-dpa/assets/lucide'
SVG = os.path.join(HERE, 'svg')
CO = [24, 28, 40]                              # the / dieu huong + dock / o thiet bi (R-ICO-01)
MAU = {'muc': '#1B1F24', 'trang': '#FFFFFF'}

DAU = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
# Icon tu ve (thiet bi may rang + vai icon Lucide chua co trong thu muc cuc bo). Cung luoi 24, net 2, dau tron.
TU_VE = {
    'lua': '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    'nap-lieu': '<path d="M4 3h16l-5 6H9z"/><path d="M12 9v8"/><path d="m8.5 14 3.5 3.5 3.5-3.5"/><path d="M5 21h14"/>',
    'mo-cua-trong': '<rect x="2" y="4" width="12" height="10" rx="3"/><path d="M14 6.5l5 2.5"/><path d="M18 12v9"/><path d="m14.5 17.5 3.5 3.5 3.5-3.5"/>',
    'xa-khay': '<path d="M3 5h18v3a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M12 12v9"/><path d="m8.5 17.5 3.5 3.5 3.5-3.5"/>',
    'tay-dao': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="1.5"/><path d="M10.7 11.2 6 8.3"/><path d="m13.3 12.8 4.7 2.9"/><path d="M5 10.2 7 6.4"/><path d="m17 17.6 2-3.8"/>',
    'buong-dot-khoi': '<path d="M5 9h14v12H5z"/><path d="M10 9V3h4v6"/><path d="M12 12.5c1.4 1.3 2.6 2.3 2.6 4a2.6 2.6 0 0 1-5.2 0c0-.8.3-1.4.8-1.9.2.8.8 1.2.8 1.2 0-1.2.3-2.3 1-3.3z"/>',
    'trong': '<circle cx="12" cy="12" r="4.5"/><path d="M20.5 9A9 9 0 0 0 5 6.2"/><path d="M5 2.5v3.7h3.7"/><path d="M3.5 15A9 9 0 0 0 19 17.8"/><path d="M19 21.5v-3.7h-3.7"/>',
    'hut-lieu': '<path d="M4 3h16l-5 6H9z"/><path d="M12 21v-8"/><path d="m8.5 16.5 3.5-3.5 3.5 3.5"/>',
    'tach-da': '<path d="M12 3v5"/><path d="m12 8-5 3"/><path d="m12 8 5 3"/><circle cx="4.5" cy="18.5" r="1.5"/><circle cx="8.5" cy="19" r="1.5"/><circle cx="6.5" cy="15" r="1.5"/><path d="m14 20 1.5-4.5 4-1 2 2.5-1 3z"/>',
    'canh-bao': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    'lam-moi': '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    'cong': '<path d="M5 12h14"/><path d="M12 5v14"/>',
    'tru': '<path d="M5 12h14"/>',
}
# (ten trong bo v28, nguon Lucide hoac None neu tu ve, vai tro, dung o dau)
DANH_MUC = [
    ('lua', None, 'Lệnh gas · có lửa', 'dock mọi màn chính; ô gas ± màn 2'),
    ('nap-lieu', None, 'Nạp liệu', 'dock'),
    ('mo-cua-trong', None, 'Mở cửa trống (Drop)', 'dock'),
    ('xa-khay', None, 'Mở cửa xả khay (Escape)', 'dock'),
    ('quat-lam-nguoi', 'fan', 'Quạt làm nguội', 'dock'),
    ('tay-dao', None, 'Tay đảo (Mixer)', 'dock'),
    ('buong-dot-khoi', None, 'Buồng đốt khói', 'dock'),
    ('trong', None, 'Trống rang', 'ô trống ± màn 2; màn 1'),
    ('gio', 'wind', 'Gió / áp hút', 'ô gió ± màn 2'),
    ('hut-lieu', None, 'Hút liệu (Loader)', 'màn 1'),
    ('tach-da', None, 'Tách đá (Destoner)', 'màn 1'),
    ('can', 'scale', 'Cân', 'màn 1, màn 30'),
    ('cai-dat', 'settings', 'Điều hướng: Cài đặt', 'thanh dưới; màn 5, 9, 24, 25, 30'),
    ('ho-so', 'list-checks', 'Điều hướng: Hồ sơ', 'thanh dưới; màn 6, 12, 13'),
    ('canh-bao', None, 'Điều hướng: Cảnh báo · huy hiệu cảnh báo · hộp báo', 'thanh dưới; dải trạng thái; màn 10, 23; popup'),
    ('ve-van-hanh', 'chevron-left', 'Về màn vận hành', 'hàng tiêu đề các màn phụ'),
    ('trang-truoc', 'chevron-left', 'Trang trước', 'màn 5, 6, 12, 13, 24, 25'),
    ('trang-sau', 'chevron-right', 'Trang sau', 'màn 5, 6, 12, 13, 24, 25'),
    ('nha', 'house', 'Màn 1', 'màn 2 (về màn chọn)'),
    ('khoa', 'lock', 'Cần quyền dịch vụ', 'ô bị khoá vì quyền; màn 15'),
    ('nguoi-dung', 'user-round', 'Người đăng nhập', 'dải trạng thái; màn 15'),
    ('dong-ho', 'clock', 'Thời gian', 'màn 5 (thời gian mở cửa)'),
    ('hen-gio', 'timer', 'Đếm ngược', 'màn 14, màn 20'),
    ('con-tro', 'target', 'Giá trị tại con trỏ đồ thị', 'thẻ con trỏ màn 2'),
    ('do-thi', 'chart-spline', 'So sánh mẻ rang', 'màn 6 → màn 19'),
    ('xoa', 'trash-2', 'Xoá hồ sơ', 'màn 6, 12, 13; hộp xác nhận màn 8, 11'),
    ('lam-moi', None, 'Làm mới danh sách', 'màn 6, 12, 13'),
    ('sua', 'square-pen', 'Ô nhập sửa được', 'nhãn ô nhập'),
    ('dong-y', 'check', 'Đồng ý · hợp lệ', 'hộp xác nhận; đèn hồ sơ hợp lệ'),
    ('huy', 'x', 'Huỷ · đóng', 'hộp xác nhận; popup'),
    ('thong-tin', 'info', 'Chú thích', 'màn cài đặt'),
    ('nguon', 'power', 'Bắt đầu · dừng làm nóng lồng', 'màn 14'),
    ('ap-ke', 'gauge', 'Áp hút / PID gió', 'màn 9, 20, 25'),
    ('cong', None, 'Tăng', 'bộ ±'),
    ('tru', None, 'Giảm', 'bộ ±'),
]


def svg_cua(ten, lucide):
    if lucide:
        return open('%s/%s.svg' % (LUCIDE, lucide), encoding='utf-8').read()
    return DAU + TU_VE[ten] + '</svg>'


def ve(svg, co, mau):
    s = re.sub(r'stroke="currentColor"', 'stroke="%s"' % mau, svg)
    if 'stroke="%s"' % mau not in s:
        s = re.sub(r'stroke="[^"]*"', 'stroke="%s"' % mau, s, count=1)
    # net that 2 px o MOI co (R-ICO-01): luoi 24 phong len co/24 lan nen net trong luoi = 2 x 24 / co
    s = re.sub(r'stroke-width="[^"]*"', 'stroke-width="%.4f"' % (2.0 * 24 / co), s)
    doc = fitz.open(stream=s.encode('utf-8'), filetype='svg')
    page = doc[0]
    z = co / max(page.rect.width, page.rect.height)
    pix = page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=True)
    im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA')
    doc.close()
    if im.size != (co, co):
        im = im.resize((co, co), Image.LANCZOS)
    return im


def main():
    os.makedirs(SVG, exist_ok=True)
    for ten, noi_dung in TU_VE.items():
        open(os.path.join(SVG, ten + '.svg'), 'w', encoding='utf-8').write(DAU + noi_dung + '</svg>\n')
    hang, anh = [], {}
    for ten, lucide, vai_tro, dung in DANH_MUC:
        svg = svg_cua(ten, lucide)
        for co in CO:
            for tm, hx in MAU.items():
                im = ve(svg, co, hx)
                im.save(os.path.join(HERE, '%s_%d_%s.png' % (ten, co, tm)))
                anh[(ten, co, tm)] = im
        hang.append({'ten': ten, 'nguon': 'Lucide: ' + lucide if lucide else 'tự vẽ (svg/%s.svg)' % ten, 'vai_tro': vai_tro, 'dung_o': dung, 'co_px': '24, 28, 40', 'mau': 'mực #1B1F24, trắng'})
    with open(os.path.join(HERE, 'danh-muc.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(hang[0].keys()))
        w.writeheader()
        w.writerows(hang)
    # to tong hop: moi o 150 x 96; icon 40 muc tren the trang + icon 28 trang tren nen xanh la + ten
    cot = 7
    dong = (len(DANH_MUC) + cot - 1) // cot
    W, H = cot * 146 + 8, dong * 100 + 8
    to = Image.new('RGB', (W, H), '#DADDE1')
    d = ImageDraw.Draw(to)
    fnt = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)
    for i, (ten, lucide, vai_tro, dung) in enumerate(DANH_MUC):
        x, y = 8 + (i % cot) * 146, 8 + (i // cot) * 100
        d.rounded_rectangle((x, y, x + 138, y + 92), 8, fill='#FFFFFF', outline='#B9BEC4')
        to.paste(anh[(ten, 40, 'muc')], (x + 10, y + 8), anh[(ten, 40, 'muc')])
        d.rounded_rectangle((x + 60, y + 10, x + 96, y + 46), 6, fill='#2E7D32')
        to.paste(anh[(ten, 28, 'trang')], (x + 64, y + 14), anh[(ten, 28, 'trang')])
        to.paste(anh[(ten, 24, 'muc')], (x + 106, y + 16), anh[(ten, 24, 'muc')])
        d.text((x + 8, y + 56), ten, fill='#1B1F24', font=fnt)
        d.text((x + 8, y + 73), 'Lucide' if lucide else 'tự vẽ', fill='#6B7178', font=fnt)
    to.save(os.path.join(HERE, 'to-tong-hop.png'))
    print('OK %d icon x %d co x %d mau = %d file PNG; tu ve %d; Lucide %d' % (len(DANH_MUC), len(CO), len(MAU), len(DANH_MUC) * len(CO) * len(MAU), sum(1 for x in DANH_MUC if not x[1]), sum(1 for x in DANH_MUC if x[1])))


if __name__ == '__main__':
    main()
