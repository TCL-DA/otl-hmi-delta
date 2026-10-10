# -*- coding: utf-8 -*-
"""Z38 (10/10/2026) — THANH GIAI ĐOẠN Sấy / Maillard / Phát triển trên màn vận hành (2) của chủ xưởng. Chủ máy gửi mẫu (thanh màu
3 đoạn + 'Sấy 04:10 · 48 % · Maillard 03:55 · 45 % · Phát triển 00:37'): "cái này đẹp nè, thêm vào dc chỗ nào dc không".
Soát ui-ux-pro-max: progress-indicators (tiến trình mẻ theo giai đoạn), color-not-only (mỗi đoạn có tên + giờ + %), number-tabular
(mm:ss hai chữ số), consistency (màu theme_otl: Sấy XANH DƯƠNG, Maillard NÂU, Phát triển ĐỎ — trùng dải giai đoạn màn thợ / làm nóng).
Chỗ đặt: đầu thẻ đồ thị (y 94..124), hàng chú giải lên y 126, đồ thị hạ xuống y 148 (trước 89). Ẩn với công nhân ($926.0 = 0).
Thanh Delta 3.1 không có nền trong suốt (thử 10/10: thanh trên phủ nền xám) -> 3 ĐÈN ẢNH chồng nhau, mỗi trạng thái k = đoạn
đặc dài k bước căn trái (PictureAlign 33), không trạng thái 0 = trống: đỏ (tới hiện tại) dưới, nâu (tới FCs), xanh (tới hết Sấy) trên."""
import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W

SID = '2'
LUA_PHA = K.HS + '/thu-nghiem/AP4/lua_pha.lua'
MACRO = '''#v28 Z38 thanh giai doan: phut + giay rang (W40068 / W40069 - 69 CHI la giay 0..59) + moc het Say / FCs sang $ cho Lua (lua_pha.lua)
$668 = {Link2}1@W40040
$694 = {Link2}1@W40068
$695 = {Link2}1@W40069
$696 = {Link2}1@W40074
$697 = {Link2}1@W40075
$698 = {Link2}1@W40077
$699 = {Link2}1@W40078
'''
X0, X1, Y0, Y1 = 52, 712, 94, 104
BUOC = 60
CO_CN = '$926.0'
CHU_GIAI = ('182', '183', '184', '185', '186', '187', '188', '189', '399', '404', '405', '406', '407', '408')


def _so_mau(hexm):
    h = K.mau(hexm).lstrip('#')
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


def _an_voi_tho(kit, i):
    kit.chen_khoa(SID, i, 'VisibleLink', 1)
    kit.chen_khoa(SID, i, 'VisibleVar', CO_CN)
    kit.chen_khoa(SID, i, 'VisibleCondition', 1)          # hiện khi cờ công nhân = 0


def _ve_doan(k, mau_hex):
    w = int(round((X1 - X0) * k / float(BUOC)))
    h = Y1 - Y0

    def ve(d, S):
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=3 * S, fill=mau_hex)
    return w, ve


def _den_doan(kit, dia_chi, mau_hex, ten):
    i = kit.them_den(SID, dia_chi)
    it = kit._item(SID, i)
    goc = it[1][1]
    while len(it[1]) < BUOC + 1:
        it[1].append(W.setk(goc, 'Value', len(it[1])))
    kit._dirty = True
    kit.hop(SID, i, (X0, Y0, X1, Y1))
    for k_ in range(1, BUOC + 1):
        w, ve = _ve_doan(k_, mau_hex)
        kit.dat_anh(SID, i, kit.mat_anh('pha-%s_%02d' % (ten, k_), w, Y1 - Y0, ve, nen='card'), can=33, states=[k_])
    _an_voi_tho(kit, i)
    return i


def _nhom(kit, x, en, vi, dia_phut, dia_giay, dia_pct, mau_so='ink'):
    """'Sấy 04:10 · 48 %' — nhãn thường + mm:ss đậm + '· nn %'. Trả x cuối."""
    y0, y1 = 107, 127
    rong_nhan = 76 if en != 'Maillard' else 64
    kit.them_chu(SID, (x, y0, x + rong_nhan, y1), en, vi, 'nhan', 'ink-2', 'r', hien=(CO_CN, 0))   # căn phải: nhãn sát số
    x += rong_nhan + 2
    for dia, w, s in ((dia_phut, 20, None), (None, 6, ':'), (dia_giay, 20, None)):
        if dia:
            i = kit.them_so(SID, (x, y0, x + w, y1), dia, 'nhan-dam', mau_so, 'c', so_nguyen=2, so_le=0)
            kit.op('set_prop', sid=SID, index=i, props={'LeadingZero': 1})
            _an_voi_tho(kit, i)
        else:
            kit.them_chu(SID, (x, y0, x + w, y1), s, s, 'nhan-dam', mau_so, 'c', hien=(CO_CN, 0))
        x += w
    if dia_pct:
        kit.them_chu(SID, (x + 2, y0, x + 12, y1), '·', '·', 'nhan', 'ink-2', 'c', hien=(CO_CN, 0))
        i = kit.them_so(SID, (x + 12, y0, x + 40, y1), dia_pct, 'nhan', 'ink-2', 'r', so_nguyen=3, so_le=0)
        _an_voi_tho(kit, i)
        kit.them_chu(SID, (x + 42, y0, x + 56, y1), '%', '%', 'nhan', 'ink-2', 'l', hien=(CO_CN, 0))
        x += 56
    return x


def dung(kit):
    import ui_g3 as G3
    kit.flush()
    # đồ thị hạ xuống, hàng chú giải lên 5 px — chừa dải y 94..124 cho thanh + nhãn
    i = kit.idx(SID, '77')
    if K.hop_cua(kit.el(SID, i)[0]) != (11, 89, 715, 505):
        raise K.LoiKit('màn 2: đồ thị 9.1 (pid 77) không ở chỗ cũ: %r' % (K.hop_cua(kit.el(SID, i)[0]),))
    kit.hop(SID, i, (11, 156, 715, 505))
    for pid in CHU_GIAI:
        j = kit.idx(SID, pid)
        x0, y0, x1, y1 = K.hop_cua(kit.el(SID, j)[0])
        kit.hop(SID, j, (x0, y0 + 3, x1, y1 + 3))     # soi LO41: sát hàng nhãn giai đoạn
    # rãnh xám nhạt (chép hình thẻ 2:9 như ui_dock), rồi 3 đèn đoạn: đỏ dưới, nâu, xanh trên
    r = kit.op('copy_element', sid=SID, index=kit.idx(SID, '9'), to_screen=SID, x=X0, y=Y0,
               props={'Width': X1 - X0, 'Height': Y1 - Y0, 'RoundRadius': 3, 'BorderColor': _so_mau(T.XAM_NHAT)})['to']['index']
    kit.op('set_state', sid=SID, index=r, props=dict({k_: _so_mau(T.XAM_NHAT) for k_ in K.FILLK}))
    _an_voi_tho(kit, r)
    _den_doan(kit, '$680', T.DO, 'do')
    _den_doan(kit, '$681', T.NAU, 'nau')
    _den_doan(kit, '$682', T.XANH, 'xanh')
    _nhom(kit, X0, 'Drying', 'Sấy', '$683', '$684', '$685')
    _nhom(kit, 300, 'Maillard', 'Maillard', '$686', '$687', '$688')
    _nhom(kit, 566, 'Dev.', 'Phát triển', '$689', '$690', None, mau_so='state-fault')
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    return {'thanh': '3 den x %d buoc' % BUOC, 'do_thi': '(11, 156, 715, 505)'}
