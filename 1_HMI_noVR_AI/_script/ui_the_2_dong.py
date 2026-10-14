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
    TRÊN lớp phủ.
    Lần 2 (bộ soi LO97 + ảnh bảng Phụ trợ): đưa lên TRÊN CÙNG thì lại đè lên bảng Phụ trợ ('At 00:00' trong ô Afterburner).
    Nay XẾP dòng giờ + lớp phủ Tự động vào NGAY DƯỚI nền bảng Phụ trợ (thứ tự: dòng giờ -> nền lớp phủ -> chữ lớp phủ -> bảng Phụ trợ).
    Kèm: nút Chế độ / Bắt đầu (Z57 + Z61) bắt đầu y 388 < mép bảng Phụ trợ 398 -> mép nút ló lên khi mở bảng; kéo nền bảng lên
    che kín (đỉnh nút − 4). Chạy CUỐI bản dựng: đổi thứ tự làm lệch số phần tử."""
    kit.flush()
    items = W.elements_of(kit.ini, SID)
    phu, dong, nen_pt, nut_tren = [], [], None, 999
    for i, (e, sts) in enumerate(items):
        e = bytes(e)
        b = _hop(e)
        if not b:
            continue
        v, rv, ty = W.getk(e, 'VisibleVar') or '', W.getk(e, 'ReadVar') or '', W.getk(e, 'Type')
        t = (W.getstr(bytes(sts[0]), 'wTextLen1') or '').strip() if sts else ''
        if b[0] >= 730 and b[2] - b[0] > 200 and 440 <= b[1] <= 520 and v == '$926.0' and ty == '10':
            phu.append(i)
        elif rv in ('$1125', '$1126') or (rv == '$816.0' and t in ('Tại', ':') and b[1] >= 440):
            dong.append(i)
        elif ty == '1' and v == '$811.0' and b[2] - b[0] > 400:
            nen_pt = i
        elif ty == '1' and b[0] in (732, 858) and 370 <= b[1] < 440 and b[3] - b[1] > 50:
            nut_tren = min(nut_tren, b[1])
    if len(phu) != 2 or len(dong) != 4 or nen_pt is None:
        raise ValueError('Z62: lớp phủ %r · dòng giờ %r · nền Phụ trợ %r' % (phu, dong, nen_pt))
    dich = set(phu + dong)
    giu = [it for k, it in enumerate(items) if k not in dich]
    vt = [k for k in range(len(items)) if k not in dich].index(nen_pt)
    moi = giu[:vt] + [items[k] for k in sorted(dong)] + [items[k] for k in sorted(phu)] + giu[vt:]
    kq = W._rebuild_screen(bytes(kit.ini), SID, moi)
    kit.ini = bytearray(kq) if isinstance(kit.ini, bytearray) else bytes(kq)
    kit.flush()
    # nền bảng Phụ trợ phủ cả mép trên hai nút (đỉnh nút − 4)
    items = W.elements_of(kit.ini, SID)
    k_nen = [k for k, (e, _) in enumerate(items) if W.getk(bytes(e), 'Type') == '1' and W.getk(bytes(e), 'VisibleVar') == '$811.0'
             and (_hop(bytes(e)) or (0, 0, 0, 0))[2] - (_hop(bytes(e)) or (0, 0, 0, 0))[0] > 400][0]
    b = _hop(bytes(items[k_nen][0]))
    tren = min(b[1], nut_tren - 4)
    if tren < b[1]:
        kit.hop(SID, k_nen, (b[0], tren, b[2], b[3]))
        _gian_anh_nen(kit, k_nen, b[3] - tren)
    kit.flush()
    return {'dong_gio_lop_phu_duoi_phu_tro': vt, 'nen_phu_tro_tu': tren}


def _gian_anh_nen(kit, k_nen, cao):
    """Nền bảng Phụ trợ là ẢNH (508 × 114, không kéo giãn, căn giữa): kéo khung cao lên thì ảnh vẫn 114 và nằm giữa -> mép trên
    thật vẫn thấp, mép nút vẫn ló (bộ soi LO98, y 388..390). Vẽ ảnh mới cao đúng khung: giữ 24 hàng trên (bóng + góc bo) và phần
    dưới, chèn thêm hàng lặp lấy ở giữa ảnh (vùng nền phẳng). Chỉ đổi ảnh của màn 2 — màn khác vẫn dùng ảnh cũ."""
    import os
    import tempfile
    from PIL import Image
    from ui_kit_v28 import PB
    kit.flush()
    s0 = bytes(W.elements_of(kit.ini, SID)[k_nen][1][0])
    ten = W.getk(s0, 'Picture Name')
    so = {v[3]: k for k, v in kit._pics().items()}[ten]
    goc = {i: rec for i, _, _, rec in PB.read(kit.ini)}[so]
    tmp = tempfile.mkdtemp(prefix='z62_')
    f0, f1 = os.path.join(tmp, 'goc.png'), os.path.join(tmp, 'nen_phu_tro_%d.png' % cao)
    PB.to_png(goc, f0)
    a = Image.open(f0).convert('RGB')
    w, h = a.size
    if h >= cao:
        return
    giua = h // 2
    moi = Image.new('RGB', (w, cao))
    moi.paste(a.crop((0, 0, w, giua)), (0, 0))
    hang = a.crop((0, giua, w, giua + 1))
    for y in range(giua, giua + cao - h):
        moi.paste(hang, (0, y))
    moi.paste(a.crop((0, giua, w, h)), (0, giua + cao - h))
    moi.save(f1)
    kit.dat_anh(SID, k_nen, kit._them_anh(f1, 'card'))
