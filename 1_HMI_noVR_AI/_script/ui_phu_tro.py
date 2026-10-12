# -*- coding: utf-8 -*-
"""Z41 (10/10/2026 tối, chủ máy chốt 17:45) — Ô NHÓM "PHỤ TRỢ" trên thanh dưới.
Ô cuối thanh dưới ('Buồng đốt khói', W40012) -> Ô NHÓM 'Phụ trợ': chạm mở BẢNG CÔNG TẮC ngay trên ô đó với ba công tắc lớn
Hút liệu (W40006) · Buồng đốt khói (W40012) · Tách đá (W40010). Thanh dưới vẫn 10 ô; trước đó Hút liệu / Tách đá chỉ bật được
ở màn Cài đặt (rời màn rang mới tới).

Soát ui-ux-pro-max (luật -> chỗ áp):
  · overflow-menu / progressive-disclosure   ba thiết bị ít dùng gom vào MỘT ô nhóm, không nhồi thêm ô vào thanh 10 ô
  · state-clarity + color-not-only           ô nhóm mang BA KHỐI = ba thiết bị (cùng thứ tự với bảng): khối ĐẶC ĐỎ = đang chạy,
                                              khối VIỀN XÁM RỖNG = tắt -> không mở bảng cũng thấy cái nào đang bật (hình + màu)
  · modal-escape / escape-routes             ô nhóm đang mở đổi thành ô TRẮNG '× Đóng' (cùng chỗ vừa chạm) — đóng bằng đúng nút đã mở
  · modal-motion (không gian)                bảng mọc lên NGAY TRÊN ô nhóm, cùng màu đen nhám với thanh dưới -> đọc là "thanh dưới
                                              mở thêm một tầng", không phải màn khác
  · system-controls + consistency            công tắc I / O (IEC 60417) đúng kiểu công tắc ở màn Cài đặt (ui_otl_style.ve_io):
                                              rãnh xám núm trái 'O' = tắt · rãnh ĐỎ núm phải 'I' = bật; thêm viền đỏ cả thẻ khi bật
  · touch-target-size / touch-spacing        thẻ công tắc 152 × 70, khe 14 px (VDI 3850: ô chạm 15 mm = 70 px, khe 3 mm = 14 px)
  · nav-label-icon                           mỗi thẻ có icon khối đặc + tên (không icon trơ); dòng tiêu đề bảng ghi rõ I = bật · O = tắt
  · content-priority                         bảng chỉ che góc phải dưới (508 × 114); 7 ô lệnh của thanh dưới (Gas, Nạp, Xả…) vẫn bấm được
  · primary-action                           trong bảng không có nút chính nào khác — chỉ ba công tắc
Chuẩn máy thắng chuẩn web: KHÔNG tự đóng bảng theo giờ (bảng biến mất đúng lúc ngón tay chạm xuống thì chạm trúng nút Bắt đầu mẻ /
Manual nằm dưới); không nền mờ (Delta không vẽ trong suốt) -> bảng đặc, viền sáng phía trên.

KỸ THUẬT (đo / luật đã có):
  · bảng là phần tử CÙNG MÀN ẩn / hiện theo bit $811.0 (không dùng màn phụ: panel thật vẽ phần tử màn nền đè lên màn phụ đang mở —
    Z33); phần tử ẩn thì chạm xuyên xuống dưới, phần tử hiện nằm trên thì nhận chạm (T-ACC-09) -> đáy bảng là một NÚT CHẮN CHẠM
    phủ kín (ghi ô giả $814) để khe giữa các công tắc không chạm lọt xuống nút Bắt đầu mẻ / Manual / hồ sơ nằm dưới
  · ô $811 / $814 nằm trong vùng board KHÔNG ghi ($811..$819); không thêm dòng macro nào (macro đồng hồ đã 484 / 512 dòng):
    ba khối trạng thái là ĐÈN đọc thẳng word board
  · màn phông 26 (dưới Cài đặt): vùng trên thanh dưới bị màn phụ che -> ô nhóm ở đó đưa về màn Vận hành rồi mở bảng."""
import sys

import icon_dock as ID
import theme_otl as T
import ui_dock as DK
import ui_kit_v28 as K
import ui_tai_khoan as TK
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

O_MO = '$811'                         # 1 = bảng Phụ trợ đang mở
BIT_MO = O_MO + '.0'
O_GIA = '$814'                        # ô giả: nút chắn chạm của bảng + ô nhóm màn phông ghi vào, không ai đọc
MAN_PHONG = '26'
O_NHOM = (920, 522, 88, 70)           # ô cuối thanh dưới (ui_dock: x = 308 + 102 × 6)
NHAN = (924, 544, 1004, 588)          # hộp nhãn của ô (cùng dải nhãn các ô lệnh)
THE_W, THE_H, KHE, LE = 152, 70, 14, 12
BANG = (1024 - 2 * LE - 3 * THE_W - 2 * KHE, 398, 1024, 512)     # (516, 398)..(1024, 512): sát đỉnh thanh dưới, sát mép phải
Y_THE = BANG[3] - 8 - THE_H           # 434
#            icon             word board            (EN, VI)                          mô tả cho nhật ký thao tác
THIET_BI = (('hut-lieu', '{Link2}1@W40006', ('Loader', 'Hút liệu'), ('Loader switch', 'Cong tac hut lieu')),
            ('buong-dot-khoi', '{Link2}1@W40012', ('Afterburner', 'Buồng đốt khói'), ('Afterburner switch', 'Cong tac buong dot khoi')),
            ('tach-da', '{Link2}1@W40010', ('Destoner', 'Tách đá'), ('Destoner switch', 'Cong tac tach da')))
KHOI, KHE_KHOI = 14, 4                # ba khối trạng thái trên ô nhóm: 14 × 14, khe 4, căn giữa ô ở hàng icon (y + 7)
XAM_RANH, XAM_NUM, XAM_O = '#52525B', '#E4E4E7', '#A1A1AA'


def so(h):
    return T.so(h)


def _hop(el):
    return tuple(int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))


def _tim(kit, sid, dk):
    kit.flush()
    return [i for i in range(kit.n(sid)) if dk(kit.el(sid, i)[0], kit.el(sid, i)[1])]


def _mot(kit, sid, dk, ten):
    ra = _tim(kit, sid, dk)
    if len(ra) != 1:
        raise K.LoiKit('Z41 màn %s: %s — thấy %d phần tử' % (sid, ten, len(ra)))
    return ra[0]


def _hien(kit, sid, i, khi):
    """Chỉ hiện khi bit bảng = khi (đo AP2: VisibleCondition 0 -> hiện khi bit = 1; 1 -> hiện khi bit = 0)."""
    kit.chen_khoa(sid, i, 'VisibleLink', 1)
    kit.chen_khoa(sid, i, 'VisibleVar', BIT_MO)
    kit.chen_khoa(sid, i, 'VisibleCondition', 0 if khi else 1)


# ------------------------------------------------------------------ mặt ảnh
def ve_o_nhom(mo, w=88, h=70):
    """Ô nhóm: đóng = ô đen nhám trơn (ba khối trạng thái là đèn đặt lên trên); mở = ô TRẮNG đảo màu + dấu × (như mục điều hướng
    đang mở của thanh dưới — một quy ước 'đang mở' cho cả thanh)."""
    def ve(d, S):
        DK._o(d, S, w, h, DK.C['o-mo'] if mo else DK.C['o'], DK.C['o-mo-vien'] if mo else DK.C['o-vien'])
        if mo:
            ic = ID.anh('dong', DK.C['chu-o-mo'], DK.ICON_LENH_CAO, S)
            d._image.paste(ic, (int((w * S - ic.width) / 2), 4 * S), ic)
    return ve


def ve_khoi(bat, n=KHOI):
    """Khối trạng thái một thiết bị trên ô nhóm: bật = khối ĐẶC đỏ; tắt = khối RỖNG viền xám 2 px (khác cả hình lẫn màu)."""
    def ve(d, S):
        d.rectangle([0, 0, n * S, n * S], fill=DK.C['o'])
        if bat:
            d.rounded_rectangle([0, 0, n * S - 1, n * S - 1], radius=3 * S, fill=T.DO)
        else:
            d.rounded_rectangle([S, S, n * S - 1 - S, n * S - 1 - S], radius=3 * S, outline=XAM_O, width=2 * S)
    return ve


def ve_bang(w, h):
    """Nền bảng: đen nhám như thanh dưới (liền một khối với thanh), viền sáng 2 px phía trên + trái để tách khỏi nội dung màn."""
    def ve(d, S):
        d.rectangle([0, 0, w * S, h * S], fill=T.DEN)
        d.rectangle([0, 0, w * S, 2 * S - 1], fill=T.XAM)
        d.rectangle([0, 0, 2 * S - 1, h * S], fill=T.XAM)
    return ve


def ve_the(icon, bat, w=THE_W, h=THE_H):
    """Thẻ công tắc: icon khối đặc trái dưới, công tắc I / O phải dưới (kiểu ui_otl_style.ve_io trên nền tối); hàng trên để
    trống cho TÊN (chữ Delta đặt lên, đổi ngôn ngữ được). Bật: viền thẻ đỏ 2 px + rãnh đỏ núm phải 'I' + icon trắng."""
    def ve(d, S):
        day = 2 if bat else 1
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=6 * S, fill=T.DO if bat else T.O_VIEN)
        d.rounded_rectangle([day * S, day * S, w * S - 1 - day * S, h * S - 1 - day * S], radius=(6 - day) * S, fill=T.O)
        ic = ID.anh(icon, '#FFFFFF' if bat else T.XAM_SANG, 24, S)
        d._image.paste(ic, (12 * S, 37 * S), ic)
        x0, y0, x1, y1 = w - 12 - 72, 35, w - 12, 63                    # công tắc 72 × 28
        r = (y1 - y0) / 2.0
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=T.DO if bat else XAM_RANH)
        cy, kr = (y0 + y1) / 2.0, r - 3.5
        kx = (x1 - 3.5 - kr) if bat else (x0 + 3.5 + kr)
        d.ellipse([(kx - kr) * S, (cy - kr) * S, (kx + kr) * S, (cy + kr) * S], fill='#FFFFFF' if bat else XAM_NUM)
        if bat:                                                          # 'I' trắng bên trái rãnh
            mx = x0 + 3.5 + kr
            d.rounded_rectangle([(mx - 1.5) * S, (cy - 6.5) * S, (mx + 1.5) * S, (cy + 6.5) * S], radius=1.5 * S, fill='#FFFFFF')
        else:                                                            # 'O' xám bên phải rãnh
            mx = x1 - 3.5 - kr
            d.ellipse([(mx - 6.5) * S, (cy - 6.5) * S, (mx + 6.5) * S, (cy + 6.5) * S], outline=XAM_O, width=int(2.4 * S))
    return ve


# ------------------------------------------------------------------ dựng
def _o_nhom(kit, sid, anh, phong=False):
    """Đổi ô cuối thanh dưới thành ô nhóm. Trả chỉ số nút (để chép làm thẻ công tắc)."""
    nut = _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '1' and _hop(e) == O_NHOM, 'ô cuối thanh dưới')
    if W.getk(kit.el(sid, nut)[0], 'WriteVar') != THIET_BI[1][1]:
        raise K.LoiKit('Z41 màn %s: ô cuối thanh dưới không còn là Buồng đốt khói (%s)' % (sid, W.getk(kit.el(sid, nut)[0], 'WriteVar')))
    nhan = _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '10' and W.getk(e, 'SubType') == '6'
                and _hop(e)[:2] == (NHAN[0], NHAN[1]), 'nhãn ô cuối')
    kit.op('set_prop', sid=sid, index=nut, props={'WriteVar': O_GIA if phong else O_MO})
    TK._mo_ta(kit, sid, nut, ('Auxiliary devices', 'Thiet bi phu tro'))
    kit.dat_anh(sid, nut, anh['nhom_0'], states=[0])
    kit.dat_anh(sid, nut, anh['nhom_0' if phong else 'nhom_1'], states=[1])
    if phong:
        kit.text(sid, nhan, en='Auxiliary', vi='Phụ trợ')                # màn phông: ô luôn ở dáng 'đóng', nhãn tĩnh
    else:
        kit.text(sid, nhan, en='', vi='')                                 # nhãn đổi theo trạng thái -> đèn chữ đọc bit bảng
        kit.hop(sid, nhan, (NHAN[0], NHAN[1], NHAN[0] + 1, NHAN[1] + 1))
        c = kit.them_den(sid, BIT_MO, ('Auxiliary', 'Phụ trợ'), ('Close', 'Đóng'))
        kit.hop(sid, c, NHAN)
        kit.chu_kieu(sid, c, 'nhan', 'on-header', 'c', state=0)
        kit.chu_kieu(sid, c, 'nhan-dam', 'ink', 'c', state=1)
        kit.op('set_state', sid=sid, index=c, state=1, props={'FontColor': so(DK.C['chu-o-mo'])})
    # ba khối trạng thái (đèn word đọc thẳng board), căn giữa ô ở hàng icon; ẩn khi bảng mở (ô lúc đó là '× Đóng')
    x = O_NHOM[0] + (O_NHOM[2] - 3 * KHOI - 2 * KHE_KHOI) // 2
    for _ic, dia_chi, _ten, _mt in THIET_BI:
        m = kit.them_den(sid, dia_chi)
        kit.hop(sid, m, (x, O_NHOM[1] + 7, x + KHOI, O_NHOM[1] + 7 + KHOI))
        kit.dat_anh(sid, m, anh['khoi_0'], states=[0])
        kit.dat_anh(sid, m, anh['khoi_1'], states=[1])
        if not phong:
            _hien(kit, sid, m, 0)
        x += KHOI + KHE_KHOI
    return nut


def _bang(kit, sid, nut, anh):
    """Bảng công tắc trên màn sid: nút chắn chạm (nền) -> ba thẻ công tắc -> chữ. Thêm sau cùng nên nằm TRÊN mọi phần tử của màn."""
    bx0, by0, bx1, by1 = BANG
    chan = kit.op('copy_element', sid=sid, index=nut, to_screen=sid, x=bx0, y=by0,
                  props={'Width': bx1 - bx0, 'Height': by1 - by0, 'WriteVar': O_GIA})['to']['index']
    kit.op('set_prop', sid=sid, index=chan, props={'IgnoreHistOP': 1})   # chạm vào nền bảng không ghi nhật ký thao tác
    kit.dat_anh(sid, chan, anh['bang'])
    TK._mo_ta(kit, sid, chan, ('Auxiliary panel', 'Bang phu tro'))
    _hien(kit, sid, chan, 1)
    for k_, (icon, dia_chi, (en, vi), mo_ta) in enumerate(THIET_BI):
        x = bx0 + LE + k_ * (THE_W + KHE)
        i = kit.op('copy_element', sid=sid, index=nut, to_screen=sid, x=x, y=Y_THE,
                   props={'Width': THE_W, 'Height': THE_H, 'WriteVar': dia_chi})['to']['index']
        kit.dat_anh(sid, i, anh['the_%s_0' % icon], states=[0])
        kit.dat_anh(sid, i, anh['the_%s_1' % icon], states=[1])
        TK._mo_ta(kit, sid, i, mo_ta)
        _hien(kit, sid, i, 1)
        TK._chu(kit, sid, (x + 12, Y_THE + 7, x + THE_W - 8, Y_THE + 29), en, vi, 'nhan-dam', 'on-header', 'l', hien=(BIT_MO, 1), nen=T.O)
    TK._chu(kit, sid, (bx0 + LE + 2, by0 + 8, bx0 + 260, by0 + 30), 'Auxiliary devices', 'Thiết bị phụ trợ', 'nhan-dam', 'on-header',
            'l', hien=(BIT_MO, 1), nen=T.DEN)
    i = TK._chu(kit, sid, (bx1 - LE - 200, by0 + 8, bx1 - LE - 2, by0 + 30), 'I = on · O = off', 'I = bật · O = tắt', 'nhan', 'on-header',
                'r', hien=(BIT_MO, 1), nen=T.DEN)
    kit.op('set_state', sid=sid, index=i, props={'FontColor': so(T.XAM_SANG)})


def _phong(kit, nut):
    """Màn phông 26: ô nhóm = đóng Cài đặt, về màn Vận hành rồi mở bảng (macro của chính nút, không đụng macro đồng hồ)."""
    kit.flush()
    i_hs = _mot(kit, MAN_PHONG, lambda e, s: W.getk(e, 'Type') == '1' and _hop(e) == (108, 522, 86, 70), 'ô Hồ sơ của phông')
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, MAN_PHONG, i_hs, 'BeforeExecMacro')
    truoc = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])       # đóng mọi màn phụ cài đặt (kể cả màn giải thích Z42)
    if 'CLOSESUBSCREEN' not in truoc:
        raise K.LoiKit('Z41 phông: Before Execute của ô Hồ sơ khác mẫu:\n%s' % truoc)
    kit.ini, _ = TM.op_macro_write(kit.ini, truoc, sid=MAN_PHONG, index=nut, kind='BeforeExecMacro')
    kit.flush()
    kit.ini, _ = TM.op_macro_write(kit.ini, '$10 = 0\n%s = 1\nOPENSCREEN(2)' % O_MO, sid=MAN_PHONG, index=nut, kind='AfterExecMacro')
    kit.flush()


def dung(kit):
    kit.flush()
    anh = {'nhom_0': kit.mat_anh('phu-tro_nhom_0', 88, 70, ve_o_nhom(False), nen=DK.C['nen']),
           'nhom_1': kit.mat_anh('phu-tro_nhom_1', 88, 70, ve_o_nhom(True), nen=DK.C['nen']),
           'khoi_0': kit.mat_anh('phu-tro_khoi_0', KHOI, KHOI, ve_khoi(False), nen=DK.C['o']),
           'khoi_1': kit.mat_anh('phu-tro_khoi_1', KHOI, KHOI, ve_khoi(True), nen=DK.C['o']),
           'bang': kit.mat_anh('phu-tro_bang_%dx%d' % (BANG[2] - BANG[0], BANG[3] - BANG[1]), BANG[2] - BANG[0], BANG[3] - BANG[1],
                               ve_bang(BANG[2] - BANG[0], BANG[3] - BANG[1]), nen=T.DEN)}
    for icon, _dc, _ten, _mt in THIET_BI:
        for b in (0, 1):
            anh['the_%s_%d' % (icon, b)] = kit.mat_anh('phu-tro_the_%s_%d' % (icon, b), THE_W, THE_H, ve_the(icon, b), nen=T.DEN)
    dem = {'man': 0, 'cong_tac': 0}
    for sid in DK.MAN_DOCK:
        nut = _o_nhom(kit, sid, anh)
        _bang(kit, sid, nut, anh)
        kit.flush()
        dem['man'] += 1
        dem['cong_tac'] += len(THIET_BI)
    _phong(kit, _o_nhom(kit, MAN_PHONG, anh, phong=True))
    dem['phong'] = MAN_PHONG
    # không còn ô nào của thanh dưới ghi thẳng Buồng đốt khói ngoài công tắc trong bảng
    for sid in DK.MAN_DOCK + (MAN_PHONG,):
        con = _tim(kit, sid, lambda e, s: W.getk(e, 'Type') == '1' and _hop(e) == O_NHOM and (W.getk(e, 'WriteVar') or '').startswith('{Link2}'))
        if con:
            raise K.LoiKit('Z41 màn %s: ô nhóm còn ghi thẳng word board' % sid)
    return dem
