# -*- coding: utf-8 -*-
"""Z35 (10/10/2026) — MÀN LÀM NÓNG LỒNG (Preheat, màn 14) sinh động hơn. Chủ máy (ảnh web 6081): "dùng UI/UX promax skill nâng
cấp giao diện này lên cho sinh động". Soát ui-ux-pro-max:
  · progress-indicators / multi-step-progress: thanh mảnh trắng 0 % -> THANH NHIỆT 10 Ô (nâu, ô đang lên đỏ, đủ 10 ô xanh) và
    dải 3 bước Mồi lửa -> Làm nóng -> Sẵn sàng (đang ở = đỏ có số, đã qua = nâu có dấu tích, chưa tới = xám rỗng)
  · Performance vs Target (chart): số BT lớn giữ nguyên làm KPI; thanh ô so với đích
  · color-not-only: mỗi trạng thái có hình + chữ (không chỉ đổi màu) · empty space: góc dưới phải trống -> thẻ "Tiến trình"
  · icon cùng bộ khối đặc của dock (icon_dock 'lua-dac'), bảng màu theme_otl: đỏ = đang chạy, nâu = đã qua, xanh = đạt
Ô nhớ (macro đồng hồ tính qua ô tạm $897 / $896 rồi chép một lần — gán tạm 0 làm panel thật nhấp nháy):
  $898 % làm nóng (BT - 30 °C)/(đích - 30 °C) · $894 số ô thanh nhiệt 0..10 (= $898 / 10) · $895 bước 0 dừng · 1 mồi lửa · 2 làm nóng · 3 đạt nhiệt · 4 mồi lửa hỏng ($849)"""
import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W, mau
import ui_tho as TH

SID = '14'
MACRO = '''#v28 Z35 lam nong: % = (BT - 30 C) * 10 / ((dich - 30 C) / 10) - nhan 100 truoc thi tran 16 bit - HMI tu tinh (W40125 la o % DUNG CHUNG tu do PID / lam nong, dau lam nong chua ghi -> 0 %; do panel that 10/10)
IF {Link2}1@W40061 <= 300
	$911 = 0
ELSE
	$911 = {Link2}1@W40061 - 300
	$912 = $M52 * 10
	$912 = $912 - 300
	$912 = $912 / 10
	$911 = $911 * 10
	$911 = $911 / $912
ENDIF
IF $911 >= 100
	$911 = 100
ENDIF
$898 = $911
$897 = $911 / 10
$894 = $897
$896 = 0
IF {Link2}1@W40040 == 1
	$896 = 1
	IF {Link2}1@W40060 == 1
		$896 = 2
	ENDIF
ENDIF
IF $911 >= 100
	$896 = 3
ENDIF
IF $849 == 1
	$896 = 4
ENDIF
$895 = $896
'''
BUOC = (('Ignite', 'Mồi lửa'), ('Heat up', 'Làm nóng'), ('Ready', 'Sẵn sàng'))
TRANG_THAI = (('Stopped', 'Đang dừng'), ('Igniting the burner…', 'Đang mồi lửa…'), ('Heating the drum', 'Đang làm nóng lồng'),
              ('Ready to roast', 'Đạt nhiệt - sẵn sàng rang'), ('Ignition failed - check the gas', 'Mồi lửa hỏng - kiểm gas'))
THE = (690, 294, 1016, 488)                       # thẻ mới: đúng ô trống dưới thẻ 'Làm nóng lồng' (cùng cỡ thẻ giữa)


def ve_o(k, w=230, h=28):
    """Thanh nhiệt k/10 ô: đầy nâu, ô đang lên đỏ; đủ 10 ô = xanh (đạt)."""
    def ve(d, S):
        bw, gap = 20.3, 2.7
        for j in range(10):
            x0 = j * (bw + gap)
            if k >= 10:
                c = T.XANH
            elif j < k - 1:
                c = T.NAU
            elif j == k - 1:
                c = T.DO
            else:
                c = T.XAM_NHAT
            d.rounded_rectangle([x0 * S, 2 * S, (x0 + bw) * S - 1, (h - 2) * S - 1], radius=4 * S, fill=c)
    return ve


def ve_buoc(b, w=302, h=40):
    """3 bước. b = $895: 0 dừng (xám) · 1 mồi lửa · 2 làm nóng · 3 đạt (cả 3 xong, bước cuối xanh) · 4 hỏng (bước 1 đỏ '!')."""
    cx = (50, 151, 252)

    def ve(d, S):
        cy = 20
        dang = {0: -1, 1: 0, 2: 1, 3: 3, 4: 0}[b]
        for i in range(2):
            d.rounded_rectangle([(cx[i] + 18) * S, (cy - 2) * S, (cx[i + 1] - 18) * S, (cy + 2) * S - 1], radius=2 * S,
                                fill=T.NAU if i < dang else '#D4D4D8')
        for i, x in enumerate(cx):
            if b == 3:
                TH._o(d, S, x, cy, 14, fill=T.XANH if i == 2 else T.NAU)
                TH._dau_tich(d, S, x, cy)
            elif b == 4 and i == 0:
                TH._o(d, S, x, cy, 17, fill=T.DO_NHAT)
                TH._o(d, S, x, cy, 14, fill=T.DO)
                d.text((x * S, (cy - .5) * S), '!', font=TH._font(18, S), fill='#FFFFFF', anchor='mm')
            elif i < dang:
                TH._o(d, S, x, cy, 14, fill=T.NAU)
                TH._dau_tich(d, S, x, cy)
            elif i == dang:
                TH._o(d, S, x, cy, 18, fill=T.DO_NHAT)
                TH._o(d, S, x, cy, 14, fill=T.DO)
                d.text((x * S, (cy - .5) * S), str(i + 1), font=TH._font(16, S), fill='#FFFFFF', anchor='mm')
            else:
                TH._o(d, S, x, cy, 13, fill='#FFFFFF', outline=T.XAM, width=2 * S)
                d.text((x * S, (cy - .5) * S), str(i + 1), font=TH._font(15, S), fill=mau('muted'), anchor='mm')
    return ve


def ve_lo(b, w=104, h=84):
    """Hình lồng rang + lửa theo bước: 0 lồng xám không lửa · 1 lửa nhỏ + tia (đang mồi) · 2 lửa to · 3 lửa nhỏ + dấu tích xanh
    · 4 lồng xám + tròn đỏ '!'. Icon lửa = 'lua-dac' của dock (cùng bộ khối đặc)."""
    import icon_dock as ID

    def ve(d, S):
        im = d._image
        than = T.XAM if b in (0, 4) else T.DEN
        d.rounded_rectangle([12 * S, 6 * S, 92 * S - 1, 46 * S - 1], radius=10 * S, fill=than)
        for y in (17, 26, 35):                                     # gân lồng
            d.rounded_rectangle([22 * S, y * S, 82 * S - 1, (y + 3) * S - 1], radius=1.5 * S,
                                fill='#FFFFFF' if b in (0, 4) else T.O_VIEN)
        d.rounded_rectangle([46 * S, 46 * S, 58 * S - 1, 50 * S - 1], radius=1 * S, fill=than)   # cổ lồng
        if b in (1, 2, 3):
            co = {1: 22, 2: 32, 3: 22}[b]
            ic = ID.anh('lua-dac', T.DO, co, S)
            im.paste(ic, (int((52 - co / 2.0) * S), int((84 - co - 1) * S)), ic)
            if b == 1:                                             # tia lửa mồi
                for x, y in ((30, 70), (74, 66), (36, 58)):
                    TH._o(d, S, x, y, 2.6, fill=T.DO)
        if b == 3:
            TH._o(d, S, 88, 12, 12, fill=T.XANH)
            TH._dau_tich(d, S, 88, 12)
        if b == 4:
            TH._o(d, S, 52, 66, 13, fill=T.DO)
            d.text((52 * S, 65.5 * S), '!', font=TH._font(19, S), fill='#FFFFFF', anchor='mm')
    return ve


def _den_n(kit, hop, dia_chi, n):
    """Đèn 2.1 n trạng thái đọc WORD (cách của ui_tho.den_n, không khoá ẩn/hiện)."""
    i = kit.them_den(SID, dia_chi)
    it = kit._item(SID, i)
    goc = it[1][1]
    while len(it[1]) < n:
        it[1].append(W.setk(goc, 'Value', len(it[1])))
    kit._dirty = True
    kit.hop(SID, i, hop)
    return i


def _tim(kit, dk):
    kit.flush()
    ra = [i for i in range(kit.n(SID)) if dk(kit.el(SID, i)[0])]
    return ra


def _hop(e):
    return tuple(int(W.getk(e, k) or 0) for k in ('X', 'Y', 'Width', 'Height'))


def dung(kit):
    import ui_g3 as G3
    kit.flush()
    dem = {}
    # 1. thanh mảnh 3.1 (W40125) -> thanh nhiệt 10 ô
    bar = _tim(kit, lambda e: W.getk(e, 'Type') == '3' and W.getk(e, 'ReadVar') == '{Link2}1@W40125')
    if len(bar) != 1:
        raise K.LoiKit('màn 14: thanh tiến trình 3.1 — thấy %d' % len(bar))
    kit.op('delete_element', sid=SID, index=bar[0])
    i = _den_n(kit, (20, 256, 250, 284), '$894', 11)
    for k_ in range(11):
        kit.dat_anh(SID, i, kit.mat_anh('lam-nong-o_%d' % k_, 230, 28, ve_o(k_), nen='card'), states=[k_])
    dem['thanh_o'] = 11
    for j in _tim(kit, lambda e: W.getk(e, 'Type') == '5' and W.getk(e, 'ReadVar') == '{Link2}1@W40125'):
        kit.dat_doc(SID, j, '$898')                      # 10/10 panel thật: W40125 = % tự dò PID -> làm nóng luôn 0 %
        dem['o_pct'] = dem.get('o_pct', 0) + 1
    # 2. thẻ 'Tiến trình làm nóng' ở ô trống dưới phải: chép cặp viền + lòng của thẻ 'Làm nóng lồng'
    # (Z43 11/10: KHÔNG chép vạch đỏ tiêu đề 4 × 18 nữa — chủ máy cấm vạch màu trang trí; chữ tiêu đề về lề thẻ 12)
    for hop_cu in ((690, 86, 326, 194), (691, 87, 324, 192)):
        j = _tim(kit, lambda e, h=hop_cu: W.getk(e, 'Type') == '10' and W.getk(e, 'SubType') == '2' and _hop(e) == h)
        if len(j) != 1:
            raise K.LoiKit('màn 14: không thấy đúng 1 hình %r (thấy %d)' % (hop_cu, len(j)))
        kit.op('copy_element', sid=SID, index=j[0], to_screen=SID, x=hop_cu[0], y=hop_cu[1] + 208)
    kit.them_chu(SID, (702, 298, 1004, 328), 'Heat-up progress', 'Tiến trình làm nóng', 'nhan-dam', 'ink', 'l', hien=('$954.0', 1))
    i = _den_n(kit, (702, 334, 1004, 374), '$895', 5)
    for b in range(5):
        kit.dat_anh(SID, i, kit.mat_anh('lam-nong-buoc_%d' % b, 302, 40, ve_buoc(b), nen='card'), states=[b])
    for (en, vi), x in zip(BUOC, (702, 803, 904)):
        kit.them_chu(SID, (x, 374, x + 100, 398), en, vi, 'nhan', 'ink-2', 'c', hien=('$954.0', 1))
    i = _den_n(kit, (702, 400, 806, 484), '$895', 5)
    for b in range(5):
        kit.dat_anh(SID, i, kit.mat_anh('lam-nong-lo_%d' % b, 104, 84, ve_lo(b), nen='card'), states=[b])
    hop = (816, 404, 1006, 482)
    i = _den_n(kit, hop, '$895', 5)
    co, dam = K.VAI['nhan-dam']
    for b, (en, vi) in enumerate(TRANG_THAI):
        d_en, d_vi = (K.ngat_dong(s, co, dam, hop[2] - hop[0], 'chay', False, None) for s in (en, vi))
        if max(len(d_en), len(d_vi)) * K.buoc_dong(co) > hop[3] - hop[1] + 2:
            raise K.LoiKit('màn 14: chữ trạng thái %r / %r quá cao' % (d_en, d_vi))
        kit.text(SID, i, en='\r\n'.join(d_en), vi='\r\n'.join(d_vi), state=b)
        kit.chu_kieu(SID, i, 'nhan-dam', 'state-fault' if b == 4 else ('state-run' if b == 3 else 'ink'), 'l', state=b)
    dem['the_tien_trinh'] = 'buoc 5 anh + lo 5 anh + chu 5 trang thai'
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    return dem
