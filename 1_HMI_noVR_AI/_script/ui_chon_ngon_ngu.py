# -*- coding: utf-8 -*-
"""Z65 (21/10/2026) — CỬA SỔ CHỌN NGÔN NGỮ (14 thứ tiếng, có cờ). Chủ máy: "làm thêm giao diện tiếng pháp, ả rập, … , nhật"
+ "có cửa sổ chọn tiếng riêng" + "có cờ" (Ả Rập dùng cờ UAE — khách Dubai).

  · Màn 37 (mở từ màn khoá 15, quay về 15) và màn 38 (mở từ Cài đặt 1, quay về 1): chép khung đầu màn 9 (tiêu đề + nút quay về),
    BỎ mọi nút chuyển màn khác — màn 37 mở khi CHƯA đăng nhập, không được thành cửa sau vào máy.
  · 14 ô 192 × 126 (5 cột × 3 hàng, thứ tự = khe ngôn ngữ của Z64): đèn đọc WORD $M1535 14 trạng thái (trạng thái = khe đang chọn
    -> ô đảo màu than đá + dấu ✓; còn lại mặt trắng) + nút 'ghi hằng số' 1.7 vô hình ghi $M1535 = khe. Bấm là đổi ngôn ngữ ngay,
    ô sáng theo; nút quay về để về màn cũ.
  · Màn 15 / màn 1: công tắc VI | EN của Z26 -> MỘT nút hiện ngôn ngữ đang chọn (cờ + tên bản ngữ; màn 1 gọn: cờ + mã) mở cửa sổ.
  · Tên bản ngữ (Ả Rập, Khmer, Thái, Hàn, Hán, Nhật) vẽ bằng Chrome headless (PIL ở máy này không có raqm -> chữ Khmer / Ả Rập
    sai dấu, sai chiều); cờ vẽ PIL.
Chạy TRƯỚC Z64 (Z64 nâng chặn macro $M1535 >= 2 thành >= 14)."""
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

import theme_otl as T
import ui_kit_v28 as K
import ui_ngon_ngu as NN
from ui_kit_v28 import W

O_NN = '$M1535'
MAN_MAU = '9'
MAN = {'37': '15', '38': '1'}          # màn chọn -> màn quay về
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FONT = NN.FONT
DS = (  # khe, mã cờ, tên bản ngữ, tên tiếng Anh, mã gọn, phông bản ngữ
    (0, 'uk', 'English', 'English', 'EN', 'Noto Sans'),
    (1, 'vn', 'Tiếng Việt', 'Vietnamese', 'VI', 'Noto Sans'),
    (2, 'fr', 'Français', 'French', 'FR', 'Noto Sans'),
    (3, 'ae', 'العربية', 'Arabic', 'AR', 'Segoe UI'),
    (4, 'pl', 'Polski', 'Polish', 'PL', 'Noto Sans'),
    (5, 'kr', '한국어', 'Korean', 'KO', 'Malgun Gothic'),
    (6, 'kh', 'ភាសាខ្មែរ', 'Khmer', 'KM', 'Leelawadee UI'),
    (7, 'ph', 'Filipino', 'Filipino', 'FIL', 'Noto Sans'),
    (8, 'th', 'ภาษาไทย', 'Thai', 'TH', 'Leelawadee UI'),
    (9, 'tw', '繁體中文', 'Chinese (Traditional)', '繁中', 'Microsoft JhengHei UI'),
    (10, 'cn', '简体中文', 'Chinese (Simplified)', '简中', 'Microsoft YaHei UI'),
    (11, 'id', 'Bahasa Indonesia', 'Indonesian', 'ID', 'Noto Sans'),
    (12, 'my', 'Bahasa Melayu', 'Malay', 'MS', 'Noto Sans'),
    (13, 'jp', '日本語', 'Japanese', 'JA', 'Yu Gothic UI'),
)
X0, Y0, O_W, O_H, KHE_X, KHE_Y, COT = 8, 96, 192, 126, 12, 12, 5
CO_W, CO_H = 84, 56
NEN, VIEN, CHON = '#FFFFFF', T.DA_VIEN, T.CHU_2


# ------------------------------------------------------------------ cờ (PIL, vẽ ở S×)
def _sao(d, cx, cy, R, mau, goc=-90.0):
    p = []
    for k in range(10):
        a = math.radians(goc + 36 * k)
        r = R if k % 2 == 0 else R * 0.382
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(p, fill=mau)


def _ngang(W_, H_, mau, ti=None):
    im = Image.new('RGBA', (W_, H_))
    d = ImageDraw.Draw(im)
    ti = ti or [1] * len(mau)
    y = 0.0
    for m, t in zip(mau, ti):
        h = H_ * t / float(sum(ti))
        d.rectangle([0, y, W_, y + h + 1], fill=m)
        y += h
    return im, d


def co(ma, w, h, S):
    W_, H_ = w * S, h * S
    if ma == 'uk':
        return NN._co_uk(w, h, S)
    if ma == 'vn':
        return NN._co_vn(w, h, S)
    if ma == 'fr':
        im = Image.new('RGBA', (W_, H_), '#FFFFFF')
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W_ / 3.0, H_], fill='#0055A4')
        d.rectangle([W_ * 2 / 3.0, 0, W_, H_], fill='#EF4135')
        return im
    if ma == 'ae':
        im, d = _ngang(W_, H_, ['#00732F', '#FFFFFF', '#000000'])
        d.rectangle([0, 0, W_ / 4.0, H_], fill='#FF0000')
        return im
    if ma == 'pl':
        return _ngang(W_, H_, ['#FFFFFF', '#DC143C'])[0]
    if ma == 'id':
        return _ngang(W_, H_, ['#FF0000', '#FFFFFF'])[0]
    if ma == 'th':
        return _ngang(W_, H_, ['#A51931', '#F4F5F8', '#2D2A4A', '#F4F5F8', '#A51931'], [1, 1, 2, 1, 1])[0]
    if ma == 'jp':
        im = Image.new('RGBA', (W_, H_), '#FFFFFF')
        r = H_ * 0.3
        ImageDraw.Draw(im).ellipse([W_ / 2.0 - r, H_ / 2.0 - r, W_ / 2.0 + r, H_ / 2.0 + r], fill='#BC002D')
        return im
    if ma == 'cn':
        im = Image.new('RGBA', (W_, H_), '#EE1C25')
        d = ImageDraw.Draw(im)
        u = H_ / 20.0
        _sao(d, 5 * u, 5 * u, 3 * u, '#FFFF00')
        for cx, cy in ((10, 2), (12, 4), (12, 7), (10, 9)):
            _sao(d, cx * u, cy * u, u, '#FFFF00', math.degrees(math.atan2(5 - cy, 5 - cx)))
        return im
    if ma == 'tw':
        im = Image.new('RGBA', (W_, H_), '#FE0000')
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W_ / 2.0, H_ / 2.0], fill='#000095')
        cx, cy, R = W_ / 4.0, H_ / 4.0, H_ * 0.19
        tia = []
        for k in range(24):
            a = math.radians(-90 + 15 * k)
            r = R if k % 2 == 0 else R * 0.62
            tia.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(tia, fill='#FFFFFF')
        r = R * 0.53
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#000095')
        r = R * 0.45
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#FFFFFF')
        return im
    if ma == 'kr':
        im = Image.new('RGBA', (W_, H_), '#FFFFFF')
        d = ImageDraw.Draw(im)
        cx, cy, R = W_ / 2.0, H_ / 2.0, H_ / 4.0
        d.pieslice([cx - R, cy - R, cx + R, cy + R], 180 + 33.7, 33.7, fill='#CD2E3A')
        d.pieslice([cx - R, cy - R, cx + R, cy + R], 33.7, 180 + 33.7, fill='#0047A0')
        dx, dy = R / 2.0 * math.cos(math.radians(33.7)), R / 2.0 * math.sin(math.radians(33.7))
        r = R / 2.0
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill='#0047A0')
        d.ellipse([cx - dx - r, cy - dy - r, cx - dx + r, cy - dy + r], fill='#CD2E3A')
        for gx, gy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):          # 4 quẻ: 3 vạch đen gọn
            qx, qy = cx + gx * W_ * 0.33, cy + gy * H_ * 0.31
            for v in range(3):
                y = qy + (v - 1) * H_ * 0.055
                d.rectangle([qx - H_ * 0.09, y - H_ * 0.018, qx + H_ * 0.09, y + H_ * 0.018], fill='#000000')
        return im
    if ma == 'kh':
        im, d = _ngang(W_, H_, ['#032EA1', '#E00025', '#032EA1'], [1, 2, 1])
        u = H_ / 40.0                                                  # Angkor Wat giản lược: bệ + 5 tháp trắng
        cx, nen = W_ / 2.0, H_ * 0.68
        d.rectangle([cx - 13 * u, nen - 2 * u, cx + 13 * u, nen], fill='#FFFFFF')
        for tx, th_ in ((-10, 7), (-5, 9), (0, 12), (5, 9), (10, 7)):
            d.polygon([(cx + (tx - 2.2) * u, nen - 2 * u), (cx + (tx + 2.2) * u, nen - 2 * u), (cx + tx * u, nen - (2 + th_) * u)],
                      fill='#FFFFFF')
        return im
    if ma == 'ph':
        im, d = _ngang(W_, H_, ['#0038A8', '#CE1126'])
        d.polygon([(0, 0), (H_ * 0.866, H_ / 2.0), (0, H_)], fill='#FFFFFF')
        cx, cy, r = H_ * 0.31, H_ / 2.0, H_ * 0.09
        for k in range(8):
            a = math.radians(45 * k)
            d.line([(cx, cy), (cx + 2.0 * r * math.cos(a), cy + 2.0 * r * math.sin(a))], fill='#FCD116', width=max(1, int(H_ * 0.03)))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#FCD116')
        for sx, sy in ((0.07, 0.1), (0.07, 0.9), (0.72, 0.5)):
            _sao(d, sx * H_ if sx < 0.5 else sx * H_, sy * H_, H_ * 0.045, '#FCD116')
        return im
    if ma == 'my':
        mau = ['#CC0001' if k % 2 == 0 else '#FFFFFF' for k in range(14)]
        im, d = _ngang(W_, H_, mau)
        d.rectangle([0, 0, W_ / 2.0, H_ * 8 / 14.0], fill='#010066')
        cx, cy, R = W_ * 0.16, H_ * 4 / 14.0, H_ * 0.2
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill='#FFCC00')
        r = R * 0.82
        d.ellipse([cx - r + R * 0.28, cy - r, cx + r + R * 0.28, cy + r], fill='#010066')
        _sao(d, cx + R * 1.25, cy, R * 0.6, '#FFCC00')
        return im
    raise K.LoiKit('Z65: chưa có cờ %s' % ma)


def _dan_co(im, ma, x, y, w, h, S):
    """Dán cờ w×h tại (x, y) (đơn vị px gốc) + viền xám mảnh (cờ trắng như Nhật / Ba Lan vẫn thấy mép)."""
    anh = co(ma, w, h, S).convert('RGB')
    im.paste(anh, (int(x * S), int(y * S)))
    ImageDraw.Draw(im).rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], outline='#A8A29E', width=S)


# ------------------------------------------------------------------ tên bản ngữ qua Chrome headless
_TEN = {}


def _ve_ten_chrome(S=4):
    """Mỗi tên × 2 nền (trắng chữ than / than chữ trắng) -> ảnh đã cắt sát chữ, ở S×. Kết quả nhớ trong _TEN[(khe, chon)]."""
    if _TEN:
        return _TEN
    if not os.path.exists(CHROME):
        raise K.LoiKit('Z65: không thấy Chrome để vẽ tên bản ngữ: %s' % CHROME)
    CW, CH = 184, 40
    hang = []
    for chon in (0, 1):
        for khe, _, ten, _, _, ph in DS:
            nen, mau_ = (CHON, '#FFFFFF') if chon else (NEN, T.CHU)
            hang.append('<div style="height:%dpx;width:%dpx;background:%s;color:%s;font:700 20px \'%s\';display:flex;'
                        'align-items:center;justify-content:center;white-space:nowrap">%s</div>' % (CH, CW, nen, mau_, ph, ten))
    html = '<!doctype html><meta charset="utf-8"><body style="margin:0">%s</body>' % ''.join(hang)
    tmp = tempfile.mkdtemp(prefix='z65_')
    f_html, f_png = os.path.join(tmp, 'ten.html'), os.path.join(tmp, 'ten.png')
    open(f_html, 'w', encoding='utf-8').write(html)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=%d' % S,
                    '--window-size=%d,%d' % (CW, CH * len(hang)), '--screenshot=%s' % f_png, 'file:///' + f_html.replace('\\', '/')],
                   check=True, capture_output=True, timeout=60)
    anh = Image.open(f_png).convert('RGB')
    if anh.size != (CW * S, CH * len(hang) * S):
        raise K.LoiKit('Z65: ảnh tên Chrome cỡ %s, chờ %s' % (anh.size, (CW * S, CH * len(hang) * S)))
    from PIL import ImageChops
    for n, (chon, (khe, *_)) in enumerate([(c, d) for c in (0, 1) for d in DS]):
        o = anh.crop((0, n * CH * S, CW * S, (n + 1) * CH * S))
        hop = ImageChops.difference(o, Image.new('RGB', o.size, CHON if chon else NEN)).getbbox()
        if not hop:
            raise K.LoiKit('Z65: Chrome vẽ tên khe %d ra ô trống' % khe)
        _TEN[(khe, chon)] = o.crop(hop)
    return _TEN


def _dan_ten(im, khe, chon, cx, cy, rong_max, S):
    t = _ve_ten_chrome(S)[(khe, chon)]
    if t.width > rong_max * S:
        t = t.resize((int(rong_max * S), int(t.height * rong_max * S / t.width)), Image.LANCZOS)
    im.paste(t, (int(cx * S - t.width / 2.0), int(cy * S - t.height / 2.0)))


# ------------------------------------------------------------------ mặt ảnh
def _khung(d, w, h, S, chon):
    bo = 10 * S
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=bo, fill=CHON if chon else VIEN)
    if not chon:
        d.rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=bo - S, fill=NEN)


def ve_o(khe, chon):
    _, ma, _, en, _, _ = DS[khe]

    def ve(d, S):
        im = d._image
        _khung(d, O_W, O_H, S, chon)
        _dan_co(im, ma, (O_W - CO_W) / 2.0, 12, CO_W, CO_H, S)
        _dan_ten(im, khe, chon, O_W / 2.0, 86, O_W - 16, S)
        f = ImageFont.truetype(FONT[0], 13 * S)
        d.text((O_W / 2.0 * S, 110 * S), en, font=f, fill='#D6D3D1' if chon else '#57534E', anchor='mm')
        if chon:                                                     # dấu ✓ góc phải trên: chọn không chỉ bằng màu
            cx, cy, r = (O_W - 18) * S, 18 * S, 11 * S
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#FFFFFF')
            d.line([(cx - 5 * S, cy), (cx - 1 * S, cy + 4 * S), (cx + 6 * S, cy - 4 * S)], fill=CHON, width=int(2.5 * S), joint='curve')
    return ve


def ve_nut(khe, w, h, gon):
    """Nút trên màn 15 (cờ + tên bản ngữ + ›) / màn 1 gọn (cờ trên, mã dưới)."""
    _, ma, _, _, ma_gon, _ = DS[khe]

    def ve(d, S):
        im = d._image
        bo = 8 * S
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=bo, fill=VIEN)
        d.rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=bo - S, fill=NEN)
        if gon:
            _dan_co(im, ma, (w - 30) / 2.0, 8, 30, 20, S)
            f = ImageFont.truetype(FONT[1], 16 * S)
            if any(ord(c) > 0x2E80 for c in ma_gon):
                f = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 15 * S, index=0)
            d.text((w / 2.0 * S, 41 * S), ma_gon, font=f, fill=T.CHU, anchor='mm')
            return
        _dan_co(im, ma, 14, (h - 24) / 2.0, 36, 24, S)
        _dan_ten(im, khe, 0, (14 + 36 + 10 + w - 30) / 2.0, h / 2.0, w - 14 - 36 - 10 - 30, S)
        f = ImageFont.truetype(FONT[0], 22 * S)
        d.text(((w - 16) * S, h / 2.0 * S), '›', font=f, fill=T.CHU, anchor='mm')
    return ve


# ------------------------------------------------------------------ phần tử
def _kieu(e):
    return (W.getk(e, 'Type') or '') + '.' + (W.getk(e, 'SubType') or '')


def _hop(e):
    return tuple(int(float(W.getk(e, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))


def _tim(kit, sid, dk):
    kit.flush()
    return [i for i in range(kit.n(sid)) if dk(kit.el(sid, i)[0])]


def _mot(kit, sid, dk, ten):
    r = _tim(kit, sid, dk)
    if len(r) != 1:
        raise K.LoiKit('Z65 màn %s: %s — thấy %d' % (sid, ten, len(r)))
    return r[0]


def _den14(kit, sid, i, ve_theo_khe, ten, w, h):
    """Đèn $M1535 đủ 14 trạng thái (Value = khe), mỗi trạng thái một ảnh."""
    kit.dat_doc(sid, i, O_NN)
    it = kit._item(sid, i)
    goc = it[1][0]
    while len(it[1]) < len(DS):
        it[1].append(W.setk(goc, 'Value', len(it[1])))
    del it[1][len(DS):]
    for st in range(len(DS)):
        it[1][st] = W.setk(it[1][st], 'Value', st)
    kit._dirty = True
    kit.op('set_prop', sid=sid, index=i, props={'Style': 3})
    for st in range(len(DS)):
        kit.op('set_state', sid=sid, index=i, state=st, props={'Twinkles': 0})
        kit.text(sid, i, en='', vi='', state=st)
        ten_st = ten(st) if callable(ten) else '%s_%02d' % (ten, st)     # cùng tên = cùng một ảnh trong kho (kit gộp theo file)
        kit.dat_anh(sid, i, kit.mat_anh('%s_%dx%d' % (ten_st, w, h), w, h, ve_theo_khe(st), nen='page'), states=[st])


def _nut_vo_hinh(kit, sid, mau, hop, props):
    s0, i0 = mau
    x0, y0, x1, y1 = hop
    i = kit.op('copy_element', sid=s0, index=i0, to_screen=sid, x=x0, y=y0,
               props=dict({'Width': x1 - x0, 'Height': y1 - y0}, **props))['to']['index']
    kit.text(sid, i, en='', vi='')
    kit.bo_anh(sid, i)
    kit.op('set_prop', sid=sid, index=i, props={'Style': 3})
    return i


def man_chon(kit, sid, ve_ve, mau_ghi):
    if sid in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('Z65: màn %s đã có' % sid)
    kit.op('clone_screen', sid=MAN_MAU, new_id=int(sid), name_en='Language', name_vi='Ngon ngu')
    kit.flush()
    giu = set()
    tieu_de = quay = None
    for i in range(kit.n(sid)):
        e = kit.el(sid, i)[0]
        h, ty = _hop(e), _kieu(e)
        di = W.getk(e, 'GoToScreenID') or ''
        if ty == '10.2' and h == (0, 0, 1024, 514):
            giu.add(i)
        elif h[1] + h[3] <= 80 and not (ty in ('1.10', '1.5') or W.getk(e, 'ReadVar') == '$M1500'
                                         or (W.getk(e, 'VisibleVar') or '') == '$926.0'
                                         or (ty == '10.6' and h[:2] == (731, 54))      # chú thích '# = ngoài dải' của màn 9
                                         or h[0] >= 730):                              # hộp chế độ rang góc phải (màn khoá không cần)
            giu.add(i)
        if ty == '1.10' and h == (8, 8, 86, 70) and di == '2':
            giu.add(i)
            quay = kit.pid(sid, i)
        if ty == '10.6' and h[:2] == (106, 8):
            tieu_de = kit.pid(sid, i)
    if not quay or not tieu_de:
        raise K.LoiKit('Z65: màn mẫu %s thiếu nút quay về (8, 8) hoặc tiêu đề (106, 8)' % MAN_MAU)
    # nhãn chữ dưới các nút đã bỏ (y 51, x khác nút quay về) cũng bỏ
    for i in list(giu):
        e = kit.el(sid, i)[0]
        if _kieu(e) == '10.6' and _hop(e)[1] == 51 and _hop(e)[0] != 10:
            giu.discard(i)
    for i in sorted(set(range(kit.n(sid))) - giu, reverse=True):
        kit.op('delete_element', sid=sid, index=i)
    kit.flush()
    for i in range(kit.n(sid)):                      # sót nút chuyển màn nào (ngoài nút quay về) là cửa sau -> dừng
        e = kit.el(sid, i)[0]
        if W.getk(e, 'GoToScreenID') not in (None, '', '0', 'None') and kit.pid(sid, i) != quay:
            raise K.LoiKit('Z65 màn %s: còn nút chuyển màn %s' % (sid, W.getk(e, 'GoToScreenID')))
    kit.op('set_prop', sid=sid, index=kit.idx(sid, quay), props={'GoToScreenID': int(MAN[sid])})
    nhan = [i for i in range(kit.n(sid)) if _kieu(kit.el(sid, i)[0]) == '10.6' and _hop(kit.el(sid, i)[0])[:2] == (10, 51)]
    if len(nhan) != 1:
        raise K.LoiKit('Z65 màn %s: chờ 1 nhãn dưới nút quay về, thấy %d' % (sid, len(nhan)))
    kit.text(sid, nhan[0], en='Back', vi='Quay lại')                # màn 9 ghi 'Operate' (về màn 2) — ở đây về màn cũ
    i_td = kit.idx(sid, tieu_de)
    kit.hop(sid, i_td, (106, 8, 500, 78))
    kit.text(sid, i_td, en='LANGUAGE', vi='NGÔN NGỮ')
    for khe in range(len(DS)):
        x = X0 + (khe % COT) * (O_W + KHE_X)
        y = Y0 + (khe // COT) * (O_H + KHE_Y)
        den = kit.them_den(sid, O_NN)
        kit.hop(sid, den, (x, y, x + O_W, y + O_H))
        # 13/14 trạng thái của một ô là CÙNG mặt thường -> một ảnh dùng chung (đo LO105: màn 37 mang 197 ảnh, nay 28)
        _den14(kit, sid, den, lambda st, k=khe: ve_ve(k, st == k), lambda st, k=khe: 'z65-o%02d_%s' % (k, 'chon' if st == k else 'thuong'),
               O_W, O_H)
        i = _nut_vo_hinh(kit, sid, mau_ghi, (x, y, x + O_W, y + O_H), {'WriteVar': O_NN})
        kit.chen_khoa(sid, i, 'SetValue', khe)
        kit.chen_khoa(sid, i, 'ConFirmWindow', 0)
        NN._mo_ta(kit, sid, i, 'Language: %s' % DS[khe][3], 'Ngôn ngữ: %s' % DS[khe][3])
    kit.flush()
    return kit.n(sid)


def nut_mo(kit, sid, dich, gon, mau_goto):
    """Đổi công tắc VI | EN của Z26 trên màn sid thành nút ngôn ngữ đang chọn mở màn dich."""
    den = _mot(kit, sid, lambda e: _kieu(e) == '2.1' and W.getk(e, 'ReadVar') == O_NN, 'đèn $M1535 Z26')
    x, y, w, h = _hop(kit.el(sid, den)[0])
    nut = _tim(kit, sid, lambda e: _kieu(e) == '1.7' and W.getk(e, 'WriteVar') == O_NN)
    if len(nut) != 2:
        raise K.LoiKit('Z65 màn %s: chờ 2 nút ghi $M1535 của Z26, thấy %d' % (sid, len(nut)))
    pid_den = kit.pid(sid, den)
    mau_ghi = (sid, nut[0])
    i = _nut_vo_hinh(kit, sid, mau_ghi, (x, y, x + w, y + h), {})   # giữ một bản làm mẫu nút ghi hằng cho màn chọn trước khi xoá
    pid_mau = kit.pid(sid, i)
    for j in sorted(nut, reverse=True):
        kit.op('delete_element', sid=sid, index=j)
    kit.flush()
    den = kit.idx(sid, pid_den)
    _den14(kit, sid, den, lambda st: ve_nut(st, w, h, gon), 'z65-nut%s' % ('gon' if gon else 'du'), w, h)
    g = _nut_vo_hinh(kit, sid, mau_goto, (x, y, x + w, y + h), {'GoToScreenID': int(dich)})
    NN._mo_ta(kit, sid, g, 'Open language selection', 'Mo chon ngon ngu')
    return pid_mau


def dung(kit):
    kit.flush()
    mau_goto = ('1', _mot(kit, '1', lambda e: _kieu(e) == '1.10' and W.getk(e, 'GoToScreenID') == '31', 'nút Khoá màn 1 (goto 31)'))
    pid_mau15 = nut_mo(kit, '15', '37', False, mau_goto)
    pid_mau1 = nut_mo(kit, '1', '38', True, mau_goto)
    kit.flush()
    for sid, (s_m, p_m) in (('37', ('15', pid_mau15)), ('38', ('1', pid_mau1))):
        man_chon(kit, sid, ve_o, (s_m, kit.idx(s_m, p_m)))
    for s_m, p_m in (('15', pid_mau15), ('1', pid_mau1)):              # bỏ nút mẫu tạm
        kit.op('delete_element', sid=s_m, index=kit.idx(s_m, p_m))
    kit.flush()
    return {'man': sorted(MAN), 'o': len(DS)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    K.dung_font('Noto Sans')
    k_ = K.Kit28(src=sys.argv[1], kiem_nguon=False)
    print('Z65 chon ngon ngu: %s' % dung(k_))
    print(k_.save(sys.argv[2]))
