# -*- coding: utf-8 -*-
"""Z57 (14/10/2026) — thẻ số tại con trỏ đồ thị màn 2 thành HAI DÒNG: trên 'Tại mm:ss' (giờ rang tại con trỏ, Z56), dưới
BT · ET · RoR như cũ. Chủ máy chọn (14/10): "Thẻ 2 dòng", rồi "Hạ nút Bắt đầu + Chế độ".

Thẻ cũ 26 px (482..508); 2 dòng chữ cỡ 16 (Noto Sans, luật >= 16) cần ~42 px. Nền thanh dưới bắt đầu y 512 nên lấy chỗ phía trên:
  · nút Chế độ (732..844) + Bắt đầu mẻ (858..1016): 406..476 -> 400..466 (lên 6, thấp 4; khe với hàng Trống ± 14 -> 8 px).
    Bên trong nút: chữ trên lên 6, icon 24 px lên 8, chữ dưới lên 10 (3 hàng 67 px gói trong 66 px — giữ icon 24, không vẽ lại ảnh).
  · thẻ: 482..508 -> 468..510; icon con trỏ đứng giữa hai dòng bên trái; dòng 1 = 'Tại' + mm ':' ss ($1125 / $1126, số 0 đầu);
    dòng 2 = BT · ET · RoR giữ nguyên toạ độ ngang.
Chạy CUỐI ui_zoom.lam (sau Z46 chữ trên nút Start, Z50 câu chữ) — các bước đó đặt chữ trong nút theo toạ độ cũ.
Phần tử bảng Phụ trợ nằm đè vùng này (VisibleVar $463.x / $811.x / $963.x) KHÔNG dời: chỉ hiện khi bảng mở, có lớp nền riêng."""
import math

import ui_kit_v28 as K
from ui_kit_v28 import W

SID = '2'
NUT = ((732, 406, 844, 476), (858, 406, 1016, 476))
THE = (732, 482, 1016, 508)
LEN, THU = 6, 4                     # nút: dịch lên / thấp đi
THE_MOI = (732, 468, 1016, 510)
DONG1, DONG2 = (469, 489), (489, 509)
BO_QUA = ('$463', '$811', '$963')   # phần tử bảng Phụ trợ


def _hop(e):
    try:
        x, y, w, h = (int(float(W.getk(e, k))) for k in ('X', 'Y', 'Width', 'Height'))
    except (ValueError, TypeError):
        return None
    return x, y, x + w, y + h


def _trong(b, h):
    return h[0] <= b[0] and b[2] <= h[2] and h[1] <= b[1] and b[3] <= h[3]


def dung(kit):
    kit.flush()
    ds = [(i, bytes(e)) for i, (e, _) in enumerate(W.elements_of(kit.ini, SID))]
    dem = {'nut': 0, 'trong_nut': 0, 'the': 0}
    if any(_hop(e) == (732, 400, 844, 466) for _, e in ds):
        return 'da lam'
    for i, e in ds:
        b = _hop(e)
        if b is None or (W.getk(e, 'VisibleVar') or '').startswith(BO_QUA):
            continue
        nut = [n for n in NUT if _trong(b, n)]
        if nut:
            if b == nut[0]:
                kit.hop(SID, i, (b[0], b[1] - LEN, b[2], b[3] - LEN - THU)); dem['nut'] += 1
            else:
                d = LEN if b[1] < 426 else (LEN + 2 if b[1] < 440 else LEN + THU)
                kit.hop(SID, i, (b[0], b[1] - d, b[2], b[3] - d)); dem['trong_nut'] += 1
            continue
        if not _trong(b, THE):
            continue
        dem['the'] += 1
        if b[2] - b[0] <= 2:                              # cặp Gas thu 1 px (Z11) — để yên
            continue
        if b == THE:
            kit.hop(SID, i, THE_MOI)
        elif b[0] == THE[0] + 1 and b[2] == THE[2] - 1:  # viền trong 1 px
            kit.hop(SID, i, (THE_MOI[0] + 1, THE_MOI[1] + 1, THE_MOI[2] - 1, THE_MOI[3] - 1))
        elif b[2] - b[0] > 200:                           # lớp phủ chế độ Tự động (nền + chữ 'Auto: máy điều khiển…')
            kit.hop(SID, i, (b[0], THE_MOI[1] + 2, b[2], THE_MOI[3] - 2))
        elif b[2] - b[0] == 24 and b[3] - b[1] == 24:     # icon con trỏ: giữa hai dòng
            g = (THE_MOI[1] + THE_MOI[3]) // 2
            kit.hop(SID, i, (b[0], g - 12, b[2], g + 12))
        else:                                             # nhãn / số BT · ET · RoR -> dòng 2
            kit.hop(SID, i, (b[0], DONG2[0], b[2], DONG2[1]))
    dem['dong1'] = _dong_gio(kit)
    return dem


def _dong_gio(kit):
    """Dòng 1: 'Tại' (thường) + mm ':' ss (đậm), bắt đầu cùng cột nhãn BT (sau icon)."""
    rong = lambda s, d: int(math.ceil(K.rong_chu(s, 16, d, d, 'chay', True)))  # noqa: E731
    x = THE_MOI[0] + 6 + 24 + 6
    y0, y1 = DONG1
    wt, wmm, wc = rong('Tại', 0), rong('00', 1), rong(':', 1)
    tai = kit.them_den(SID, '$816.0', chu0=('At', 'Tại'), chu1=('At', 'Tại'))
    kit.hop(SID, tai, (x, y0, x + wt + 2, y1))
    x += wt + 6
    mm = kit.them_so(SID, (x, y0, x + wmm + 2, y1), '$1125', vai='nhan-dam', can='r', so_nguyen=2, so_le=0)
    x += wmm + 2
    hc = kit.them_den(SID, '$816.0', chu0=(':', ':'), chu1=(':', ':'))
    kit.hop(SID, hc, (x, y0, x + wc + 1, y1))
    x += wc + 1
    ss = kit.them_so(SID, (x, y0, x + wmm + 2, y1), '$1126', vai='nhan-dam', can='l', so_nguyen=2, so_le=0)
    for i_ in (mm, ss):
        kit.op('set_prop', sid=SID, index=i_, props={'LeadingZero': 1})
    for i_, vai, can in ((tai, 'nhan', 'l'), (hc, 'nhan-dam', 'c')):
        for st in range(len(kit.el(SID, i_)[1])):
            kit.chu_kieu(SID, i_, vai, 'ink', can, state=st)
    return x + wmm + 2 - THE_MOI[0]


def lop_phu_len_tren(kit):
    """Z62 (14/10/2026, chủ máy gửi ảnh: chế độ Tự động chữ 'At 00:00' ĐÈ lên 'Auto: machine sets gas, air, drum').
    Ở chế độ Tự động thẻ con trỏ bị lớp phủ (nền 10.2 + chữ 10.6, VisibleVar $926.0) che kín; dòng 'Tại mm:ss' (Z57) thêm SAU nên vẽ
    TRÊN lớp phủ. Đưa hai phần tử lớp phủ lên trên cùng (giữ thứ tự nền -> chữ). Chạy CUỐI bản dựng: đổi thứ tự làm lệch số phần tử."""
    kit.flush()
    def tim():
        ra = []
        for i, (e, _) in enumerate(W.elements_of(kit.ini, SID)):
            e = bytes(e)
            b = _hop(e)
            if b and b[0] >= 730 and b[2] - b[0] > 200 and 440 <= b[1] <= 520 and W.getk(e, 'VisibleVar') == '$926.0' \
                    and W.getk(e, 'Type') == '10':
                ra.append((W.getk(e, 'SubType'), i))
        return ra
    lp = tim()
    if sorted(s for s, _ in lp) != ['2', '6']:
        raise ValueError('Z62: cần đúng 1 nền (10.2) + 1 chữ (10.6) lớp phủ Tự động, thấy %r' % lp)
    for sub in ('2', '6'):                               # nền trước, chữ sau -> chữ nằm trên nền
        i = [k for s, k in tim() if s == sub][0]
        kit.op('el_bring_front', sid=SID, index=i)
        kit.flush()
    return [k for _, k in tim()]
