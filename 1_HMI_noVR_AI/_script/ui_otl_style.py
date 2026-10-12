# -*- coding: utf-8 -*-
"""Z28 (10/10/2026) — PHONG CÁCH OTL cho màn Cài đặt (1), Tài khoản (31), Preheat (14), Vận hành (2).
Chủ máy: "tiếp tục nâng cấp giao diện cài đặt bằng UI/UX pro max cho có chất riêng của OTL, đẹp lên" + "nâng cấp giao diện
preheat và giao diện operation luôn". Chốt (hỏi 10/10): công tắc I/O kiểu máy · phạm vi Cài đặt chính + Tài khoản (+ Preheat,
Vận hành) · bỏ mật khẩu admin Delta ở Xoá hồ sơ (PIN chủ xưởng là đủ).
Soát ui-ux-pro-max (Flat Design, 60-30-10, primary-action một nút chính mỗi thẻ, state-clarity, touch-target ≥ 56):
  · tiêu đề thẻ: VẠCH ĐỎ OTL 4 × 18 bên trái (chữ ký của bộ áo xám–đỏ–đen chủ máy chốt cho màn SELECT 02/10)
  · công tắc Off/On (1.5, 116 × 56) -> CÔNG TẮC I/O (IEC 60417: I = bật, O = tắt): rãnh xám + núm trái + 'O' / rãnh ĐỎ + núm phải
    + 'I' — không chữ nên đổi ngôn ngữ không lệch
  · nút ± (1.8 / 1.9) -> ô ĐEN NHÁM, dấu trắng đậm (đồng bộ ô dock)
  · nút hành động chính: Open preheat / Start preheat / Start batch -> ĐEN NHÁM; đang chạy (Stop preheat / Stop program) -> ĐỎ
  · nút đầu màn Cài đặt: Account / Web / Parameters -> icon khối đặc (người, khoá mở / đóng, thanh chỉnh)
  · thanh tiến trình preheat -> NÂU (tiến trình); bỏ Level 2 của Xoá hồ sơ / Xoá hết / Parameters."""
import icon_dock as ID
import theme_otl as T
import ui_kit_v28 as K
import ui_parts_v28 as P
from ui_kit_v28 import W

MAN = ('1', '31', '14', '2')
TRANG = '#FFFFFF'


def so(h):
    return T.so(h)


def _g(kit, sid, i, k_):
    return W.getk(kit.el(sid, i)[0], k_) or ''


def _hop(kit, sid, i):
    e = kit.el(sid, i)[0]
    return tuple(int(float(W.getk(e, k_) or 0)) for k_ in ('X', 'Y', 'Width', 'Height'))


def _chu_st(kit, sid, i):
    return [(W.getstr(s, 'wTextLen0') or '') for s in kit.el(sid, i)[1]]


def _to(kit, sid, i, mau_hex, chu=None):
    """Tô mặt (6 khoá FILLK) + màu viền (FontColor của hình 10.2) / màu chữ."""
    p = {k_: so(mau_hex) for k_ in K.FILLK}
    if chu is not None:
        p['FontColor'] = so(chu)
    kit.op('set_state', sid=sid, index=i, props=p)


# ------------------------------------------------------------------ mặt ảnh
def ve_io(w, h, bat):
    def ve(d, S):
        x0, y0, x1, y1 = 6, 8, w - 6, h - 8
        r = (y1 - y0) / 2.0
        if bat:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=T.DO)
        else:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill='#A1A1AA')
            d.rounded_rectangle([(x0 + 1.5) * S, (y0 + 1.5) * S, (x1 - 1.5) * S, (y1 - 1.5) * S], radius=(r - 1.5) * S, fill='#E4E4E7')
        cy = (y0 + y1) / 2.0
        kr = r - 4
        kx = (x1 - 4 - kr) if bat else (x0 + 4 + kr)
        if not bat:
            d.ellipse([(kx - kr - 1.2) * S, (cy - kr - 1.2) * S, (kx + kr + 1.2) * S, (cy + kr + 1.2) * S], fill='#A1A1AA')
        d.ellipse([(kx - kr) * S, (cy - kr) * S, (kx + kr) * S, (cy + kr) * S], fill=TRANG)
        if bat:                                                      # 'I' trắng bên trái
            mx = x0 + 4 + kr
            d.rounded_rectangle([(mx - 1.6) * S, (cy - 8) * S, (mx + 1.6) * S, (cy + 8) * S], radius=1.6 * S, fill=TRANG)
        else:                                                        # 'O' xám bên phải
            mx = x1 - 4 - kr
            d.ellipse([(mx - 7.5) * S, (cy - 7.5) * S, (mx + 7.5) * S, (cy + 7.5) * S], outline='#71717A', width=int(2.6 * S))
    return ve


def ve_nut(w, h, nen, icon=None, mau_icon=TRANG, co=24, x_icon=None, y_icon=None, cham=None):
    def ve(d, S):
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=6 * S, fill=nen)
        if icon:
            ic = ID.anh(icon, mau_icon, co, S)
            x = (w - co) / 2.0 if x_icon is None else x_icon
            y = (h - co) / 2.0 if y_icon is None else y_icon
            d._image.paste(ic, (int(x * S), int(y * S)), ic)
        if cham:
            cx, cy, r = cham
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=TRANG)
    return ve


def ve_tile_trang(w, h, icon, mau_icon, vien='#C9C9CF', day=1, y_icon=10):
    def ve(d, S):
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=6 * S, fill=vien)
        d.rounded_rectangle([day * S, day * S, w * S - 1 - day * S, h * S - 1 - day * S], radius=(6 - day) * S, fill=TRANG)
        ic = ID.anh(icon, mau_icon, 26, S)
        d._image.paste(ic, (int((w - 26) / 2.0 * S), int(y_icon * S)), ic)
    return ve


def ve_icon_nen(w, h, icon, nen, mau_icon=TRANG, co=None):
    co = co or min(w, h)

    def ve(d, S):
        d.rectangle([0, 0, w * S, h * S], fill=nen)
        ic = ID.anh(icon, mau_icon, co, S)
        d._image.paste(ic, (int((w - co) / 2.0 * S), int((h - co) / 2.0 * S)), ic)
    return ve


def ve_cham(w, h, nen):
    def ve(d, S):
        d.rectangle([0, 0, w * S, h * S], fill=nen)
        r = min(w, h) / 2.0 - 1
        d.ellipse([(w / 2.0 - r) * S, (h / 2.0 - r) * S, (w / 2.0 + r) * S, (h / 2.0 + r) * S], fill=TRANG)
    return ve


# ------------------------------------------------------------------ quy tắc
def vach_tieu_de(kit, sid):
    """Tiêu đề thẻ (chữ tĩnh 16 đậm sát góc trên trái của một thẻ trắng) -> vạch đỏ 4 × 18 + dời chữ phải 10 px."""
    kit.flush()
    the = []
    for i in range(kit.n(sid)):
        e, sts = kit.el(sid, i)
        if W.getk(e, 'Type') == '10' and W.getk(e, 'SubType') == '2' and sts:
            x, y, w, h = _hop(kit, sid, i)
            if w >= 150 and h >= 90 and (W.getk(sts[0], 'FgFillColor') or '') == str(so('#FFFFFF')):
                the.append((x, y, w, h))
    n = 0
    for i in range(kit.n(sid)):
        e, sts = kit.el(sid, i)
        if W.getk(e, 'Type') != '10' or W.getk(e, 'SubType') != '6' or not sts:
            continue
        if W.getk(sts[0], 'FontBold') != '1' or W.getk(sts[0], 'FontSize0') != '16' or not (W.getstr(sts[0], 'wTextLen0') or '').strip():
            continue
        x, y, w, h = _hop(kit, sid, i)
        if not any(10 <= x - tx <= 14 and 0 <= y - ty <= 12 for tx, ty, tw, th in the):
            continue
        if (W.getk(e, 'VisibleVar') or '') not in ('', 'None', '$954.0'):
            continue                                                   # chữ báo ẩn / hiện theo trạng thái — không phải tiêu đề
        cy = y + h / 2.0
        b = kit.op('copy_element', sid='2', index=kit.idx('2', '9'), to_screen=sid, x=x, y=int(round(cy - 9)),
                   props={'Width': 4, 'Height': 18})['to']['index']
        kit.op('set_prop', sid=sid, index=b, props={'RoundRadius': 2, 'RoundRadiusLTVar': 2, 'RoundRadiusRTVar': 2,
                                                    'RoundRadiusLBVar': 2, 'RoundRadiusRBVar': 2, 'antialiasing': 1})
        _to(kit, sid, b, T.DO, T.DO)
        kit.hop(sid, i, (x + 10, y, x + w, y + h))
        n += 1
    return n


def cong_tac_io(kit):
    """Mọi nút 1.5 hai trạng thái 'Off' / 'On' cỡ 116 × 56 (mọi màn) -> mặt công tắc I/O, bỏ chữ."""
    kit.flush()
    p0 = kit.mat_anh('io_0_116x56', 116, 56, ve_io(116, 56, False), nen='card')
    p1 = kit.mat_anh('io_1_116x56', 116, 56, ve_io(116, 56, True), nen='card')
    n = 0
    for s in range(0, 200):
        sid = str(s)
        try:
            cnt = kit.n(sid)
        except Exception:
            continue
        for i in range(cnt):
            e, sts = kit.el(sid, i)
            if W.getk(e, 'Type') == '1' and W.getk(e, 'SubType') == '5' and len(sts) == 2 and _hop(kit, sid, i)[2:] == (116, 56) \
                    and [W.getstr(st, 'wTextLen0') for st in sts] == ['Off', 'On']:
                kit.op('set_prop', sid=sid, index=i, props={'Style': 3})
                kit.dat_anh(sid, i, p0, states=[0])
                kit.dat_anh(sid, i, p1, states=[1])
                kit.text(sid, i, en='', vi='')
                n += 1
    return n


def nut_cong_tru(kit):
    """Mọi nút 1.8 (+) / 1.9 (−) 70 × 70. Z43 V7 (11/10, chủ máy bỏ màu đen): ô XÁM ĐÁ viền 2 px #78716C, dấu than đá.
    Góc bo lấy đúng màu nền bên dưới (thẻ trắng ở Cài đặt / Làm nóng, nền trang xám ở màn rang) — không lộ góc khác màu."""
    kit.flush()

    def ve_pm(icon):
        def ve(d, S):
            d.rounded_rectangle([0, 0, 70 * S - 1, 70 * S - 1], radius=6 * S, fill=T.DA_VIEN)
            d.rounded_rectangle([2 * S, 2 * S, 70 * S - 1 - 2 * S, 70 * S - 1 - 2 * S], radius=4 * S, fill=T.DA)
            ic = ID.anh(icon, T.CHU, 26, S)
            d._image.paste(ic, (int(22 * S), int(22 * S)), ic)
        return ve
    anh = {(dau, nen): kit.mat_anh('ct-v7_%s_70_%s' % (dau, nen), 70, 70, ve_pm(dau), nen=nen)
           for dau in ('cong', 'tru') for nen in ('card', 'page')}
    n = 0
    for s in range(0, 200):
        sid = str(s)
        try:
            cnt = kit.n(sid)
        except Exception:
            continue
        the = [_hop(kit, sid, j) for j in range(cnt) if _g(kit, sid, j, 'Type') == '10' and _g(kit, sid, j, 'SubType') == '2'
               and (W.getk(kit.el(sid, j)[1][0], 'FgFillColor') if kit.el(sid, j)[1] else '') == str(so(K.mau('card')))]
        for i in range(cnt):
            e = kit.el(sid, i)[0]
            if W.getk(e, 'Type') == '1' and W.getk(e, 'SubType') in ('8', '9') and _hop(kit, sid, i)[2:] == (70, 70):
                x, y, w, h = _hop(kit, sid, i)
                tren_the = any(tx <= x and ty <= y and x + w <= tx + tw and y + h <= ty + th for tx, ty, tw, th in the)
                kit.dat_anh(sid, i, anh[('cong' if W.getk(e, 'SubType') == '8' else 'tru', 'card' if tren_the else 'page')])
                n += 1
    return n


def man_cai_dat(kit):
    """Màn 1: nút Open preheat chính (ĐỎ + lửa trắng — Z43 V7, trước: đen nhám), nút đầu màn icon khối đặc, bỏ Level của Parameters."""
    kit.flush()
    sid = '1'
    dem = 0
    for i in range(kit.n(sid)):
        x, y, w, h = _hop(kit, sid, i)
        ty = _g(kit, sid, i, 'Type') + '.' + _g(kit, sid, i, 'SubType')
        go = _g(kit, sid, i, 'GoToScreenID')
        if ty == '1.10' and go == '14' and (w, h) == (302, 56):                    # Open preheat
            kit.dat_anh(sid, i, kit.mat_anh('nut-chinh_preheat_302x56', 302, 56,
                                            ve_nut(302, 56, T.DO, 'lua-dac', TRANG, 24, x_icon=16), nen='card'))   # Z43 V7: nút chính ĐỎ
            dem += 1
        elif ty == '10.6' and _chu_st(kit, sid, i) == ['Open preheat']:
            kit.op('set_state', sid=sid, index=i, props={'FontColor': so(TRANG), 'FontBold': 1})
        elif ty == '1.10' and go == T_TK and (w, h) == (70, 70):                    # Account
            kit.dat_anh(sid, i, kit.mat_anh('dau-tk_70', 70, 70, ve_tile_trang(70, 70, 'nguoi', T.DEN), nen='page'))
            dem += 1
        elif ty == '1.5' and _g(kit, sid, i, 'WriteVar') == '$M1500' and (w, h) == (70, 70):     # Web: mở / khoá
            kit.dat_anh(sid, i, kit.mat_anh('dau-web_0_70', 70, 70, ve_tile_trang(70, 70, 'khoa-mo', T.DEN), nen='page'), states=[0])
            kit.dat_anh(sid, i, kit.mat_anh('dau-web_1_70', 70, 70, ve_tile_trang(70, 70, 'khoa-dong', T.DO, vien=T.DO, day=3),
                                            nen='page'), states=[1])
            dem += 1
        elif ty == '1.10' and go == '5':                                           # Parameters
            kit.dat_anh(sid, i, kit.mat_anh('dau-ts_%dx%d' % (w, h), w, h, ve_tile_trang(w, h, 'tham-so', T.DEN), nen='page'))
            kit.op('set_prop', sid=sid, index=i, props={'Level': 0})                # PIN chủ xưởng là đủ (chốt 10/10)
            dem += 1
    return dem


T_TK = '31'


def man_preheat(kit):
    """Màn 14: Start preheat (ĐỎ — Z43 V7) / Stop preheat (ĐỎ ĐẬM), chữ trắng; thanh tiến trình nâu."""
    kit.flush()
    sid = '14'
    dem = 0
    for i in range(kit.n(sid)):
        ty = _g(kit, sid, i, 'Type') + '.' + _g(kit, sid, i, 'SubType')
        if ty == '1.5' and _chu_st(kit, sid, i) == ['Start preheat', 'Stop preheat']:
            x, y, w, h = _hop(kit, sid, i)
            kit.dat_anh(sid, i, kit.mat_anh('nut-chinh_ph0_%dx%d' % (w, h), w, h, ve_nut(w, h, T.DO), nen='card'), states=[0])        # Z43 V7: nút chính ĐỎ
            kit.dat_anh(sid, i, kit.mat_anh('nut-chinh_ph1_%dx%d' % (w, h), w, h, ve_nut(w, h, T.DO_DAM), nen='card'), states=[1])
            for st in (0, 1):
                kit.op('set_state', sid=sid, index=i, state=st, props={'FontColor': so(TRANG)})
            dem += 1
        elif ty == '3.1':
            kit.op('set_state', sid=sid, index=i, props={'FgColor': so(T.NAU), 'FgFillColor': so(T.NAU), 'FgFillStopColor0': so(T.NAU),
                                                         'FgFillStopColor1': so(T.NAU)})
            dem += 1
    return dem


def man_van_hanh(kit):
    """Màn 2: Start batch ĐỎ (Z43 V7, trước: đen nhám), đang chạy (Stop program) ĐỎ ĐẬM; mọi lớp chữ / đèn đè lên nút đổi màu theo."""
    kit.flush()
    sid = '2'
    i = kit.idx(sid, '10')
    x, y, w, h = _hop(kit, sid, i)
    # mặt nút đổi theo ô LỆNH W40151, còn chữ / icon đổi theo trạng thái MẺ W40001 (soi LO29: đang chạy mà mặt vẫn đen, ô icon
    # dừng đỏ -> loang lổ). Mặt nút luôn đen nhám; lớp ĐỎ là đèn đọc W40001 đặt ngay trên mặt nút, dưới chữ / icon (đèn không chặn chạm).
    den = kit.mat_anh('start2_0_%dx%d' % (w, h), w, h, ve_nut(w, h, T.DO), nen='card')       # Z43 V7: mặt nút chính ĐỎ (bỏ đen)
    kit.dat_anh(sid, i, den, states=[0])
    kit.dat_anh(sid, i, den, states=[1])
    lop = kit.them_den(sid, '{Link2}1@W40001')
    kit.hop(sid, lop, (x, y, x + w, y + h))
    kit.op('set_prop', sid=sid, index=lop, props={'Style': 3})
    kit.dat_anh(sid, lop, kit.mat_anh('start2_1_%dx%d' % (w, h), w, h, ve_nut(w, h, T.DO_DAM), nen='card'), states=[1])   # đang chạy: đỏ đậm
    kit.text(sid, lop, en='', vi='')
    kit.flush()
    duoi = [W.getk(kit.el(sid, k_)[0], 'nPartsID') for k_ in range(kit.idx(sid, '10') + 1)]
    kit.lop(sid, duoi + [kit.pid(sid, kit.n(sid) - 1)])
    for pid in ('237', '236'):                                                    # nhãn trên + dòng hậu quả: chữ trắng
        j = kit.idx(sid, pid)
        for st in (0, 1):
            kit.op('set_state', sid=sid, index=j, state=st, props={'FontColor': so(TRANG)})
    for pid in ('238', '241', '242'):                                             # chữ mặt đặc (che / báo) trên mặt nút lúc rảnh
        _to(kit, sid, kit.idx(sid, pid), T.DO, TRANG)
    j = kit.idx(sid, '239')                                                       # chấm hậu quả (đang chạy -> trên nền đỏ)
    x2, y2, w2, h2 = _hop(kit, sid, j)
    kit.dat_anh(sid, j, kit.mat_anh('start2-cham_%dx%d' % (w2, h2), w2, h2, ve_cham(w2, h2, T.DO_DAM), nen=T.DO_DAM), states=[1])
    j = kit.idx(sid, '400')                                                       # icon chạy / dừng
    x2, y2, w2, h2 = _hop(kit, sid, j)
    kit.dat_anh(sid, j, kit.mat_anh('start2-chay_%d' % w2, w2, h2, ve_icon_nen(w2, h2, 'chay', T.DO), nen=T.DO), states=[0])
    kit.dat_anh(sid, j, kit.mat_anh('start2-dung_%d' % w2, w2, h2, ve_icon_nen(w2, h2, 'dung', T.DO_DAM, co=w2 - 4), nen=T.DO_DAM), states=[1])
    j = kit.idx(sid, '403')                                                       # ổ khoá (chưa có hồ sơ)
    x2, y2, w2, h2 = _hop(kit, sid, j)
    kit.dat_anh(sid, j, kit.mat_anh('start2-khoa_%d' % w2, w2, h2, ve_icon_nen(w2, h2, 'khoa-dong', T.DO), nen=T.DO), states=[1])
    return 1


def bo_level_xoa(kit):
    """Xoá hồ sơ (8) / Xoá hết (11) trên màn hồ sơ: bỏ Level 2 (hộp Login Delta) — PIN chủ xưởng là đủ; chú thích bỏ."""
    kit.flush()
    n = 0
    for sid in ('6', '12', '13'):
        for i in range(kit.n(sid)):
            e, sts = kit.el(sid, i)
            if W.getk(e, 'GoToScreenID') in ('8', '11') and W.getk(e, 'Level') not in (None, '', '0'):
                kit.op('set_prop', sid=sid, index=i, props={'Level': 0})
                n += 1
            if W.getk(e, 'Type') == '10' and sts and (W.getstr(sts[0], 'wTextLen0') or '').startswith('Delete asks for admin'):
                kit.text(sid, i, en='', vi='')
    return n


def icon_xoa_khi_mo(kit):
    """Z45 (11/10/2026, soát màn hồ sơ trên bộ mô phỏng): đèn khoá giữa nút Xoá hồ sơ / Xoá hết chỉ có ảnh ở trạng thái KHOÁ -> lúc
    không khoá giữa 'Delete' và 'profile' / 'all' là một khoảng trống, trông như nút hỏng. Trạng thái mở mang icon THÙNG RÁC cùng cỡ:
    nút luôn đủ ba tầng chữ – hình – chữ, khoá thì đổi thành ổ khoá (state-clarity, icon-style-consistent)."""
    kit.flush()
    n = 0
    for sid in ('6', '12', '13'):
        nut = [_hop(kit, sid, i) for i in range(kit.n(sid)) if _g(kit, sid, i, 'GoToScreenID') in ('8', '11')]
        for i in range(kit.n(sid)):
            x, y, w, h = _hop(kit, sid, i)
            e, sts = kit.el(sid, i)
            if (w, h) != (24, 24) or W.getk(e, 'Type') != '2' or len(sts) != 2:
                continue
            if not any(bx <= x and x + w <= bx + bw and by <= y and y + h <= by + bh for bx, by, bw, bh in nut):
                continue
            khi = [st for st in (0, 1) if (W.getk(sts[st], 'Picture Name') or '') not in ('', b'')]
            if len(khi) != 1:
                continue                                                   # đã có ảnh cả hai trạng thái (chạy lại) -> bỏ qua
            kit.dat_anh(sid, i, kit.icon('xoa', 24, 'muc', 'card'), states=[1 - khi[0]])
            n += 1
    if n not in (0, 6):
        raise K.LoiKit('Z45: mong 6 đèn khoá nút Xoá (2 nút × 3 trang hồ sơ), gặp %d' % n)
    return n


def dung(kit):
    # Z43 (11/10/2026): BỎ vạch đỏ 4 × 18 trước tiêu đề thẻ — chủ máy cấm tuyệt đối vạch / dải màu trang trí ở mép (hàm giữ lại để tra)
    dem = {'vach_tieu_de': 0,
           'cong_tac_io': cong_tac_io(kit), 'nut_cong_tru': nut_cong_tru(kit), 'man_cai_dat': man_cai_dat(kit),
           'man_preheat': man_preheat(kit), 'man_van_hanh': man_van_hanh(kit), 'bo_level_xoa': bo_level_xoa(kit),
           'icon_xoa_khi_mo': icon_xoa_khi_mo(kit)}
    return dem
