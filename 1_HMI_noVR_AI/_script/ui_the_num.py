# -*- coding: utf-8 -*-
"""Z63 (20/10/2026) — THẺ RỘNG KHI THEO NÚM VẶN (màn 2, cột phải). Chủ máy soi web 6081 sau khi bật núm vặn ở màn 36: "ủa xấu v,
có cách nào đẹp chỗ này hơn không" — nút ± ẩn (Z55, LO89) để lại hai ô xám trống hai bên thẻ 116 px. Chủ máy chọn
"Thẻ rộng + thước" (ui-ux-pro-max: information-not-data, analog-indicator, pointer-not-bar — Hollifield HPHMI p10/p15).

Khi theo núm (bit $460 do Lua cauHinh tính), mỗi hàng Gas / Gió / Trống hiện MỘT thẻ rộng 732..1016 × 66 phủ lên thẻ hẹp:
    Gas                               Núm vặn | PC | Tự động      <- nhãn nguồn: đèn 3 trạng thái đọc THẲNG W40015 như đèn Tay / PC
                                                                     (soi mô phỏng 20/10: Lua đọc $14 thì bộ mô phỏng không thấy W40015)
    40 %      ▼ thước 0 · 50 · 100                                <- số lớn + kim = MỨC RA VAN W40067 (gasPercent × 10)
⛔ Số lớn KHÔNG đọc $M36: theo núm thì firmware lấy số từ núm (AnalogConfig.h) và KHÔNG ghi ngược về $M36 — số $M36 trên thẻ
hẹp lúc đó là số đặt CŨ, không tác dụng (soi 20/10: thẻ hẹp hiện 'Gas 40 %' mà van ra 5 %). Thước chỉ có MỘT kim: máy không có
ô 'vị trí núm' tách khỏi mức ra — gasPercent / airflowPercent / drumPercent (W40067 / W40065 / W40066) chính là số đó.
Hàng Trống giữ 'Thực n rpm' (biến tần W40085) ở dòng trên. Hàng Gió nhường cho Áp hút ($930 = 1) như cũ: thẻ rộng chỉ hiện khi
núm VÀ không áp hút ($460.2).

Thứ tự lớp: cả nhóm xếp NGAY DƯỚI lớp che công nhân ($926.0, 732..1016 × 148..374) — công nhân vẫn chỉ thấy thanh mức.
Nhãn 'Núm' cũ (Z55, ba ô 10.6 $460.0 / $460.1 nằm GIỮA thẻ hẹp, còn đè lên lớp che công nhân) bỏ — nhãn nguồn của thẻ rộng thay.
Lớp khoá viền đứt ± gas ($913.0, Z39) chuyển sang $460.6 = $913 VÀ KHÔNG theo núm (theo núm thì ± đã ẩn, khung khoá nằm trên thẻ rộng).
Ô mới: $468 / $469 / $470 kim gas / gió / trống (0..20), $472 / $473 / $474 bản chép W40067 / W40065 / W40066 — vùng $440..$499
trống (board ghi $0..$439), quét ZOOM99 20/10: không phần tử / macro / Lua nào dùng.
⛔ Lua KHÔNG đọc mức ra qua ô trùng W400nn = $(nn−1): đúng trên panel thật (đo 10/10) nhưng bộ mô phỏng giữ W / $ riêng kể cả khi có
board ảo (soi 20/10: W40065 = 550, $64 = 0) -> không kiểm được. Chép bằng macro đồng hồ như Z38 ($915 = W40069): 4 dòng, 487 -> 491 / 512.

    python ui_the_num.py <bản ZOOM vào.dpa> <bản ZOOM ra.dpa>        (bước nhanh trên bản đã dựng; ui_zoom.lam gọi sau Z62)"""
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

SID = '2'
X0, X1, CAO = 732, 1016, 66
HANG = (('gas', 148), ('gio', 228), ('trong', 308))
BIT = {'gas': '$460.0', 'gio': '$460.2', 'trong': '$460.1'}
O_KIM = {'gas': 468, 'gio': 469, 'trong': 470}
DOC_NGUON = '{Link2}1@W40015'                # 0 núm vặn / tay · 1 PC · 2 tự động (Z39 đo: AUTO -> 2)
BIT_KHOA_GAS = '$460.6'
BUOC = 20                                   # 21 nấc: 0..100 % bước 5 % (bằng bước nút ±)
DOC = {'gas': '{Link2}1@W40067', 'gio': '{Link2}1@W40065', 'trong': '{Link2}1@W40066'}
TEN = {'gas': 'Gas', 'gio': 'Gió', 'trong': 'Trống'}
NGUON = (('Knob', 'Núm vặn'), ('PC', 'PC'), ('Auto', 'Tự động'))
# toạ độ trong thẻ (dx từ X0, dy từ đỉnh hàng)
HOP_TEN = (12, 2)                           # nhãn tên giữ cỡ của nhãn cũ, y như thẻ hẹp (đỉnh + 2)
HOP_SO = (10, 22, 74, 62)                   # số lớn 32 đậm, căn phải
HOP_PT = (76, 38, 96, 58)                   # '%' — chân chữ ngang chân số lớn
HOP_THUOC = (104, 24, 272, 62)              # ảnh thước 168 × 38
HOP_NGUON = (184, 2, 272, 22)               # nhãn nguồn căn phải, mép phải = mép phải thước (1004)
HOP_THUC = ((80, 3, 126, 22), (126, 3, 148, 22), (154, 3, 188, 22))    # 'Thực' · số rpm · 'rpm' (hàng Trống; khe số–rpm 6 px:
#                                                                          soi mô phỏng 20/10 khe 2 px ra '29rpm' dính)
MAU_CHU, MAU_PHU = 3948612, 5133143         # #44403C than đá · #57534E chữ phụ (đọc từ thẻ cũ)
LUA_CU = '    wr(460, (num and 1 or 0) + (numTrong and 2 or 0))\n'
LUA_MOI = '''    -- Z63 (20/10): bit2 the rong Gio (num VA khong ap hut) · bit6 khung khoa +/- gas ($913) chi khi KHONG theo num
    wr(460, (num and 1 or 0) + (numTrong and 2 or 0) + ((num and rd(930) % 2 == 0) and 4 or 0)
            + ((rd(913) % 2 == 1 and not num) and 64 or 0))
    -- Z63: kim thuoc the rong 0..20 (buoc 5 %) theo MUC RA x10 (macro dong ho chep W40067 / W40065 / W40066 -> $472 / $473 / $474)
    local function kimZ63(v) local k = math.floor((v + 25) / 50); if k > 20 then k = 20 end; return k end
    wr(468, kimZ63(rd(472))); wr(469, kimZ63(rd(473))); wr(470, kimZ63(rd(474)))
'''
MACRO = '''#v28 Z63 (20/10): chep muc ra gas / gio / trong (x10) cho Lua tinh kim thuoc the rong
$472 = {Link2}1@W40067
$473 = {Link2}1@W40065
$474 = {Link2}1@W40066
'''
O_CHEP = (472, 473, 474)
FONT = {0: 'C:/Windows/Fonts/NotoSans-Regular.ttf', 1: 'C:/Windows/Fonts/NotoSans-Bold.ttf'}


def _hop(e):
    x, y = int(float(W.getk(e, 'X') or 0)), int(float(W.getk(e, 'Y') or 0))
    return x, y, x + int(float(W.getk(e, 'Width') or 0)), y + int(float(W.getk(e, 'Height') or 0))


def _kieu(e):
    return '%s.%s' % (W.getk(e, 'Type'), W.getk(e, 'SubType'))


def _chu(sts):
    return (W.getstr(bytes(sts[0]), 'wTextLen1') or '').strip() if sts else ''


def _tim(kit, dk):
    kit.flush()
    return [i for i in range(kit.n(SID)) if dk(kit.el(SID, i)[0], kit.el(SID, i)[1])]


def _mot(kit, ten, dk):
    ra = _tim(kit, dk)
    if len(ra) != 1:
        raise K.LoiKit('Z63 màn 2: %s — thấy %d phần tử' % (ten, len(ra)))
    return kit.pid(SID, ra[0])


def _mau(kit):
    """Mẫu (nPartsID) tìm theo ĐẶC ĐIỂM của thẻ hẹp Z61 để lại — không theo số thứ tự."""
    v = lambda e: W.getk(e, 'VisibleVar') or ''                                    # noqa: E731
    m = {
        'ngoai': _mot(kit, 'viền thẻ Gas', lambda e, s: _kieu(e) == '10.2' and _hop(e) == (816, 148, 932, 214)),
        'trong': _mot(kit, 'mặt thẻ Gas', lambda e, s: _kieu(e) == '10.2' and _hop(e) == (817, 149, 931, 213)),
        'so': _mot(kit, 'ô Thực gas W40067', lambda e, s: _kieu(e) == '5.1' and W.getk(e, 'ReadVar') == DOC['gas']),
        'pt': _mot(kit, "'%' thẻ Gas", lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (904, 172) and _chu(s) == '%'),
        'den': _mot(kit, 'đèn Tay / PC W40015', lambda e, s: _kieu(e) == '2.1' and W.getk(e, 'ReadVar') == '{Link2}1@W40015'),
        'thuc': _mot(kit, "'Thực' thẻ Trống", lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (817, 354)),
        'rpm_so': _mot(kit, 'ô rpm W40085', lambda e, s: _kieu(e) == '5.1' and W.getk(e, 'ReadVar') == '{Link2}1@W40085'),
        'rpm': _mot(kit, "'rpm'", lambda e, s: _kieu(e) == '10.6' and _chu(s) == 'rpm'),
    }
    for r, (x, y) in (('gas', (824, 150)), ('gio', (824, 230)), ('trong', (824, 310))):
        m['ten_' + r] = _mot(kit, 'nhãn %s' % TEN[r], lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (x, y) and
                             _chu(s) == TEN[r] and v(e) in ('', 'None', '$930.0'))
    return m


def _hien(kit, i, bit):
    for k_, v_ in (('VisibleLink', 1), ('VisibleVar', bit), ('VisibleCondition', 0)):     # 0 -> hiện khi bit = 1 (đo AP2)
        kit.chen_khoa(SID, i, k_, v_)


def _chep(kit, pid, hop, bit):
    x0, y0, x1, y1 = hop
    i = kit.op('copy_element', sid=SID, index=kit.idx(SID, pid), to_screen=SID, x=x0, y=y0,
               props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
    _hien(kit, i, bit)
    return i


def _den(kit, pid_mau, hop, dia_chi, so_trang_thai, bit):
    """Đèn word nhiều trạng thái chép từ đèn Tay / PC (W40015): đọc dia_chi, thêm trạng thái đủ so_trang_thai (Value = k)."""
    i = _chep(kit, pid_mau, hop, bit)
    kit.dat_doc(SID, i, dia_chi)
    it = kit._item(SID, i)
    goc = it[1][0]
    while len(it[1]) < so_trang_thai:
        it[1].append(W.setk(goc, 'Value', len(it[1])))
    del it[1][so_trang_thai:]
    kit._dirty = True
    for st in range(so_trang_thai):
        kit.op('set_state', sid=SID, index=i, state=st, props=dict({k_: 16777215 for k_ in K.FILLK}, Twinkles=0))
    return i


def _ve_thuoc(k):
    """Thước 168 × 38: kim ▼ than đá trên rãnh 0..100 %, phần đã chạy xám đá, vạch 0/25/50/75/100, số 0 · 50 · 100 cỡ 12.
    Phẳng, không bóng / dải màu (luật chủ máy); xám cho giá trị bình thường (color-for-abnormal-only)."""
    from PIL import ImageFont
    w = HOP_THUOC[2] - HOP_THUOC[0]
    a, b, r0, r1 = 12, w - 12, 16, 21                    # rãnh x a..b, y r0..r1

    def ve(d, S):
        d.rounded_rectangle([a * S, r0 * S, b * S, r1 * S], radius=2.5 * S, fill='#E7E5E4', outline='#A8A29E', width=S)
        xv = a + (b - a) * k / float(BUOC)
        if k:
            d.rounded_rectangle([a * S, r0 * S, xv * S, r1 * S], radius=2.5 * S, fill='#78716C')
        for t in range(5):
            xt = a + (b - a) * t / 4.0
            d.rectangle([(xt - 0.5) * S, (r1 + 1) * S, (xt + 0.5) * S, (r1 + (5 if t % 2 == 0 else 3)) * S], fill='#A8A29E')
        f = ImageFont.truetype(FONT[0], 12 * S)
        for t, s in ((0, '0'), (2, '50'), (4, '100')):
            d.text(((a + (b - a) * t / 4.0) * S, 37 * S), s, font=f, fill='#57534E', anchor='ms')
        d.polygon([((xv - 6) * S, 4 * S), ((xv + 6) * S, 4 * S), (xv * S, (r0 - 1) * S)], fill='#44403C')
    return w, ve


def _thuoc(kit, pid_mau, hop, dia_chi, bit):
    i = _den(kit, pid_mau, hop, dia_chi, BUOC + 1, bit)
    for st in range(BUOC + 1):
        kit.text(SID, i, en='', vi='', state=st)
        w, ve = _ve_thuoc(st)
        kit.dat_anh(SID, i, kit.mat_anh('z63-thuoc_%02d_%dx%d' % (st, w, hop[3] - hop[1]), w, hop[3] - hop[1], ve, nen='#FFFFFF'),
                    states=[st])
    return i


def _the(kit, m, r, y0):
    """Một thẻ rộng: trả danh sách nPartsID theo thứ tự vẽ (dưới -> trên)."""
    bit = BIT[r]
    o = lambda h: (X0 + h[0], y0 + h[1], X0 + h[2], y0 + h[3])                     # noqa: E731
    moi = [_chep(kit, m['ngoai'], (X0, y0, X1, y0 + CAO), bit),
           _chep(kit, m['trong'], (X0 + 1, y0 + 1, X1 - 1, y0 + CAO - 1), bit)]
    e = kit.el(SID, kit.idx(SID, m['ten_' + r]))[0]
    w, h = _hop(e)[2] - _hop(e)[0], _hop(e)[3] - _hop(e)[1]
    moi.append(_chep(kit, m['ten_' + r], (X0 + HOP_TEN[0], y0 + HOP_TEN[1], X0 + HOP_TEN[0] + w, y0 + HOP_TEN[1] + h), bit))
    i = _chep(kit, m['so'], o(HOP_SO), bit)
    kit.dat_doc(SID, i, DOC[r])
    kit.op('set_state', sid=SID, index=i, props={'FontSize0': 32, 'FontSize1': 32, 'FontBold': 1, 'FontColor': MAU_CHU,
                                                  'FontAlign': K.CAN['r']})
    moi.append(i)
    moi.append(_chep(kit, m['pt'], o(HOP_PT), bit))
    moi.append(_thuoc(kit, m['den'], o(HOP_THUOC), '$%d' % O_KIM[r], bit))
    i = _den(kit, m['den'], o(HOP_NGUON), DOC_NGUON, len(NGUON), bit)
    for st, (en, vi) in enumerate(NGUON):
        kit.text(SID, i, en=en, vi=vi, state=st)
        kit.op('set_state', sid=SID, index=i, state=st, props={'FontSize0': 16, 'FontSize1': 16, 'FontBold': 0,
                                                                'FontColor': MAU_CHU, 'FontAlign': K.CAN['r']})
    moi.append(i)
    if r == 'trong':
        for pid, hh in zip((m['thuc'], m['rpm_so'], m['rpm']), HOP_THUC):
            moi.append(_chep(kit, pid, o(hh), bit))
    kit.flush()
    return [kit.pid(SID, j) if isinstance(j, int) else j for j in moi]


def _kiem_chu(kit):
    """Chữ dài nhất phải vừa hộp (cỡ 16, vẽ lúc chạy, cận trên)."""
    rong = HOP_NGUON[2] - HOP_NGUON[0]
    for en, vi in NGUON:
        for s in (en, vi):
            if K.rong_chu(s, 16, 0, tran=True) > rong:
                raise K.LoiKit('Z63: nhãn nguồn %r rộng hơn hộp %d px' % (s, rong))
    if HOP_THUC[2][2] > HOP_NGUON[0] + rong - max(K.rong_chu(s, 16, 0, tran=True) for p in NGUON for s in p) - 8:
        raise K.LoiKit('Z63: cụm Thực rpm chạm nhãn nguồn')


def _lua(kit):
    import ui_g4h as G4H
    kit.flush()
    a, b = G4H._khoi(kit.ini, 'LuaData')
    s = G4H.kiem_lua_khoi(bytes(kit.ini[a:b])).decode('utf-8')
    if s.count(LUA_CU) != 1:
        raise K.LoiKit('Z63 Lua: không khớp đúng một dòng wr(460) của Z55')
    s = s.replace(LUA_CU, LUA_MOI)
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), s.encode('utf-8')) + kit.ini[b:]
    kit.flush()


def _xep(kit, moi):
    """Nhóm mới xuống NGAY DƯỚI lớp che công nhân (10.2 $926.0 phủ 732..1016 × 148..374, lớp ngoài = chỉ số nhỏ hơn)."""
    kit.flush()
    items = W.elements_of(kit.ini, SID)
    pid = [W.getk(bytes(e), 'nPartsID') for e, _ in items]
    che = [k for k, (e, _) in enumerate(items) if _kieu(bytes(e)) == '10.2' and _hop(bytes(e)) == (732, 148, 1016, 374)
           and W.getk(bytes(e), 'VisibleVar') == '$926.0']
    if len(che) != 1:
        raise K.LoiKit('Z63: lớp che công nhân viền ngoài — thấy %d' % len(che))
    nhom = [items[pid.index(p)] for p in moi]
    con = [(it, p) for it, p in zip(items, pid) if p not in moi]
    vt = [p for _, p in con].index(pid[che[0]])
    ra = [it for it, _ in con[:vt]] + nhom + [it for it, _ in con[vt:]]
    kit.ini = W._rebuild_screen(kit.ini, SID, ra)
    kit.log.append(('lop', {'sid': SID, 'z63': len(moi)}))


def _gac(kit, moi):
    """Sau khi xếp: mọi phần tử nằm TRÊN nhóm mới mà đè vùng thẻ rộng phải là lớp công nhân ($926.0) hoặc khung khoá $460.6."""
    kit.flush()
    items = [(bytes(e), sts) for e, sts in W.elements_of(kit.ini, SID)]
    pid = [W.getk(e, 'nPartsID') for e, _ in items]
    cuoi = max(pid.index(p) for p in moi)
    for k, (e, _) in enumerate(items[cuoi + 1:], cuoi + 1):
        x0, y0, x1, y1 = _hop(e)
        if x0 < X1 and x1 > X0 and y0 < 374 and y1 > 148 and (W.getk(e, 'VisibleVar') or '') not in ('$926.0', BIT_KHOA_GAS):
            raise K.LoiKit('Z63: phần tử %s (pid %s, %s) đè lên thẻ rộng mà không ẩn theo công nhân' % (k, pid[k], _kieu(e)))
    for r, _ in HANG:
        n = sum(1 for e, _ in items if W.getk(e, 'VisibleVar') == BIT[r])
        if n != (10 if r == 'trong' else 7):
            raise K.LoiKit('Z63: thẻ %s có %d phần tử theo %s' % (r, n, BIT[r]))


def dung(kit):
    kit.flush()
    if _tim(kit, lambda e, s: W.getk(e, 'VisibleVar') == BIT['gio']):
        return {'da_co': True}
    import re
    dung_roi = [o for o in tuple(O_KIM.values()) + O_CHEP if re.search(rb'\$%d(?![0-9])' % o, bytes(kit.ini))]
    if dung_roi:
        raise K.LoiKit('Z63: ô %s đã có chỗ dùng — chọn ô khác' % dung_roi)
    _kiem_chu(kit)
    m = _mau(kit)
    moi = []
    for r, y0 in HANG:
        moi += _the(kit, m, r, y0)
    # nhãn 'Núm' cũ của Z55 (giữa thẻ hẹp; nằm TRÊN lớp che công nhân) -> bỏ, nhãn nguồn thẻ rộng thay
    cu = _tim(kit, lambda e, s: _kieu(e) == '10.6' and W.getk(e, 'VisibleVar') in ('$460.0', '$460.1') and _chu(s) == 'Núm')
    if len(cu) != 3:
        raise K.LoiKit("Z63: chờ 3 nhãn 'Núm' của Z55, thấy %d" % len(cu))
    for i in sorted(cu, reverse=True):
        kit.op('delete_element', sid=SID, index=i)
    khoa = _tim(kit, lambda e, s: _kieu(e) == '2.1' and W.getk(e, 'VisibleVar') == '$913.0')
    if len(khoa) != 2:
        raise K.LoiKit('Z63: chờ 2 khung khoá ± gas ($913.0), thấy %d' % len(khoa))
    for i in khoa:
        kit.chen_khoa(SID, i, 'VisibleVar', BIT_KHOA_GAS)
    import ui_g3 as G3
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    _lua(kit)
    _xep(kit, moi)
    _gac(kit, moi)
    return {'phan_tu_moi': len(moi), 'bo_nhan_num': len(cu), 'khung_khoa': len(khoa)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    K.dung_font('Noto Sans')
    k_ = K.Kit28(src=sys.argv[1], kiem_nguon=False)
    print('Z63 the rong theo num: %s' % dung(k_))
    print(k_.save(sys.argv[2]))
