"""Bộ khung + thành phần dùng chung cho các đợt UI OTL-30A (tách khỏi ui_g2.py để mỗi họ màn một file).

Mọi hàm nhận Kit `k`; chỉ đổi hình học / font / màu / chữ / ảnh — không đụng địa chỉ, macro, khoá.
"""
import ui_icons as I
from ui_kit import PAGE, CARD, LINE, RED, BLACK, WHITE, INK

COLS = (40, 344, 648)          # 3 cột trong thẻ 912 (lề 16)


class Icons:
    """Mỗi icon chỉ thêm vào kho ảnh MỘT lần dù dùng ở nhiều màn."""

    def __init__(self, k):
        self.k, self.c = k, {}

    def switch(self, bg=CARD):
        """(ảnh TẮT, ảnh BẬT) của công tắc gạt — State 0 = tắt, State 1 = bật như nguồn."""
        key = ("switch", bg)
        if key not in self.c:
            self.c[key] = (self.k.switch(False, bg), self.k.switch(True, bg))
        return self.c[key]

    def __call__(self, name, color=INK, bg=CARD, size=24, mirror=False, center=False):
        """size 24 mặc định = icon nút (khung 32x32, lề trái 8 để đứng cạnh chữ); center=True = giữa khung 32."""
        key = (name, color, bg, size, mirror, center)
        if key not in self.c:
            draw = getattr(I, "draw_" + name, None)
            canvas, at = ((32, 32), (8, 4)) if size == 24 else ((size, size), (0, 0))
            if center:
                canvas, at = (32, 32), ((32 - size) // 2, (32 - size) // 2)
            self.c[key] = self.k.icon(name, size=size, canvas=canvas, at=at, color=color, bg=bg,
                                      mirror=mirror, draw=draw)
        return self.c[key]


# ------------------------------------------------------------------ khung dùng chung
def header(k, sid, accent, title, sub, nav):
    """Đầu trang đen 960x72 + vạch đỏ + tiêu đề 24 + phụ đề 14; nút điều hướng 136x56 dồn phải.
    nav = [(idx, ảnh, en, vi[, rộng])] — en/vi None = giữ chữ nguồn. Chữ căn GIỮA (căn phải thì mực chạm mép,
    trái lề 8 px của kế hoạch); chữ VI dài thì cho nút rộng hơn thay vì thu chữ."""
    k.bg(sid, PAGE)
    hb = k.add_shape(sid, 0, 0, 960, 72, BLACK)
    k.box(sid, accent, 16, 16, 7, 40)
    k.shape(sid, accent, RED)
    widths = [(t[4] if len(t) > 4 else 136) for t in nav]
    x = 936 - sum(widths) - 10 * (len(nav) - 1)
    k.box(sid, title, 32, 10, x - 44, 32)
    k.font(sid, title, "title")
    k.box(sid, sub, 32, 44, x - 44, 20)
    k.font(sid, sub, "sub")
    for (idx, pic, en, vi, *_), w in zip(nav, widths):
        k.box(sid, idx, x, 8, w, 56)
        x += w + 10
        k.fill(sid, idx, CARD)
        k.font(sid, idx, "btn", FontAlign=34)
        k.set_icon(sid, idx, pic)
        if en is not None or vi is not None:
            k.text(sid, idx, en=en, vi=vi)
    return k.pid(sid, hb)


def card(k, sid, card_i, bar, ttl, y, h):
    """Thẻ 912 bo 8 viền LINE + vạch đỏ 4x24 + tiêu đề nhóm 18. bar=None -> thêm vạch trang trí mới."""
    k.box(sid, card_i, 24, y, 912, h)
    k.shape(sid, card_i, CARD, radius=8, border=LINE)
    if bar is None:
        k.add_shape(sid, 40, y + 14, 4, 24, RED)
    else:
        k.box(sid, bar, 40, y + 14, 4, 24)
        k.shape(sid, bar, RED)
    k.box(sid, ttl, 52, y + 12, 600, 28)
    k.font(sid, ttl, "group")
    return k.pid(sid, card_i)


def well(k, sid, x, y, w=200, h=56, idx=None):
    """Giếng trắng bo 6 viền LINE (nền ô nhập / nút trong thẻ). idx = dùng hình 10.2 có sẵn thay vì thêm mới."""
    if idx is None:
        idx = k.add_shape(sid, x, y, w, h, WHITE, radius=6, border=LINE)
    else:
        k.box(sid, idx, x, y, w, h)
        k.shape(sid, idx, WHITE, radius=6, border=LINE)
    return k.pid(sid, idx)


def label(k, sid, lbl, x, y, w=272):
    k.box(sid, lbl, x, y, w, 24)
    k.font(sid, lbl, "label")


def field_num(k, sid, lbl, inp, x, y, w=200):
    """Nhãn 16 + ô nhập số 28 trên giếng trắng; trả pid giếng (để xếp lớp xuống dưới)."""
    label(k, sid, lbl, x, y)
    k.box(sid, inp, x, y + 32, w, 56)
    k.font(sid, inp, "num")
    return well(k, sid, x, y + 32, w)


def field_toggle(k, sid, lbl, inp, x, y, pics):
    """Công tắc gạt: giữ giá trị + thứ tự State nguồn, thay mặt ảnh bằng bộ vẽ chung (tắt xám / bật đỏ)."""
    label(k, sid, lbl, x, y)
    k.box(sid, inp, x, y + 32, 88, 56)
    for st, pic in enumerate(pics):
        k.set_icon(sid, inp, pic, align=33, states=[st])


def field_button(k, sid, lbl, btn, x, y, pics, w=200, well_idx=None, transparent=True):
    """Nút chức năng trong thẻ: giếng trắng + nút trong suốt mang icon 24 giữa. pics = ảnh mỗi State."""
    if lbl is not None:
        label(k, sid, lbl, x, y)
    k.box(sid, btn, x, y + 32, w, 56)
    tp = __import__("dpa_writer").getk(k.el(sid, btn)[0], "Type")
    if transparent:
        k.op("set_prop", sid=str(sid), index=btn, props={"Style": 259 if tp == "12" else 3})
    e, sts = k.el(sid, btn)
    for st in range(len(sts)):
        k.font(sid, btn, "btn", state=st, FontAlign=34)
        k.set_icon(sid, btn, pics[min(st, len(pics) - 1)], align=34, states=[st])
    return well(k, sid, x, y + 32, w, idx=well_idx)


def finish(k, sid, bottom, wells, delete=()):
    """Xếp lớp (đầu trang, thẻ, giếng xuống dưới) rồi xoá phần tử RÁC theo nPartsID (xoá sau cùng vì xoá làm
    lệch chỉ số). Mỗi pid xoá được ghi vào DELETED -> file cho-xoa để ui_guard.py chấp nhận."""
    k.layer(sid, bottom + wells)
    W_ = __import__("dpa_writer")
    for pid in delete:
        pids = [W_.getk(e, "nPartsID") for e, _ in W_.elements_of(k.ini, str(sid))]
        k.op("delete_element", sid=str(sid), index=pids.index(str(pid)))
        DELETED.append("%s:%s" % (sid, pid))


DELETED = []


def copy_text(k, sid, src, x, y, w, h, key, en, vi, **over):
    """Thêm chữ trang trí bằng cách chép một chữ 10.6 có sẵn. KHÔNG đặt UseBMPText=1 và chỉ dùng cỡ đậm đã đo
    được (16/18/24/28): cỡ 22 đậm và chữ có UseBMPText=1 đều ra nét THƯỜNG trên runtime (đo 03/10/2026)."""
    i = k.op("copy_element", sid=str(sid), index=src, to_screen=str(sid), x=x, y=y)["to"]["index"]
    k.box(sid, i, x, y, w, h)
    k.font(sid, i, key, **over)
    k.text(sid, i, en=en, vi=vi)
    return i


def bar(k, sid, idx, fg=RED, bg=WHITE):
    """Thanh 3.1: phần đầy fg phẳng, rãnh bg phẳng (nguồn để rãnh đen #141414)."""
    k.fill(sid, idx, fg)
    k.op("set_state", sid=str(sid), index=idx, state=0,
         props={"BgFillType": 1, "BgFillColor": bg, "BgFillEndColor": bg, "BgFillStopColor0": bg,
                "BgFillStopColor1": bg})


# ------------------------------------------------------------------ đợt B — popup
def popup_button(k, sid, idx, x, y, w, face, fkey, pic, en=None, vi=None, h=56):
    """Nút mặt tô phẳng (Style 0), icon 24 trái, chữ 18 giữa; áp cho MỌI State (giữ giá trị State)."""
    k.box(sid, idx, x, y, w, h)
    k.op("set_prop", sid=str(sid), index=idx, props={"Style": 0})
    e, sts = k.el(sid, idx)
    for st in range(len(sts)):
        k.fill(sid, idx, face, state=st)
        k.font(sid, idx, fkey, state=st, FontAlign=34)
    if pic is None:
        k.no_picture(sid, idx)
    else:
        k.set_icon(sid, idx, pic)
    if en is not None or vi is not None:
        k.text(sid, idx, en=en, vi=vi)


def icon_button(k, sid, idx, x, y, w, h, pics, en=None, vi=None):
    """Nút chỉ icon trên giếng trắng viền LINE (nút trong suốt + icon nền trắng giữa). Trả pid giếng."""
    k.box(sid, idx, x, y, w, h)
    tp = __import__("dpa_writer").getk(k.el(sid, idx)[0], "Type")
    k.op("set_prop", sid=str(sid), index=idx, props={"Style": 259 if tp == "12" else 3})
    e, sts = k.el(sid, idx)
    for st in range(len(sts)):
        k.set_icon(sid, idx, pics[min(st, len(pics) - 1)], align=34, states=[st])
    if en is not None or vi is not None:
        k.text(sid, idx, en=en, vi=vi)
    return well(k, sid, x, y, w, h)


def text_button(k, sid, idx, x, y, w, h, color=INK, size=16, lock_right=False):
    """Nút chỉ chữ trên giếng trắng (bỏ ảnh nguồn). Trả pid giếng.
    lock_right=True cho nút CÓ khoá liên động: Delta vẽ dấu khoá gốc ở GIỮA nút, đè lên chữ căn giữa
    (đo 03/10/2026 ở nút Delete màn hồ sơ) -> nút thụt 8 px trong giếng, chữ căn trái, dấu khoá bên phải chữ."""
    if lock_right:
        k.box(sid, idx, x + 8, y, w - 16, h)
    else:
        k.box(sid, idx, x, y, w, h)
    k.op("set_prop", sid=str(sid), index=idx, props={"Style": 3})
    k.no_picture(sid, idx)
    k.font(sid, idx, "btn", FontSize0=size, FontSize1=size, FontColor=color, FontAlign=33 if lock_right else 34)
    return well(k, sid, x, y, w, h)


def cell(k, sid, idx, x, y, w, h, size=18, bold=0, color=INK, align=34):
    """Ô chữ/số trong bảng: đặt khung + font một lần."""
    k.box(sid, idx, x, y, w, h)
    k.font(sid, idx, "num", FontSize0=size, FontSize1=size, FontBold=bold, FontColor=color, FontAlign=align)


def popup_icon(k, sid, idx, x, y, pic):
    k.box(sid, idx, x, y, 32, 32)
    k.set_icon(sid, idx, pic, align=34)
