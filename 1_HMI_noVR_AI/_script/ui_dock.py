# -*- coding: utf-8 -*-
"""Z21 (10/10/2026) — THANH DƯỚI (dock) bộ áo OTL: XANH ĐEN + XÁM + ĐỎ.
Chủ máy: "dùng UX UI pro max cải tiến mấy cái nút này xịn xò hơn nữa, có chất riêng với OTL hơn, tone màu đỏ, xanh đen xám …
phối cho đẹp". Soát bằng skill ui-ux-pro-max:
  · bảng màu 'Premium dark + action red': #0F172A / #1E293B / #334155 / #CBD5E1 + đỏ #DC2626 (đỏ thương hiệu OTL)
  · active-state: mục đang mở = ô sáng hơn + GẠCH CHÂN ĐỎ + chữ trắng đậm (không chỉ đổi màu nền)
  · color-not-only: ô lệnh BẬT = vạch đỏ trên đỉnh + đèn ĐẶC có quầng + icon trắng; TẮT = đèn VÒNG RỖNG xám
  · touch-target / touch-spacing: giữ nguyên ô 86–88 × 70 và khe 14 (không dời nút -> bài thử chạm giữ nguyên toạ độ)
  · bỏ kiểu 'Liquid Glass' skill gợi ý: Delta không vẽ mờ / trong suốt, màn xưởng cần nét (chuẩn máy thắng chuẩn web)
Chỉ VẼ LẠI mặt ảnh + màu chữ của các phần tử dock sẵn có (không thêm nút, không đổi địa chỉ / khoá), cộng MỘT dải nền xanh đen
nằm dưới cùng thứ tự vẽ. Áp cho mọi màn chính có dock (ui_g4g.MAN_DOCK)."""
from PIL import Image

import icon_dock as ID
import icon_otl as IO
import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W

MAN_DOCK = ('2', '6', '12', '13', '22', '23')
MO = {'6': 1, '12': 1, '13': 1, '22': 2, '23': 2}                     # mục điều hướng đang mở theo màn (0 Cài đặt, 1 Hồ sơ, 2 Cảnh báo)
ICON_NAV = ('cai-dat', 'ho-so', 'canh-bao')
ICON_LENH = ('lua', 'nap-lieu', 'mo-cua-trong', 'xa-khay', 'quat-lam-nguoi', 'tay-dao', 'buong-dot-khoi')   # = ui_g3.DOCK
# Z23 (chủ máy 10/10: 'tham khảo từ các icon của tôi (SVG, charge, drop…) để có chất riêng … tối giản, đừng có led lủng màu mè'):
# icon lấy từ BỘ SVG RIÊNG CỦA OTL (icon_otl.py đọc + nhúng CSS + đổi màu), cùng thứ tự với ICON_NAV / ICON_LENH
OTL_NAV = ('SETTING', 'list open', 'BURNER ERROR')
OTL_LENH = ('BURNER OFF', 'CHARGE OFF', 'DROP OFF', 'ESCAPE OFF', 'COOLING OFF', 'MIXER OFF', 'AFTERBURNER_OFF')
ICON_LENH_CAO, ICON_LENH_RONG = 20, 44           # icon ô lệnh CĂN GIỮA trên: cao 20 (nhãn 2 dòng bắt đầu ở +22) · rộng tối đa 44
# Z25 (chủ máy 10/10: 'phối lại màu toàn bộ app theo màu đỏ, đen nhám, xám, nâu, xanh dương'): bảng màu chung theme_otl
C = {'nen': T.DEN,                # dải dock — ĐEN NHÁM
     'o': T.O,                    # ô
     'o-vien': T.O_VIEN,          # viền ô
     'o-mo': '#FFFFFF',           # Z23: mục đang mở = ô TRẮNG đảo màu, icon + chữ xanh đen (đỏ để riêng cho 'đang bật')
     'o-mo-vien': '#FFFFFF',
     'chu-o-mo': T.DEN,
     'icon': T.XAM_SANG,          # icon ô tắt
     'chu': '#FFFFFF',            # Z23: nhãn TRẮNG ở mọi ô — đọc được trên cả ô xanh đen (14,7 : 1) lẫn ô đỏ bật (4,8 : 1)
     'chu-mo': T.DEN,             # nhãn mục đang mở (trên ô trắng)
     'do': T.DO,                  # đỏ nhấn OTL
     'vach': T.O_VIEN}            # vạch chia nav | lệnh
DAI = (0, 512, 1024, 600)
# mục 'Cài đặt' của dock sáng cả khi đang ở màn 31 Tài khoản (con của Cài đặt; ui_g4g.MAN_CAI_DAT chưa có 31) — nối SAU khối
# L47 ($940 = $941) của macro đồng hồ
MACRO = '#v28 Z21 dock: muc Cai dat dang mo ca o man 31 (Tai khoan)\nIF {Link2}1@W40022 == 31\n\t$940 = 1\nENDIF\n'
BO = 6
Y_ICON = 3                        # = ui_parts_v28.o_lenh với Noto Sans


def so(hexm):
    """'#RRGGBB' -> số màu Delta (R + G·256 + B·65536) — ghi số, không ghi chuỗi (khoá vừa chép không tự đổi)."""
    return int(hexm[1:3], 16) + int(hexm[3:5], 16) * 256 + int(hexm[5:7], 16) * 65536


def _icon(ten, co, mau_hex, S):
    """Icon AP1 bản trắng (nét 2 px) phóng 4× rồi nhuộm màu — còn dùng cho chỗ chưa có icon OTL tương ứng."""
    f = '%s/icons/%s_%d_trang.png' % (K.TK, ten, co)
    a = Image.open(f).convert('RGBA').resize((co * S, co * S), Image.LANCZOS).getchannel('A')
    im = Image.new('RGBA', a.size, mau_hex)
    im.putalpha(a)
    return im


def _o(d, S, w, h, nen, vien):
    """Ô PHẲNG bo 6 (Flat Design — không gờ sáng, không bóng, không gradient): viền 1 px + lòng."""
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=BO * S, fill=vien)
    d.rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=(BO - 1) * S, fill=nen)


def ve_nav(j, mo, w=86, h=70):
    def ve(d, S):
        _o(d, S, w, h, C['o-mo'] if mo else C['o'], C['o-mo-vien'] if mo else C['o-vien'])
        # Z24 (chủ máy: 'không hề hài hoà … tinh chỉnh icon lại'): bộ icon VẼ LẠI icon_dock — một lưới 24, một độ dày nét;
        # mục điều hướng và ô lệnh CÙNG cỡ icon (20) và CÙNG hàng (y + 4)
        ic = ID.anh(ICON_NAV[j], C['chu-o-mo'] if mo else C['icon'], ICON_LENH_CAO, S)
        d._image.paste(ic, (int((w * S - ic.width) / 2), 4 * S), ic)
    return ve


def hop_icon_lenh(j, S=4):
    """(rộng, cao) thật của icon ô lệnh j — để đèn 'có lửa' trùng khít icon Lệnh gas."""
    return float(ICON_LENH_CAO), float(ICON_LENH_CAO)


def ve_lenh(j, bat, w=88, h=70):
    """TẮT: ô xanh đen + icon OTL xám sáng. BẬT: CẢ Ô ĐỎ OTL + icon trắng (quy ước 'ON đỏ, OFF đen' chủ máy chốt 02/10)."""
    def ve(d, S):
        _o(d, S, w, h, C['do'] if bat else C['o'], C['do'] if bat else C['o-vien'])
        ic = ID.anh(ICON_LENH[j], '#FFFFFF' if bat else C['icon'], ICON_LENH_CAO, S)
        d._image.paste(ic, (int((w * S - ic.width) / 2), 4 * S), ic)
    return ve


def ve_lua(w, h):
    """Đèn 'có lửa' (W40060) đè đúng chỗ icon Lệnh gas: ngọn lửa ĐẶC (FLAME) trắng trên ô đỏ — lửa viền = chưa cháy."""
    def ve(d, S):
        d.rectangle([0, 0, w * S, h * S], fill=C['do'])
        ic = ID.anh('lua-dac', '#FFFFFF', int(round(h)), S)
        d._image.paste(ic, (int((w * S - ic.width) / 2), int((h * S - ic.height) / 2)), ic)
    return ve


def ve_dai(w=1024, h=88):
    def ve(d, S):
        d.rectangle([0, 0, w * S, h * S], fill=C['nen'])
    return ve


def _tim(kit, sid, dk):
    ra = []
    for i in range(kit.n(sid)):
        e, sts = kit.el(sid, i)
        g = lambda k_: W.getk(e, k_) or ''                                   # noqa: E731
        hop = tuple(int(float(g(k_) or 0)) for k_ in ('X', 'Y', 'Width', 'Height'))
        if dk(g, hop, sts):
            ra.append(i)
    return ra


def _mau_chu(kit, sid, i, mau_hex, dam=None):
    p = {'FontColor': so(mau_hex)}
    if dam is not None:
        p['FontBold'] = dam
    kit.op('set_state', sid=sid, index=i, props=p)


def dai_tren(kit):
    """Z22 (chủ máy: 'các nút phải hài hoà màu sắc với tổng thể'): dải trạng thái góc trên phải (P.dai_trang_thai — hình nền + chip
    chế độ + huy hiệu cảnh báo) đổi từ than chì #23272C sang CÙNG xanh đen với dock, ở mọi màn có dải. Chỉ vẽ lại ảnh / màu,
    giữ nguyên địa chỉ đọc."""
    r = 15                                                           # = BO['vien-trang-thai'] + 4 của P.dai_trang_thai
    w, h, w2, h2 = 164, 30, 98, 30

    def khung(d, S, ww, hh, nen, vien, day):
        o = day * S / 2.0
        d.rounded_rectangle([o, o, ww * S - o - 1, hh * S - o - 1], radius=r * S, fill=nen,
                            outline=vien, width=int(round(day * S)) if vien else 0)
    p0 = kit.mat_anh('dai-chip_0', w, h, lambda d, S: khung(d, S, w, h, C['nen'], '#FFFFFF', 1.5), nen=C['nen'])
    p1 = kit.mat_anh('dai-chip_1', w, h, lambda d, S: khung(d, S, w, h, '#FFFFFF', None, 0), nen=C['nen'])

    def hh_(dac):
        def ve(d, S):
            khung(d, S, w2, h2, C['do'] if dac else C['nen'], None if dac else '#CBD5E1', 1)
            ic = ID.anh('canh-bao', '#FFFFFF', 20, S)                              # tam giác cảnh báo — bộ icon dock
            d._image.paste(ic, (int((12 + (24 - ic.width / S) / 2) * S), 5 * S), ic)
        return ve
    b0 = kit.mat_anh('dai-huy-hieu_0', w2, h2, hh_(False), nen=C['nen'])
    b1 = kit.mat_anh('dai-huy-hieu_1', w2, h2, hh_(True), nen=C['nen'])
    dem = {'nen': 0, 'chip': 0, 'huy-hieu': 0}
    kit.flush()
    for s in range(0, 200):
        sid = str(s)
        try:
            kit.n(sid)
        except Exception:
            continue
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '10' and g('SubType') == '2' and hop == (732, 8, 284, 40)):
            kit.op('set_state', sid=sid, index=i, props=dict({k_: so(C['nen']) for k_ in K.FILLK}, FontColor=so(C['nen'])))
            dem['nen'] += 1
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and hop == (738, 13, 164, 30)):
            kit.dat_anh(sid, i, p0, states=[0])
            kit.dat_anh(sid, i, p1, states=[1])
            kit.op('set_state', sid=sid, index=i, state=1, props={'FontColor': so(C['nen'])})
            dem['chip'] += 1
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and hop == (912, 13, 98, 30)):
            kit.dat_anh(sid, i, b0, states=[0])
            kit.dat_anh(sid, i, b1, states=[1])
            dem['huy-hieu'] += 1
    if not dem['nen'] or dem['chip'] < dem['nen']:
        raise K.LoiKit('dải trạng thái: %r' % dem)
    return dem


def dung(kit):
    kit.flush()
    anh_nav = {(ic, mo): kit.mat_anh('dock2-nav_%s_%d' % (ic, mo), 86, 70, ve_nav(j, mo), nen=C['nen'])
               for j, ic in enumerate(ICON_NAV) for mo in (0, 1)}
    anh_lenh = {(ic, b): kit.mat_anh('dock2-lenh_%s_%d' % (ic, b), 88, 70, ve_lenh(j, b), nen=C['nen'])
                for j, ic in enumerate(ICON_LENH) for b in (0, 1)}
    lw, lh = hop_icon_lenh(0)
    lw, lh = int(round(lw)), int(round(lh))
    anh_lua = kit.mat_anh('dock2-lua_%dx%d' % (lw, lh), lw, lh, ve_lua(lw, lh), nen=C['do'])
    dem = {'nav': 0, 'lenh': 0, 'nhan': 0, 'den': 0}
    for sid in MAN_DOCK:
        # dải nền xanh đen — thêm rồi đẩy xuống DƯỚI CÙNG thứ tự vẽ (mọi phần tử khác nằm trên)
        # (mẫu 'khoi' 2:20 của kit không còn khoá bo góc ở R0 -> chép hình thẻ 2:9 như ui_tho._the, góc vuông, tô xanh đen)
        x0, y0, x1, y1 = DAI
        dai = kit.op('copy_element', sid='2', index=kit.idx('2', '9'), to_screen=sid, x=x0, y=y0,
                     props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
        kit.op('set_prop', sid=sid, index=dai, props={'RoundRadius': 0, 'RoundRadiusLTVar': 0, 'RoundRadiusRTVar': 0,
                                                      'RoundRadiusLBVar': 0, 'RoundRadiusRBVar': 0, 'antialiasing': 0})
        kit.op('set_state', sid=sid, index=dai, props=dict({k_: so(C['nen']) for k_ in K.FILLK}, FontColor=so(C['nen'])))
        kit.lop(sid, [kit.pid(sid, dai)])
        kit.flush()
        mo = MO.get(sid)
        for j, x in enumerate((8, 108, 208)):
            nut = _tim(kit, sid, lambda g, hop, sts, x=x: g('Type') == '1' and hop == (x, 522, 86, 70))
            if len(nut) != 1:
                raise K.LoiKit('màn %s: mục điều hướng x=%d — thấy %d nút' % (sid, x, len(nut)))
            kit.dat_anh(sid, nut[0], anh_nav[(ICON_NAV[j], int(mo == j))])
            dem['nav'] += 1
            for i in _tim(kit, sid, lambda g, hop, sts, x=x: g('Type') == '10' and g('SubType') == '6' and hop[0] == x + 2
                          and hop[1] == 565):
                kit.hop(sid, i, (x + 4, 544, x + 82, 588))                # Z24: cùng dải nhãn với ô lệnh -> chữ thẳng hàng
                _mau_chu(kit, sid, i, C['chu-mo'] if mo == j else C['chu'])
                dem['nhan'] += 1
        # mục Cài đặt đang mở ($940, ui_g4g.den_cai_dat): đèn mặt + đèn chữ
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and g('ReadVar') == '$940.0' and hop == (8, 522, 86, 70)):
            kit.dat_anh(sid, i, anh_nav[('cai-dat', 1)], states=[1])
            dem['den'] += 1
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and g('ReadVar') == '$940.0' and hop[1] == 565):
            kit.hop(sid, i, (12, 544, 90, 588))
            for st in (0, 1):
                kit.op('set_state', sid=sid, index=i, state=st, props={'FontColor': so(C['chu-mo'])})   # chữ xanh đen trên ô trắng
            dem['den'] += 1
        for j in range(7):
            x = 308 + 102 * j
            nut = _tim(kit, sid, lambda g, hop, sts, x=x: g('Type') == '1' and hop == (x, 522, 88, 70))
            if len(nut) != 1:
                raise K.LoiKit('màn %s: ô lệnh x=%d — thấy %d nút' % (sid, x, len(nut)))
            n_st = len(kit.el(sid, nut[0])[1])
            for st in range(n_st):
                kit.dat_anh(sid, nut[0], anh_lenh[(ICON_LENH[j], int(st >= 1))], states=[st])
            dem['lenh'] += 1
            for i in _tim(kit, sid, lambda g, hop, sts, x=x: g('Type') == '10' and g('SubType') == '6' and x <= hop[0] <= x + 8
                          and 540 <= hop[1] <= 552):
                _mau_chu(kit, sid, i, C['chu'])
                dem['nhan'] += 1
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and g('ReadVar') == '{Link2}1@W40060' and hop[1] == 527):
            x0 = 308 + int(round((88 - lw) / 2.0))
            kit.hop(sid, i, (x0, 526, x0 + lw, 526 + lh))             # trùng khít icon Lệnh gas (căn giữa, y + 4)
            kit.dat_anh(sid, i, anh_lua, states=[1])
            dem['den'] += 1
        for i in _tim(kit, sid, lambda g, hop, sts: g('Type') == '10' and g('SubType') == '2' and hop[2] <= 2 and hop[1] == 530):
            kit.op('set_state', sid=sid, index=i, props=dict({k_: so(C['vach']) for k_ in K.FILLK}, FontColor=so(C['vach'])))
    if dem['nav'] != 3 * len(MAN_DOCK) or dem['lenh'] != 7 * len(MAN_DOCK):
        raise K.LoiKit('dock: %r' % dem)
    dem['dai_tren'] = dai_tren(kit)
    return dem
