# -*- coding: utf-8 -*-
"""Z27 (10/10/2026) — BỘ ICON DOCK kiểu KHỐI ĐẶC khoét rỗng (pictogram công nghiệp, ISO 7000 / biển máy) theo chất OTL.
Chủ máy: Z23 (ghép SVG gốc) "không hề hài hoà"; Z24 (vẽ lại kiểu nét mảnh) "các icon chưa đạt, sửa lại cho ÍT NÉT HƠN và có
CHẤT RIÊNG hơn".
Soát ui-ux-pro-max: Flat Design (không bóng / gradient), icon-style-consistent, filled-vs-outline discipline (cả bộ khối đặc;
riêng lửa Lệnh gas RỖNG khi chưa cháy -> ĐẶC khi có lửa = trạng thái), consistent sizing, đọc rõ ở 20 px.
Chất riêng: mỗi icon 1–2 khối đặc + khoét âm bản, góc bo cùng bán kính kiểu logo OTL (ô vuông bo), mô-típ máy rang của bộ icon
gốc OTL: phễu nạp + cửa, thanh + lòng cửa xả trống, khay + tay gạt, quạt 3 cánh, trục + moay-ơ + cánh đảo, buồng đốt khói có
ống khói, ngọn lửa, thẻ hồ sơ khoét ĐƯỜNG CONG RANG, bánh răng, tam giác cảnh báo.
Vẽ bằng mặt nạ (L) ở lưới 24 × k (k = cỡ × 4 / 24): khối = 255, khoét = 0; rồi tô một màu."""
import io
import math

import fitz
from PIL import Image, ImageDraw

LUA = ('M12 22c-4.2 0-7.2-3-7.2-6.9 0-3.3 2.1-5.5 3.8-7.4.5 1.7 1.4 2.8 2.7 3.3C11.4 7.6 12.9 4.4 15.6 2c.3 3.2 1.7 5.2 3.1 7.2 1.1'
       ' 1.5 1.7 3.1 1.7 5 0 4.6-3.6 7.8-8.4 7.8z')


def _svg_mat(d_path, n):
    """Mặt nạ L n × n của một path SVG (lưới 24) tô đặc."""
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="#fff" d="%s"/></svg>' % d_path
    doc = fitz.open(stream=svg.encode('utf-8'), filetype='svg')
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(n / 24.0, n / 24.0), alpha=True)
    im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA').getchannel('A')
    doc.close()
    return im if im.size == (n, n) else im.resize((n, n), Image.LANCZOS)


class _Ve:
    def __init__(self, n):
        self.n, self.k = n, n / 24.0
        self.m = Image.new('L', (n, n), 0)
        self.d = ImageDraw.Draw(self.m)

    def p(self, *xy):
        return [v * self.k for v in xy]

    def rr(self, x0, y0, x1, y1, r, v=255):
        self.d.rounded_rectangle(self.p(x0, y0, x1, y1), radius=r * self.k, fill=v)

    def o(self, cx, cy, r, v=255):
        self.d.ellipse(self.p(cx - r, cy - r, cx + r, cy + r), fill=v)

    def da(self, pts, v=255):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=v)

    def net(self, x0, y0, x1, y1, w, v=255):
        """Đoạn thẳng dày w, đầu tròn."""
        self.d.line(self.p(x0, y0, x1, y1), fill=v, width=max(1, int(round(w * self.k))))
        self.o(x0, y0, w / 2.0, v)
        self.o(x1, y1, w / 2.0, v)

    def elip(self, cx, cy, rx, ry, goc, v=255):
        a = math.radians(goc)
        pts = [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
                cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
               for t in [2 * math.pi * i / 64 for i in range(64)]]
        self.da(pts, v)

    def cung(self, cx, cy, r, a0, a1, w, v=255):
        """Cung tròn dày w (góc độ, chiều kim đồng hồ từ a0 tới a1), đầu tròn."""
        import math as _m
        self.d.arc(self.p(cx - r, cy - r, cx + r, cy + r), a0, a1, fill=v, width=max(1, int(round(w * self.k))))
        for a in (a0, a1):
            t = _m.radians(a)
            self.o(cx + (r - w / 2.0) * _m.cos(t), cy + (r - w / 2.0) * _m.sin(t), w / 2.0, v)

    def path(self, d_path, v=255):
        mk = _svg_mat(d_path, self.n)
        if v:
            self.m.paste(255, (0, 0), mk)
        else:
            self.m.paste(0, (0, 0), mk)


def _cai_dat(V):
    for i in range(6):                                         # 6 răng
        a = math.radians(30 + 60 * i)
        cx, cy = 12 + 8.2 * math.cos(a), 12 + 8.2 * math.sin(a)
        pts = []
        for dx, dy in ((-1.9, -1.8), (1.9, -1.8), (1.9, 1.8), (-1.9, 1.8)):
            pts.append((cx + dx * math.cos(a + math.pi / 2) - dy * math.cos(a), cy + dx * math.sin(a + math.pi / 2) - dy * math.sin(a)))
        V.da(pts)
    V.o(12, 12, 7.4)
    V.o(12, 12, 3.1, 0)


def _ho_so(V):
    """Hồ sơ rang = HẠT CÀ PHÊ đặc khoét rãnh (dấu hiệu riêng máy rang; bản thẻ + đường cong nhìn như ô tick)."""
    V.elip(12, 12, 6.6, 9.6, 35)
    pts = [(14.8, 4.6), (13.2, 7.0), (12.0, 9.6), (12.0, 12.4), (11.6, 15.0), (10.2, 17.6), (8.4, 19.6)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        V.net(x0, y0, x1, y1, 1.9, 0)


def _canh_bao(V):
    V.path('M10.2 3.4 1.9 18.2A2 2 0 0 0 3.6 21.2h16.8a2 2 0 0 0 1.7-3L13.8 3.4a2 2 0 0 0-3.6 0z')
    V.net(12, 9, 12, 13.6, 2.4, 0)
    V.o(12, 17.2, 1.4, 0)


def _lua(V, dac=False):
    V.path(LUA)
    if not dac:                                                # chưa cháy: lửa RỖNG (khoét lòng, chừa viền 2,3)
        V.path(LUA.replace('M12 22', 'M12 22'), 255)
        inner = Image.new('L', (V.n, V.n), 0)
        mk = _svg_mat(LUA, V.n)
        # co lòng: thu nhỏ mặt nạ quanh tâm rồi khoét
        s = 0.62
        nho = mk.resize((int(V.n * s), int(V.n * s)), Image.LANCZOS)
        inner.paste(nho, (int(V.n * (1 - s) / 2), int(V.n * (1 - s) / 2 + V.n * 0.08)))
        V.m.paste(0, (0, 0), inner)


def _nap(V):
    V.da([(2.5, 4), (21.5, 4), (14, 12.6), (14, 15), (10, 15), (10, 12.6)])
    V.rr(7.5, 16.8, 16.5, 20.5, 1.8)


def _xa_trong(V):
    """Cửa xả trống: thanh có HAI TAI (như icon DROP gốc OTL) + lòng cửa."""
    V.rr(1.5, 3.5, 5.5, 8.4, 1.2)
    V.rr(18.5, 3.5, 22.5, 8.4, 1.2)
    V.rr(4.5, 5.2, 19.5, 7.6, 1.1)
    V.path('M5.5 9.6h13c0 5.5-2.9 9.9-6.5 9.9S5.5 15.1 5.5 9.6z')


def _khay(V):
    """Khay làm nguội: khay hình thang đặc + tay gạt xả (bỏ khe lưới — ít nét hơn)."""
    V.da([(1.5, 8), (17.5, 8), (15.6, 15.5), (3.4, 15.5)])
    V.net(16.6, 11.6, 21.6, 18.4, 2.8)


def _quat(V):
    for g in (0, 120, 240):
        a = math.radians(g - 90)
        V.elip(12 + 5.3 * math.cos(a), 12 + 5.3 * math.sin(a), 3.4, 5.6, g + 35)
    V.o(12, 12, 2.6)
    V.o(12, 12, 1.0, 0)


def _dao(V):
    """Tay đảo: trục ngang + thanh cánh CHÉO xuyên moay-ơ (gợi nét chéo của logo OTL)."""
    V.net(2.2, 12, 21.8, 12, 2.6)
    V.net(6.0, 18.4, 18.0, 5.6, 3.2)
    V.o(12, 12, 3.4)
    V.o(12, 12, 1.2, 0)


def _dot_khoi(V):
    V.rr(14, 1.5, 19.5, 8, 1.2)                               # ống khói góc phải (bản giữa trông như cái lọ)
    V.rr(3.5, 6.5, 20.5, 22, 4)
    V.path('M12 20.2c-2.3 0-4-1.6-4-3.8 0-1.8 1.2-3 2.1-4.1.3.9.8 1.5 1.5 1.8.3-1.7 1.1-3.5 2.6-4.8.2 1.8.9 2.9 1.7 4 .6.8.9 1.7.9 2.8 '
           '0 2.5-2 4.1-4.8 4.1z', 0)


def _nhiet(V):
    """Nhiệt kế (thanh mức 'Độ nóng' màn thợ): thân + bầu đặc, khoét ống."""
    V.rr(9.4, 2.2, 14.6, 16, 2.6)
    V.o(12, 17.6, 4.8)
    V.rr(11.2, 5, 12.8, 13.5, 0.8, 0)


def _gio(V):
    """Gió: ba thanh dày, thanh trên và dưới cuộn móc (bản 3 thanh trơn trông như icon căn lề chữ)."""
    V.net(2.6, 8.2, 14.6, 8.2, 2.6)
    V.cung(14.6, 5.3, 2.9, 210, 90, 2.6)
    V.net(2.6, 12.2, 19.6, 12.2, 2.6)
    V.net(2.6, 16.2, 12.4, 16.2, 2.6)
    V.cung(12.4, 19.1, 2.9, 270, 150, 2.6)


def _trong(V):
    """Trống quay: vành đặc có khe + mũi tên chiều quay."""
    V.o(12, 12, 9.2)
    V.o(12, 12, 5.0, 0)
    V.da([(12, 12), (24, 0.5), (24, 7.5)], 0)
    V.da([(17.6, 2.4), (22.6, 6.8), (16.2, 8.6)])


def _nguoi(V):
    """Người dùng: đầu tròn + vai bo."""
    V.o(12, 7.6, 4.6)
    V.path('M3.5 21.5c0-4.9 3.8-8.2 8.5-8.2s8.5 3.3 8.5 8.2z')


def _khoa(V, mo=False):
    """Ổ khoá: thân bo đặc khoét lỗ khoá + quai dày (mở: quai lệch lên trái)."""
    V.rr(4, 10.5, 20, 21.5, 2.6)
    if mo:
        V.cung(8.6, 7.4, 4.6, 180, 360, 2.6)
        V.net(4.0 + 1.3, 7.4, 4.0 + 1.3, 9.0, 2.6)
    else:
        V.cung(12, 9.0, 5.4, 180, 360, 2.6)
        V.net(6.6 + 1.3, 9.0, 6.6 + 1.3, 11.0, 2.6)
        V.net(17.4 - 1.3, 9.0, 17.4 - 1.3, 11.0, 2.6)
    V.o(12, 15.2, 1.7, 0)
    V.net(12, 15.6, 12, 18.2, 1.6, 0)


def _tham_so(V):
    """Thông số: ba thanh trượt (thanh dày + núm đặc ở vị trí khác nhau)."""
    for y, x in ((5.5, 15.5), (12, 8.5), (18.5, 13.5)):
        V.net(3, y, 21, y, 2.2)
        V.o(x, y, 3.2)


def _cong(V):
    V.net(12, 4.5, 12, 19.5, 3.0)
    V.net(4.5, 12, 19.5, 12, 3.0)


def _tru(V):
    V.net(4.5, 12, 19.5, 12, 3.0)


def _chay(V):
    V.path('M7 4.2v15.6c0 .9 1 1.4 1.7.9l11-7.8c.6-.4.6-1.4 0-1.8l-11-7.8C8 2.8 7 3.3 7 4.2z')


def _dung(V):
    V.rr(5, 5, 19, 19, 2.4)


def _hut_lieu(V):
    """Z41 hút liệu (loader): MŨI TÊN LÊN đặc đi vào PHỄU chứa phía trên — hạt được hút từ dưới lên phễu."""
    V.da([(2.5, 2.5), (21.5, 2.5), (15.2, 9.6), (8.8, 9.6)])       # phễu (hình thang ngược)
    V.da([(12, 10.4), (18.2, 16.6), (5.8, 16.6)])                   # đầu mũi tên
    V.rr(10.1, 15.6, 13.9, 21.8, 1.2)                               # thân mũi tên


def _tach_da(V):
    """Z41 tách đá (destoner): VIÊN ĐÁ góc cạnh nằm dưới máng nghiêng, HẠT CÀ PHÊ (elip khoét rãnh như icon Hồ sơ) đi lên trên
    máng — hai khối khác hẳn dáng nhau nên không lẫn với dấu '%'."""
    V.net(2.8, 15.2, 21.2, 9.4, 2.8)                                # máng nghiêng
    V.elip(15.6, 4.9, 4.6, 3.0, -18)                                # hạt cà phê phía trên
    V.net(11.9, 6.0, 19.3, 3.8, 1.3, 0)                             # rãnh hạt
    V.da([(4.2, 18.6), (8.6, 16.8), (12.4, 18.8), (11.6, 22.2), (5.4, 22.4)])   # viên đá


def _dong(V):
    """Dấu × đóng: hai nét chéo dày, đầu tròn."""
    V.net(6, 6, 18, 18, 3.2)
    V.net(18, 6, 6, 18, 3.2)


VE = {'nguoi': _nguoi, 'hut-lieu': _hut_lieu, 'tach-da': _tach_da, 'dong': _dong,
      'khoa-mo': lambda V: _khoa(V, True), 'khoa-dong': _khoa, 'tham-so': _tham_so, 'cong': _cong, 'tru': _tru,
      'chay': _chay, 'dung': _dung, 'nhiet': _nhiet, 'gio': _gio, 'trong': _trong, 'cai-dat': _cai_dat, 'ho-so': _ho_so, 'canh-bao': _canh_bao, 'lua': _lua, 'lua-dac': lambda V: _lua(V, True),
      'nap-lieu': _nap, 'mo-cua-trong': _xa_trong, 'xa-khay': _khay, 'quat-lam-nguoi': _quat, 'tay-dao': _dao,
      'buong-dot-khoi': _dot_khoi}


def anh(ten, mau_hex, co, S=4):
    """Ảnh RGBA (co·S)² của icon: khối đặc một màu, khoét trong suốt."""
    n = co * S
    V = _Ve(n)
    VE[ten](V)
    im = Image.new('RGBA', (n, n), mau_hex)
    im.putalpha(V.m)
    return im
