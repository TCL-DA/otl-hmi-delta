# -*- coding: utf-8 -*-
"""Z38 (10/10/2026) — THANH GIAI ĐOẠN Sấy / Maillard / Phát triển trên màn vận hành (2) của chủ xưởng. Chủ máy gửi mẫu (thanh màu
3 đoạn + 'Sấy 04:10 · 48 % · Maillard 03:55 · 45 % · Phát triển 00:37'): "cái này đẹp nè, thêm vào dc chỗ nào dc không".
Soát ui-ux-pro-max: progress-indicators (tiến trình mẻ theo giai đoạn), color-not-only (mỗi đoạn có tên + giờ + %), number-tabular
(mm:ss hai chữ số), consistency (màu theme_otl — từ Z60 14/10: Sấy XANH LÁ, Maillard VÀNG NGHỆ, Phát triển NÂU = bộ màu chung web).
Chỗ đặt: đầu thẻ đồ thị (y 94..124), hàng chú giải lên y 126, đồ thị hạ xuống y 148 (trước 89). Ẩn với công nhân ($926.0 = 0).
Thanh Delta 3.1 không có nền trong suốt (thử 10/10: thanh trên phủ nền xám) -> 3 ĐÈN ẢNH chồng nhau, mỗi trạng thái k = đoạn
đặc dài k bước căn trái (PictureAlign 33), không trạng thái 0 = trống: đỏ (tới hiện tại) dưới, nâu (tới FCs), xanh (tới hết Sấy) trên.

GỘP (10/10 chiều, chủ máy: "2 cái này gộp lại chung cho gọn đẹp nhưng vẫn đầy đủ thông tin"): dải mốc (Nạp · TP · DE · FCs · DEV ·
Xả, thẻ 8..78) và thanh giai đoạn (đầu thẻ đồ thị) thành MỘT thẻ 'tiến trình mẻ' (8..118): hàng mốc giữ nguyên, thanh màu y 84..92
ngay dưới, hàng giai đoạn y 95..115 — mỗi nhóm có ô màu (chú giải của thanh) + tên + mm:ss + %, Phát triển lấy % DEV (W40079) để đủ
thông tin. Thẻ đồ thị bắt đầu y 126, chú giải y 132, đồ thị y 154. Bỏ 3 vạch giai đoạn cũ (pid 177..179, y 80..84) — trùng nghĩa.
ui-ux-pro-max: progress-indicators / multi-step-progress (mốc + thanh trong cùng một khối), visual-hierarchy + whitespace-balance (một
thẻ thay hai, khe 8 px giữa thẻ như cũ), color-not-only (ô màu luôn đi cùng tên), number-tabular, consistency (thẻ hai lớp bo 8/7
chép từ thẻ gốc). Màn công nhân không đổi: hai thẻ mới chỉ hiện với chủ xưởng, vẽ đè thẻ gốc và nằm dưới mọi nội dung (Kit.lop)."""
import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W

SID = '2'
LUA_PHA = K.HS + '/thu-nghiem/AP4/lua_pha.lua'
MACRO = '''#v28 Z38 thanh giai doan: phut + giay rang (W40068 / W40069 - 69 CHI la giay 0..59) + moc het Say / FCs sang $ cho Lua (lua_pha.lua)
$914 = {Link2}1@W40068
$915 = {Link2}1@W40069
$916 = {Link2}1@W40074
$917 = {Link2}1@W40075
$918 = {Link2}1@W40077
$919 = {Link2}1@W40078
'''
X0, X1, Y0, Y1 = 16, 710, 84, 92
BUOC = 60
CO_CN = '$926.0'
CHU_GIAI = ('182', '183', '184', '185', '186', '187', '188', '189', '399', '404', '405', '406', '407', '408')
THE_TREN, THE_DUOI = (8, 8, 718, 118), (8, 126, 718, 508)       # thẻ tiến trình mẻ · thẻ đồ thị (chủ xưởng)
VACH_CU = ('177', '178', '179')
# BỎ TRÙNG (10/10 chiều, chủ máy: "thấy cái dev cũng có thời gian, rồi ở dưới phát triển cũng có thời gian là sao?"):
# hàng trên = MỐC (lúc nào, bao nhiêu độ), dòng dưới = GIAI ĐOẠN (bao lâu, bao nhiêu %) — không số nào hiện hai lần.
#  · ô DEV (giờ + % phát triển) = nhóm Phát triển -> bỏ ô DEV (pid 85 91 97 165..168 + vạch 176)
#  · chữ chế độ dưới đồng hồ (pid 115, W40023) = viên RANG THƯỜNG / AUTO góc phải (2:129) -> bỏ
#  · giờ Sấy = giờ DE (Sấy kết thúc tại DE, tính từ lúc nạp) -> nhóm Sấy chỉ còn %
# 72 px của ô DEV chia đều 5 vạch cột (mỗi cột rộng thêm 12 px); cặp ô nhập + chữ DE / FCs đi cùng nhau.
BO_TRUNG = ('85', '91', '97', '165', '166', '167', '168', '176', '115')
DOI_COT = ((('171',), 12), (('116', '117', '119', '120', '121'), 12), (('172',), 24),
           (('122', '148', '33', '51', '54', '151'), 24), (('173',), 36),
           (('153', '154', '64', '155', '156', '157', '88', '90', '158'), 36), (('174',), 48),
           (('159', '160', '66', '161', '162', '163', '95', '96', '164'), 48), (('175',), 60), (('169', '170', '101'), -12))
NHAN_Y = (95, 115)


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


def _chep_hinh(kit, pid, hop, mau_hex, ban_kinh, vien=None):
    """Chép hình chữ nhật của thẻ (2:pid) sang hop, tô mau_hex, chỉ hiện với chủ xưởng. Trả nPartsID mới."""
    x0, y0, x1, y1 = hop
    r = kit.op('copy_element', sid=SID, index=kit.idx(SID, pid), to_screen=SID, x=x0, y=y0,
               props={'Width': x1 - x0, 'Height': y1 - y0, 'RoundRadius': ban_kinh,
                      'BorderColor': _so_mau(vien or mau_hex)})['to']['index']
    kit.op('set_state', sid=SID, index=r, props=dict({k_: _so_mau(mau_hex) for k_ in K.FILLK}))
    _an_voi_tho(kit, r)
    return kit.pid(SID, r)


def _the_hai_lop(kit, hop):
    """Thẻ hai lớp như thẻ gốc 2:8 / 2:9: viền xám bo 8 ngoài, mặt trắng bo 7 trong."""
    x0, y0, x1, y1 = hop
    return [_chep_hinh(kit, '8', hop, '#C9C9CF', 8, vien='#D4D4D8'),
            _chep_hinh(kit, '9', (x0 + 1, y0 + 1, x1 - 1, y1 - 1), '#FFFFFF', 7, vien='#D4D4D8')]


def _gop_the(kit):
    """Hai thẻ của chủ xưởng: tiến trình mẻ 8..118, khe nền trang 118..126, đồ thị 126..508 — vẽ đè thẻ gốc (công nhân vẫn thấy
    thẻ gốc 8..78 + 86..508), xếp xuống ngay trên thẻ gốc để mọi nội dung nằm trên."""
    tren = _the_hai_lop(kit, THE_TREN)
    khe = _chep_hinh(kit, '9', (8, THE_TREN[3], 718, THE_DUOI[1]), K.mau('page'), 0)
    duoi = _the_hai_lop(kit, THE_DUOI)
    for pid in VACH_CU:                                   # vạch giai đoạn cũ dưới hàng mốc: thanh màu đã thay
        kit.op('delete_element', sid=SID, index=kit.idx(SID, pid))
    # khung ô nhập DE / FCs (viền đậm, 8..78) lòi ra dòng 8 và 77 quanh dải 5 giai đoạn của thợ (lớp phủ chỉ 10..76) -> chỉ chủ xưởng
    for pid in ('153', '154', '159', '160'):
        _an_voi_tho(kit, kit.idx(SID, pid))
    kit.lop(SID, ['8', '9', '180', '181'] + tren + [khe] + duoi)


def _bo_trung(kit):
    for pid in BO_TRUNG:
        kit.op('delete_element', sid=SID, index=kit.idx(SID, pid))
    for pids, dx in DOI_COT:
        for pid in pids:
            j = kit.idx(SID, pid)
            x0, y0, x1, y1 = K.hop_cua(kit.el(SID, j)[0])
            kit.hop(SID, j, (x0 + dx, y0, x1 + dx, y1))


def _o_mau(kit, x, mau_hex):
    """Ô màu 10 × 10 bo 2 — chú giải của đoạn thanh cùng màu."""
    yc = (NHAN_Y[0] + NHAN_Y[1]) // 2
    _chep_hinh(kit, '9', (x, yc - 5, x + 10, yc + 5), mau_hex, 2)
    return x + 14


def _nhom(kit, x, en, vi, dia_phut, dia_giay, dia_pct, mau_so='ink', mau_o=None, pct_le=0):
    """'■ Sấy 04:10 · 48 %' — ô màu + nhãn thường + mm:ss đậm + '· nn %'. Trả x cuối."""
    y0, y1 = NHAN_Y
    if mau_o:
        x = _o_mau(kit, x, mau_o)
    rong_nhan = {'Drying': 52, 'Maillard': 64}.get(en, 104)
    kit.them_chu(SID, (x, y0, x + rong_nhan, y1), en, vi, 'nhan', 'ink-2', 'l', hien=(CO_CN, 0))
    x += rong_nhan + 4
    for dia, w, s in () if dia_phut is None else ((dia_phut, 20, None), (None, 6, ':'), (dia_giay, 20, None)):
        if dia:
            i = kit.them_so(SID, (x, y0, x + w, y1), dia, 'nhan-dam', mau_so, 'c', so_nguyen=2, so_le=0)
            kit.op('set_prop', sid=SID, index=i, props={'LeadingZero': 1})
            _an_voi_tho(kit, i)
        else:
            kit.them_chu(SID, (x, y0, x + w, y1), s, s, 'nhan-dam', mau_so, 'c', hien=(CO_CN, 0))
        x += w
    if dia_pct:
        rong = 28 if not pct_le else 36
        if dia_phut is not None:
            kit.them_chu(SID, (x + 2, y0, x + 12, y1), '·', '·', 'nhan', 'ink-2', 'c', hien=(CO_CN, 0))
        i = kit.them_so(SID, (x + 12, y0, x + 12 + rong, y1), dia_pct, 'nhan', 'ink-2', 'r', so_nguyen=3, so_le=pct_le)
        _an_voi_tho(kit, i)
        kit.them_chu(SID, (x + 14 + rong, y0, x + 28 + rong, y1), '%', '%', 'nhan', 'ink-2', 'l', hien=(CO_CN, 0))
        x += 28 + rong
    return x


def dung(kit):
    import ui_g3 as G3
    kit.flush()
    # đồ thị + hàng chú giải theo thẻ đồ thị mới (đầu thẻ y 126): chú giải y 132, đồ thị y 154
    i = kit.idx(SID, '77')
    if K.hop_cua(kit.el(SID, i)[0]) != (11, 89, 715, 505):
        raise K.LoiKit('màn 2: đồ thị 9.1 (pid 77) không ở chỗ cũ: %r' % (K.hop_cua(kit.el(SID, i)[0]),))
    kit.hop(SID, i, (11, 154, 715, 505))
    for pid in CHU_GIAI:
        j = kit.idx(SID, pid)
        x0, y0, x1, y1 = K.hop_cua(kit.el(SID, j)[0])
        kit.hop(SID, j, (x0, y0 - 2, x1, y1 - 2))
    _gop_the(kit)
    _bo_trung(kit)
    # rãnh xám nhạt rồi 3 đèn đoạn: nâu đậm (Z43, trước: đỏ) dưới, nâu, xanh trên — ngay dưới hàng mốc, trong thẻ tiến trình
    _chep_hinh(kit, '9', (X0, Y0, X1, Y1), T.XAM_NHAT, 3)
    # Z60 (14/10): màu pha theo bộ màu chung web / ảnh tem — Sấy xanh lá · Maillard vàng nghệ · Phát triển nâu (trước: xanh dương
    # trùng BT, nâu trùng gas). Tên đèn 'do' / 'nau' / 'xanh' giữ nguyên cho gọn diff.
    _den_doan(kit, '$900', T.PHA_PHAT_TRIEN, 'do')
    _den_doan(kit, '$901', T.PHA_MAILLARD, 'nau')
    _den_doan(kit, '$902', T.PHA_SAY, 'xanh')
    # Phát triển đọc thẳng board (W40080 / 81 phút / giây DEV + W40079 % DEV) như ô DEV: panel thật 10/10 sau khởi động Lua
    # xoá $909 / $910 nhưng % còn -> '00:00 · 27.5 %' lệch ô DEV 03:40
    # ba nhóm thẳng cột mốc kết thúc giai đoạn: Sấy dưới Nạp..DE, Maillard dưới DE..FCs, Phát triển dưới FCs..Xả
    _nhom(kit, X0, 'Drying', 'Sấy', None, None, '$905', mau_o=T.PHA_SAY)          # giờ Sấy = giờ DE ở hàng mốc
    _nhom(kit, 268, 'Maillard', 'Maillard', '$906', '$907', '$908', mau_o=T.PHA_MAILLARD)
    _nhom(kit, 478, 'Development', 'Phát triển', '{Link2}1@W40080', '{Link2}1@W40081', '{Link2}1@W40079', mau_so='ink', mau_o=T.PHA_PHAT_TRIEN, pct_le=1)
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    return {'thanh': '3 den x %d buoc' % BUOC, 'do_thi': '(11, 154, 715, 505)', 'the': 'gop 8..118 + 126..508'}
