# -*- coding: utf-8 -*-
"""Z58 (14/10/2026, chủ máy gửi ảnh màn Hồ sơ: "lỗi nè nhớ fix") — ảnh TRẠNG THÁI ĐÃ CHỌN của 30 ô số hồ sơ (màn 6 / 12 / 13)
hỏng NGAY TRONG ẢNH: số in hai lớp (một lớp trắng lệch một lớp đen — sót của bộ áo cũ số trắng trên nền tối sau các bước đổi màu)
+ chấm đen ở bốn góc. Ảnh thường (số đen nền trắng + vòng tròn) sạch.
Cách sửa: dựng lại ảnh đã chọn TỪ ảnh thường — vùng nền (loang từ giữa ô, gồm cả viền chống răng cưa quanh số) đổi trắng -> xám nền
của ảnh chọn cũ theo tỷ lệ độ sáng; vòng tròn thay bằng dấu ✓ cắt từ ảnh chọn cũ (phần ✓ sạch). Chạy CUỐI ui_zoom.lam (sau mọi
bước đổi màu ảnh Z25 / Z43)."""
import os
import tempfile
from collections import Counter

from PIL import Image

import ui_kit_v28 as K
from ui_kit_v28 import W, PB

MAN = ('6', '12', '13')
CO = 70


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _loang(im, x0, y0, nguong):
    """Các điểm nối với (x0, y0) có độ sáng >= nguong (nền + viền chống răng cưa của số / vòng tròn)."""
    w, h = im.size
    px = im.load()
    da, ngan = set(), [(x0, y0)]
    while ngan:
        x, y = ngan.pop()
        if (x, y) in da or not (0 <= x < w and 0 <= y < h) or _lum(px[x, y]) < nguong:
            continue
        da.add((x, y))
        ngan += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return da


DAO = (82, 80, 74)       # ô ĐẢO MÀU than đá như mục đang mở của dock (đo panel thật 14/10: #52504A)
TRANG = (255, 255, 255)


def _ngoai_goc(a):
    """Điểm NGOÀI góc bo (cùng màu điểm góc ảnh, loang từ bốn góc) — giữ nguyên màu nền màn hình."""
    goc, ra = a.getpixel((0, 0)), set()
    px = a.load()
    for x0, y0 in ((0, 0), (CO - 1, 0), (0, CO - 1), (CO - 1, CO - 1)):
        ngan = [(x0, y0)]
        while ngan:
            x, y = ngan.pop()
            if (x, y) in ra or not (0 <= x < CO and 0 <= y < CO) or max(abs(px[x, y][k] - goc[k]) for k in range(3)) > 10:
                continue
            ra.add((x, y))
            ngan += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return ra


def dung_anh(thuong, chon_cu, ra):
    """14/10 lần 2 (chủ máy: "vẫn bị lỗi nè"): ô chọn nền xám (230) TRÙNG nền màn hình -> trông như nút bị khoá. Nay ĐẢO MÀU:
    nền than đá DAO, số + dấu ✓ trắng (nav-state-active như dock V7). Màu mỗi điểm theo độ đậm của nó trong ảnh thường
    (trắng -> than đá, mực -> trắng, viền chống răng cưa nằm giữa) — số không còn hai lớp vì chỉ có MỘT nguồn số."""
    a, b = Image.open(thuong).convert('RGB'), Image.open(chon_cu).convert('RGB')
    if a.size != (CO, CO) or b.size != (CO, CO):
        raise K.LoiKit('Z58: ảnh ô hồ sơ không phải %d×%d' % (CO, CO))
    nen_a = a.getpixel((CO // 2, CO // 2))
    if _lum(nen_a) < 240:
        raise K.LoiKit('Z58: nền ảnh thường không trắng (%r)' % (nen_a,))
    muc = min((a.getpixel((x, y)) for x in range(4, 40) for y in range(4, 30)), key=_lum)
    pa = a.load()
    la, lm = _lum(nen_a), _lum(muc)
    ngoai = _ngoai_goc(a)
    # vòng tròn góc dưới phải của ảnh thường -> chỗ đặt dấu ✓
    toi = [(x, y) for x in range(CO // 2, CO - 4) for y in range(CO // 2, CO - 4) if _lum(pa[x, y]) < 200]
    if not toi:
        raise K.LoiKit('Z58: không thấy vòng tròn trong ảnh thường')
    x0, y0 = min(p[0] for p in toi) - 3, min(p[1] for p in toi) - 3
    x1, y1 = max(p[0] for p in toi) + 4, max(p[1] for p in toi) + 4
    nen_b = Counter(b.getpixel((x, y)) for x in range(20, 50) for y in range(28, 42)).most_common(1)[0][0]
    pb = b.load()
    lb = _lum(nen_b)
    lbm = min(_lum(pb[x, y]) for x in range(x0, x1) for y in range(y0, y1))
    moi = a.copy()
    pm = moi.load()
    for x in range(CO):
        for y in range(CO):
            if (x, y) in ngoai:
                continue
            if x0 <= x < x1 and y0 <= y < y1:            # ✓ lấy độ đậm từ ảnh chọn cũ
                t = max(0.0, min(1.0, (lb - _lum(pb[x, y])) / max(1.0, lb - lbm)))
            else:
                t = max(0.0, min(1.0, (la - _lum(pa[x, y])) / (la - lm)))
            pm[x, y] = tuple(int(round(DAO[k] * (1 - t) + TRANG[k] * t)) for k in range(3))
    moi.save(ra)
    return ra


def dung(kit):
    kit.flush()
    ten_so = {v[3]: k for k, v in kit._pics().items()}
    goc = {i: rec for i, _, _, rec in PB.read(kit.ini)}
    tmp = tempfile.mkdtemp(prefix='z58_')
    da, dem = {}, 0
    for sid in MAN:
        for i, (el, sts) in enumerate(W.elements_of(kit.ini, sid)):
            el = bytes(el)
            if (W.getk(el, 'Type'), W.getk(el, 'SubType')) != ('1', '5') or len(sts) != 2:
                continue
            if not (W.getk(el, 'ReadVar') or W.getk(el, 'WriteVar') or '').startswith('{Link2}1@W402'):
                continue
            ten = [W.getk(bytes(s), 'Picture Name') for s in sts]
            if None in ten or any(t not in ten_so for t in ten):
                continue
            if ten[1] not in da:
                f0, f1 = (os.path.join(tmp, '%s.png' % t) for t in ten)
                PB.to_png(goc[ten_so[ten[0]]], f0)
                PB.to_png(goc[ten_so[ten[1]]], f1)
                da[ten[1]] = kit._them_anh(dung_anh(f0, f1, os.path.join(tmp, 'moi_%s.png' % ten[1])), 'card')
            kit.dat_anh(sid, i, da[ten[1]], states=[1])
            dem += 1
    return {'o': dem, 'anh_moi': len(da)}
