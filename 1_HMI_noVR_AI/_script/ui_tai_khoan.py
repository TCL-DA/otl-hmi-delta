# -*- coding: utf-8 -*-
"""Z16 (09/10/2026) — TÀI KHOẢN PIN cho HMI OTL-30A v28. Chủ máy chọn:
  · "Mã PIN riêng từng người" (đo panel thật 20:16: hộp Login Delta cho qua nhưng macro / Status Block / Lua đều KHÔNG đọc được
    ai đang đăng nhập -> không che / ép AUTO được) — khớp chốt #16 cũ "mỗi công nhân một PIN".
  · "có mã master … soi được 100 % mã PIN của các tài khoản khác" -> bảng người dùng hiện PIN số thật cho chủ xưởng.
  · Khôi phục khi chủ xưởng quên PIN: "Mã gọi OTL" (mã thử / mã mở, bí mật riêng từng máy — lua_tai_khoan.lua + ma_mo_otl.py).
Bảng 10 người: $M1510..$M1519 PIN (1000..65535), $M1520..$M1529 vai (2 chủ xưởng, 1 công nhân, 0 tắt) — $M giữ khi mất điện.
Ô làm việc ($, mất khi tắt máy = tắt máy là đăng xuất):
  $950 đã đăng nhập · $951 chủ xưởng · $926 công nhân (cờ L46) · $927 khoá đổi chế độ · $952 số người · $953 / $954 sườn, khởi động
  $955 ô nhập PIN · $956 vai · $957 số lần sai · $958 nút Đăng xuất · $959 thông báo (bit0 sai, bit1 khoá, bit2 PIN tạm)
  $850 PIN cũ · $851 PIN mới · $852 nhập lại · $853 nút Lưu · $854 kết quả (bit0 OK, bit1 sai PIN cũ, bit2 không khớp / ngắn, bit3 trùng)
  $858 PIN tạm · $859 giây khoá còn lại · $863 Forgot PIN · $864/$865 mã thử · $866/$867 mã mở · $868 nút Unlock · $869 kết quả mở"""
import json
import os
import re

import ui_kit_v28 as K
from ui_kit_v28 import W

N_NGUOI = 10
PIN0, VAI0, MAGIC = 1510, 1520, 1531
MAC_DINH = ((2026, 2), (1111, 1), (2222, 1))           # người 1 chủ xưởng, 2–3 công nhân — chủ máy đổi ngay khi bàn giao
MAN_TK = '31'
LUA_TK = K.HS + '/thu-nghiem/AP4/lua_tai_khoan.lua'
BI_MAT = 'F:/Project/112_Quanly/tai-khoan-hmi/bi_mat_may.json'

# Z19 (chủ máy 09/10 đêm): "giao diện đăng nhập phối đỏ đen, có thêm logo công ty, thông tin hãng".
# Bản OEM: đặt biến môi trường OTL_HANG = đường dẫn tệp JSON (ĐỂ NGOÀI repo) có các khoá dưới đây -> thương hiệu đối tác.
# Z21 (chủ máy 10/10): "đừng để lộ OTL-30 này, vì giao diện này có thể cho nhiều máy khác xài" -> KHÔNG ghi model / cỡ máy; tiêu
# đề chung (máy này còn là bản rang CA CAO nên 'Coffee roaster' cũng không đúng cho mọi máy).
HANG = {'ten': 'O Tesla Industry Co., Ltd', 'noi': 'Ho Chi Minh City, Vietnam', 'dt': '+84 936 198 938', 'email': 'otlpro.com@gmail.com',
        'tieu_de': ('OTL Roast Lab', 'OTL Roast Lab'),                  # Z22 chủ máy 10/10: 'đặt tên giao diện là OTL Roast Lab'
        'logo': 'F:/Kho-anh/03_Logo/File-AI/74_Otesla_logo_vector/OTL/print_transparent_black_border-01.png'}
if os.environ.get('OTL_HANG'):
    HANG.update(json.load(open(os.environ['OTL_HANG'], encoding='utf-8')))
# Z21: cùng bảng màu với thanh dưới mới (ui_dock.C): xanh đen #0F172A + đỏ OTL #DC2626 (trước: đen #1A1A1A / đỏ #D32F2F)
import theme_otl as T  # noqa: E402
DEN_HANG, DO_HANG = T.DA, T.DO                         # Z43 V7 (11/10): bảng thương hiệu XÁM ĐÁ (chủ máy bỏ màu đen) + đỏ OTL
RONG_HANG, DX = 352, 180                               # bảng thương hiệu bên trái · thẻ đăng nhập dời sang phải DX px
LUCIDE = 'F:/Project/112_Quanly/mcp-dpa/assets/lucide'


def macro():
    L = ['#v28 Z16 tai khoan PIN (macro nen: tran 512 dong / macro)']
    a = L.append
    a('IF $M%d != 12345' % MAGIC)
    for i, (pin, vai) in enumerate(MAC_DINH):
        a('\t$M%d = %d' % (PIN0 + i, pin))
        a('\t$M%d = %d' % (VAI0 + i, vai))
    a('\t$M%d = 12345' % MAGIC)
    a('ENDIF')
    a('IF $955 != 0')
    a('\t$952 = 0')
    for n in range(N_NGUOI, 0, -1):                       # duyệt ngược: người số nhỏ khớp sau cùng -> thắng (PIN trùng)
        a('\tIF $955 == $M%d' % (PIN0 + n - 1))
        a('\t\tIF $M%d != 0' % (VAI0 + n - 1))
        a('\t\t\t$952 = %d' % n)
        a('\t\tENDIF')
        a('\tENDIF')
    a('\tIF $M1533 >= 5')                                 # Z34 (chủ máy 10/10: "máy rang mà khoá 5 phút là ngu lắm"):
    a('\t\tIF {Link2}1@W40001 == 0')                      # đang có mẻ / đang làm nóng thì KHÔNG khoá — PIN đúng vào ngay
    a('\t\t\tIF {Link2}1@W40040 == 0')
    a('\t\t\t\t$952 = 0')
    a('\t\t\tENDIF')
    a('\t\tENDIF')
    a('\tENDIF')
    a('\tIF $952 == 0')
    a('\t\t$M1533 = $M1533 + 1')
    a('\t\t$959 = 1')
    a('\tELSE')
    a('\t\t$M1533 = 0')
    a('\t\t$959 = 0')
    a('\t\t$863 = 0')
    a('\t\t$869 = 0')
    a('\tENDIF')
    a('\t$955 = 0')
    a('ENDIF')
    a('IF $M1533 >= 5')
    a('\tIF {Link2}1@W40001 == 0')                        # Z34: đang có mẻ / làm nóng không báo khoá (vẫn báo sai PIN)
    a('\t\tIF {Link2}1@W40040 == 0')
    a('\t\t\t$959 = 2')
    a('\t\tENDIF')
    a('\tENDIF')
    a('ENDIF')
    a('IF $958 == 1')
    a('\t$952 = 0')
    a('\t$958 = 0')
    a('\tCLOSESUBSCREEN(%s)' % MAN_TK)                    # Z30: Đăng xuất nằm trên màn Tài khoản (phụ, trên Cài đặt 1) -> đóng hẳn
    a('\tCLOSESUBSCREEN(1)')
    a('\t$10 = 0')                                        # Z32 (panel thật LO34): cờ bật/tắt Cài đặt kẹt 1 -> người sau bấm Cài đặt lần đầu không mở
    a('ENDIF')
    a('IF $952 == 0')                                     # không gán tạm 0 rồi gán lại (macro nền -> tấm che nhấp nháy)
    a('\t$956 = 0')
    a('ENDIF')
    for n in range(1, N_NGUOI + 1):
        a('IF $952 == %d' % n)
        a('\t$956 = $M%d' % (VAI0 + n - 1))
        a('ENDIF')
    a('IF $956 == 0')
    a('\t$950 = 0')
    a('ELSE')
    a('\t$950 = 1')
    a('ENDIF')
    a('IF $956 == 2')
    a('\t$951 = 1')
    a('ELSE')
    a('\t$951 = 0')
    a('ENDIF')
    a('IF $950 == 0')
    a('\t$952 = 0')
    a('ENDIF')
    a('$926 = $950 - $951')
    a('IF $926 == 0')
    a('\t$927 = $932')
    a('ENDIF')
    a('IF $926 == 1')
    a('\t$927 = 1')
    a('ENDIF')
    a('IF $926 == 1')
    a('\tIF {Link2}1@W40001 == 0')
    a('\t\tIF {Link2}1@W40023 == 0')
    a('\t\t\t{Link2}1@W40023 = 1')
    a('\t\tENDIF')
    a('\tENDIF')
    a('ENDIF')
    a('IF $950 == 0')
    a('\tIF $953 == 1')
    a('\t\tOPENSCREEN(15)')
    a('\tENDIF')
    a('\tIF $954 == 0')
    a('\t\tOPENSCREEN(15)')
    a('\tENDIF')
    a('ENDIF')
    a('IF $950 == 1')
    a('\tIF $953 == 0')
    a('\t\t$854 = 0')                                     # người mới vào không thấy thông báo đổi PIN của người trước
    a('\t\t$856 = 0')                                     # Z30: PIN tạm -> macro đồng hồ mở lại màn Tài khoản SAU khi về màn 2
    a('\t\tOPENSCREEN(2)')                                # Z30: màn đăng nhập là màn NỀN -> vào xong mở màn vận hành
    a('\tENDIF')
    a('ENDIF')
    a('$953 = $950')
    a('$954 = 1')
    a('IF $853 == 1')
    a('\t$854 = 4')
    a('\tIF $851 >= 1000')                                # 09/10: 'IF a < b' biên dịch hỏng (Clock Macro Error) — chỉ dùng ==, !=, >=
    a('\t\t$854 = 0')
    a('\tENDIF')
    a('\tIF $851 != $852')
    a('\t\t$854 = 4')
    a('\tENDIF')
    for n in range(1, N_NGUOI + 1):
        a('\tIF $851 == $M%d' % (PIN0 + n - 1))
        a('\t\t$854 = 8')
        a('\tENDIF')
    a('\tIF $854 == 0')
    a('\t\t$854 = 2')
    for n in range(1, N_NGUOI + 1):
        a('\t\tIF $952 == %d' % n)
        a('\t\t\tIF $850 == $M%d' % (PIN0 + n - 1))
        a('\t\t\t\t$M%d = $851' % (PIN0 + n - 1))
        a('\t\t\t\t$854 = 1')
        a('\t\t\tENDIF')
        a('\t\tENDIF')
    a('\tENDIF')
    a('\tIF $854 == 1')
    a('\t\tIF $952 == 1')
    a('\t\t\t$M1534 = 0')
    a('\t\tENDIF')
    a('\tENDIF')
    a('\t$850 = 0')
    a('\t$851 = 0')
    a('\t$852 = 0')
    a('\t$853 = 0')
    a('ENDIF')
    a('IF $869 == 1')
    a('\t$M%d = $858' % PIN0)
    a('\t$M%d = 2' % VAI0)
    a('\t$959 = 4')
    a('\t$M1533 = 0')
    a('\t$M1534 = 1')
    a('\t$869 = 4')                                       # bit 2 = đã mở (bit 1 = sai mã) -> hai dòng báo không cùng hiện
    a('\t$863 = 0')                                       # Z31 (10/10 panel thật): mở xong tự đóng ô Mã OTL -> ô PIN hiện lại để gõ PIN tạm
    a('ENDIF')
    a('IF $863 == 0')                                     # Z29 (10/10 panel thật): thoát ô Mã OTL mà 'Sai mã.' còn đọng trên thẻ PIN
    a('\tIF $869 == 2')
    a('\t\t$869 = 0')
    a('\tENDIF')
    a('ENDIF')
    return '\n'.join(L) + '\n'


MACRO_DH = '''#v28 Z17 tai khoan (macro dong ho con cho; macro nen sat tran 512 dong)
$957 = $M1533
IF $857 == 1
	$M1533 = 0
	$959 = 0
	$857 = 0
ENDIF
$839 = $952
IF $M1534 == 1
	IF $952 == 1
		$929 = 1
	ELSE
		$929 = 0
	ENDIF
ELSE
	$929 = 0
ENDIF
IF $929 == 1
	IF $856 == 0
		$856 = 1
		OPENSCREEN(26)
		OPENSCREEN(31)
	ENDIF
ELSE
	$856 = 0
ENDIF
IF $951 == 1
	IF $873 == 1
		$860 = 2
	ELSE
		$860 = 1
	ENDIF
ELSE
	$860 = 0
	$873 = 0
ENDIF
'''
# $M1533 = so lan sai PIN (giu khi mat dien) -> $957; $857 = Lua xin xoa khoa sau 300 s; $839 = nguoi dang dang nhap (web doc qua TCP)
# Z18: $860 bit0 = chu xuong + PIN CHE (o nhap hien *), bit1 = chu xuong + bam 'Show PINs' ($873, Lua tu tat sau 10 s)
# $M1534 = 1: nguoi 1 dang dung PIN TAM (ma goi OTL) -> $929.0 khoa moi duong di, mo thang man Accounts cho toi khi doi PIN


def lua(may):
    k = json.load(open(BI_MAT, encoding='utf-8'))
    if may not in k:
        raise SystemExit('chưa có bí mật cho máy %s — python ma_mo_otl.py tao %s' % (may, may))
    return open(LUA_TK, encoding='utf-8').read().replace('__BI_MAT_MAY__', str(int(k[may])))


# ------------------------------------------------------------------ phần tử
def _tim(kit, sid, dk):
    for i in range(kit.n(sid)):
        if dk(kit.el(sid, i)[0]):
            return i
    raise SystemExit('màn %s: không thấy phần tử mẫu' % sid)


def _the(kit, sid, hop, hien):
    """Thẻ trắng có viền (chép cặp hình 326 x 132 + 324 x 130 của thẻ màn 1), ẩn / hiện theo bit."""
    x0, y0, x1, y1 = hop
    for (w, h), d in (((326, 132), 0), ((324, 130), 1)):
        i0 = _tim(kit, '1', lambda e: (W.getk(e, 'Type'), W.getk(e, 'SubType'), W.getk(e, 'Width'), W.getk(e, 'Height'),
                                       W.getk(e, 'X'), W.getk(e, 'Y')) == ('10', '2', str(w), str(h), str(8 + d), str(86 + d)))
        i = kit.op('copy_element', sid='1', index=i0, to_screen=sid, x=x0 + d, y=y0 + d,
                   props={'Width': x1 - x0 - 2 * d, 'Height': y1 - y0 - 2 * d})['to']['index']
        kit.chen_khoa(sid, i, 'VisibleLink', 1)
        kit.chen_khoa(sid, i, 'VisibleVar', hien[0])
        kit.chen_khoa(sid, i, 'VisibleCondition', 0 if hien[1] == 1 else 1)


def _gieng(kit, sid, hop, hien=None):
    """Khung nền ô nhập (chép cặp hình 116 x 56 viền + 114 x 54 lòng của ô Cooling màn 1) — ô nhập 6.1 Style 3 không tự vẽ khung."""
    x0, y0, x1, y1 = hop
    for (w, h), d in (((116, 56), 0), ((114, 54), 1)):
        i0 = _tim(kit, '1', lambda e: (W.getk(e, 'Type'), W.getk(e, 'SubType'), W.getk(e, 'Width'), W.getk(e, 'Height'),
                                       W.getk(e, 'X'), W.getk(e, 'Y')) == ('10', '2', str(w), str(h), str(702 + d), str(130 + d)))
        pr = {'Width': x1 - x0 - 2 * d, 'Height': y1 - y0 - 2 * d}
        i = kit.op('copy_element', sid='1', index=i0, to_screen=sid, x=x0 + d, y=y0 + d, props=pr)['to']['index']
        if hien:
            kit.chen_khoa(sid, i, 'VisibleLink', 1)
            kit.chen_khoa(sid, i, 'VisibleVar', hien[0])
            kit.chen_khoa(sid, i, 'VisibleCondition', 0 if hien[1] == 1 else 1)


def _mo_ta(kit, sid, i, mo_ta):
    """Z20: mô tả phần tử = cột Description của nhật ký thao tác Delta. Bản chép mang mô tả của mẫu: soi nhật ký HMIApp 09/10
    thấy dòng đăng nhập ghi 'Login · Mix&Cool timer · Set Val · ***** · *****' (giá trị đã che, mô tả SAI)."""
    if not mo_ta:
        return

    def ham(el):
        for k_, t in (('wDescTextLen0', mo_ta[0]), ('wDescTextLen1', mo_ta[1])):
            if ('\r\n%s=' % k_).encode() in el:
                el = W.setstr(el, k_, t)
        return el
    kit._sua_el(sid, i, ham)


def _o_nhap(kit, sid, hop, dia_chi, toi_da, so, an=0, hien=None, mo_ta=None):
    """Ô nhập số (chép 1:27 $M22). hien=(bit, k): chỉ hiện khi bit = k."""
    i0 = _tim(kit, '1', lambda e: W.getk(e, 'WriteVar') == '$M22')
    x0, y0, x1, y1 = hop
    _gieng(kit, sid, hop, hien)
    pr = {'Width': x1 - x0, 'Height': y1 - y0, 'WriteVar': dia_chi, 'MinValue': 0, 'MaxValue': toi_da, 'IntNum': so, 'DotNum': 0,
          'DispAsterisk': an, 'InterLockVar': 'None'}            # mẫu $M22 đã mang khoá công nhân (Z15) -> bỏ
    if hien:
        pr.update(VisibleVar=hien[0], VisibleCondition=0 if hien[1] == 1 else 1)
    i = kit.op('copy_element', sid='1', index=i0, to_screen=sid, x=x0, y=y0, props=pr)['to']['index']
    _mo_ta(kit, sid, i, mo_ta)
    return i


def _mat_nut(kit, sid, i, w, h, chinh=False, nen='card'):
    """Z19: mặt nút chữ vẽ ĐÚNG CỠ nút (mẫu 1:31 mang mặt 116 px có vòng tròn bật / tắt — nút rộng hơn thì chữ đè lên vòng tròn:
    'Log out', 'Show PINs' soi HMIApp 09/10). chinh = nút chính: nền đen chữ trắng; nen = màu nền dưới nút (góc bo)."""
    import ui_parts_v28 as P
    P._nut_trong(kit, sid, i)
    # Z45 (11/10/2026): nút chính ĐỎ OTL chữ trắng như 'Tap to enter PIN' / 'Open preheat' (bộ áo V7 — trước: đen nhám, bước V7 đổi
    # thành xám nhạt chữ than nên nút Lưu / OK lẫn với nút thường)
    mat = T.DO if chinh else 'card'
    ten = 'nut-tk_%d_%dx%d_%s' % (int(chinh), w, h, K.mau(nen).strip('#'))
    kit.dat_anh(sid, i, kit.mat_anh(ten, w, h, lambda d, S: P._khung(d, S, w, h, mat, T.DO if chinh else 'line-ctrl', 1,
                                                                    K.BO['nut']), nen=nen))
    for st in (0, 1):
        kit.chu_kieu(sid, i, 'nut', 'on-state' if chinh else 'ink', 'c', state=st)


def _nut(kit, sid, hop, dia_chi, en0, vi0, en1, vi1, hien=None, chinh=False, nen='card', mo_ta=None):
    """Nút nhiều trạng thái ghi 0/1 (chép 1:31 $M33), mặt chữ đúng cỡ."""
    import ui_parts_v28 as P
    i0 = _tim(kit, '1', lambda e: W.getk(e, 'WriteVar') == '$M33' and W.getk(e, 'Type') == '1')
    x0, y0, x1, y1 = hop
    P._vua_nut(x1 - x0, 'nut', en0, vi0, en1, vi1)
    pr = {'Width': x1 - x0, 'Height': y1 - y0, 'WriteVar': dia_chi, 'ReadVar': dia_chi,
          'ConFirmWindow': 0}                               # mẫu Auto loader có hộp 'Are you sure?' -> tắt
    i = kit.op('copy_element', sid='1', index=i0, to_screen=sid, x=x0, y=y0, props=pr)['to']['index']
    kit.text(sid, i, en=en0, vi=vi0, state=0)
    kit.text(sid, i, en=en1, vi=vi1, state=1)
    _mat_nut(kit, sid, i, x1 - x0, y1 - y0, chinh, nen)
    _mo_ta(kit, sid, i, mo_ta or (en0, vi0))
    if hien:
        kit.chen_khoa(sid, i, 'VisibleLink', 1)
        kit.chen_khoa(sid, i, 'VisibleVar', hien[0])
        kit.chen_khoa(sid, i, 'VisibleCondition', 0 if hien[1] == 1 else 1)
    return i


def _so(kit, sid, hop, dia_chi, so, hien=None, zero=0):
    i = kit.them_so(sid, hop, dia_chi, 'so-the', 'ink', 'c', so_nguyen=so, so_le=0)
    kit.op('set_prop', sid=sid, index=i, props={'LeadingZero': zero})
    if hien:
        kit.op('set_prop', sid=sid, index=i, props={'VisibleVar': hien[0], 'VisibleCondition': 0 if hien[1] == 1 else 1})
    return i


def _chu(kit, sid, hop, en, vi, vai='nhan', mau='ink', can='l', hien=('$954.0', 1), mat=None, nen=None):
    """Chữ tĩnh: mẫu chữ thường 2:27 không còn ở R0 -> dùng mẫu có ẩn/hiện, mặc định theo $954.0 (= 1 sau nhịp macro đầu)."""
    return kit.them_chu(sid, hop, en, vi, vai, mau, can, nen=nen, hien=hien, mat=mat)


def _icon_lucide(ten, co, mau_hex):
    import sys
    sys.path.insert(0, K.TK + '/icons')
    import ve_icon
    return ve_icon.ve(open('%s/%s.svg' % (LUCIDE, ten), encoding='utf-8').read(), co, mau_hex)


def _ve_hang(w, h):
    """Bảng thương hiệu (ảnh): nền đen, vạch đỏ mép phải, logo hãng chữ trắng, biểu tượng mờ làm nền, icon điện thoại / thư.
    Chữ (tên máy, tên hãng, số điện thoại, thư) là phần tử Delta đặt lên trên — sửa được trong DIAScreen."""
    from PIL import Image, ImageChops

    def ve(d, S):
        im = d._image
        d.rectangle([0, 0, w * S, h * S], fill=DEN_HANG)
        logo = Image.open(HANG['logo']).convert('RGBA')
        logo = logo.crop(logo.getbbox())
        tach = int(logo.width * 0.34)                       # khe giữa biểu tượng và chữ (đo: 31–37 % bề rộng)
        r, g, b_, al = logo.split()
        toi = ImageChops.lighter(r, ImageChops.lighter(g, b_)).point(lambda v: 255 if v < 110 else 0)
        toi.paste(0, (0, 0, tach, logo.height))             # chỉ đổi phần CHỮ đen -> trắng; biểu tượng giữ nguyên màu hãng
        chu = [Image.new('L', logo.size, v) for v in (0x44, 0x40, 0x3C)]      # Z43: chữ logo THAN ĐÁ trên nền sáng (trước: trắng)
        logo = Image.merge('RGBA', [Image.composite(chu[k_], c, toi) for k_, c in enumerate((r, g, b_))] + [al])
        # biểu tượng phóng to, mờ 6 % làm nền (cắt ở mép bảng)
        bt = logo.crop((0, 0, tach, logo.height))
        bt = bt.crop(bt.getbbox())
        rong = 330 * S
        bt = bt.resize((rong, int(bt.height * rong / float(bt.width))), Image.LANCZOS)
        mo = Image.new('RGBA', bt.size, (0x44, 0x40, 0x3C, 0))
        mo.putalpha(bt.getchannel('A').point(lambda v: int(v * 0.06)))
        im.paste(mo, (int(118 * S), int(236 * S)), mo.getchannel('A'))
        rl = 218 * S                                        # Z37 bản vẽ 'Lock screen 1024×600' (10/10): logo nhỏ lại, cao 41
        lg = logo.resize((rl, int(logo.height * rl / float(logo.width))), Image.LANCZOS)
        im.paste(lg, (36 * S, 41 * S), lg.getchannel('A'))
        # Z43: BỎ vạch đỏ dưới logo (chủ máy cấm vạch màu trang trí 11/10)
        from PIL import ImageFont                           # dòng phụ chữ in thưa (tên sản phẩm, không dịch)
        ft = ImageFont.truetype('C:/Windows/Fonts/NotoSans-Bold.ttf', 11 * S)
        x = 36 * S
        for ch in 'ROAST CONTROL SYSTEM':
            d.text((x, 224 * S), ch, font=ft, fill=T.CHU_PHU)
            x += d.textlength(ch, font=ft) + 2.6 * S
        d.rectangle([36 * S, 440 * S, 304 * S, 441 * S], fill=T.DA_DAI)
        for ten, y in (('phone', 520), ('mail', 550)):
            ic = _icon_lucide(ten, 22, T.CHU_2).resize((22 * S, 22 * S), Image.LANCZOS)
            im.paste(ic, (36 * S, y * S), ic.getchannel('A'))
        # Z43: BỎ vạch đỏ mép phải bảng (chủ máy cấm vạch / dải màu ở mép 11/10)
    return ve


def _ve_huy_hieu_khoa(w=56):
    """Z37: ổ khoá đỏ có quầng nhạt (bản vẽ 10/10) — w = cả quầng; lõi đỏ 0,82 w."""
    import ui_parts_v28 as P

    def ve(d, S):
        d.ellipse([0, 0, w * S - 1, w * S - 1], fill=T.DO_NHAT)
        m = w * 0.09
        d.ellipse([m * S, m * S, (w - m) * S - 1, (w - m) * S - 1], fill=DO_HANG)
        P._dan_icon(d, S, 'khoa', 28, 'trang', (w - 28) / 2.0, (w - 28) / 2.0)
    return ve


def man_login(kit):
    """Màn 15 (Z16 PIN + Z19 đỏ–đen): TRÁI bảng thương hiệu đen (logo, tên máy, hãng, điện thoại, thư) + vạch đỏ; PHẢI thẻ nhập
    PIN (huy hiệu ổ khoá đỏ), đồng hồ, lối 'mã gọi OTL' của chủ xưởng. Soát ui-ux-pro-max: một việc chính (nhập PIN), lỗi báo
    ngay dưới ô nhập, có đếm lùi khi khoá, nút ≥ 56 px."""
    sid = '15'
    kit.flush()

    def dich(pid, dx):
        i = kit.idx(sid, pid)
        x0, y0, x1, y1 = K.hop_cua(kit.el(sid, i)[0])
        kit.hop(sid, i, (x0 + dx, y0, x1 + dx, y1))

    for pid in ('10', '11', '13', '14', '16'):              # thẻ + tiêu đề + hai dòng chữ
        dich(pid, DX)
    for pid in ('17', '18', '1', '3', '19'):                # thẻ đồng hồ sang đáy trái của nửa phải
        dich(pid, RONG_HANG + 6 + 14 - 8)
    kit.text(sid, kit.idx(sid, '14'), en='Enter your PIN to operate the roaster.', vi='Nhập mã PIN để vận hành máy.')
    kit.text(sid, kit.idx(sid, '16'), en='Forgot your PIN? Ask the shop master.', vi='Quên PIN? Hỏi chủ xưởng.')
    # bỏ: nút 'Touch to log in' (4, 15) của hộp Login Delta · ổ khoá cũ (12) · tên máy chữ đen góc trái (8, 9)
    for i in sorted([i for i in range(kit.n(sid)) if W.getk(kit.el(sid, i)[0], 'nPartsID') in ('4', '15', '12', '8', '9')],
                    reverse=True):
        kit.op('delete_element', sid=sid, index=i)
    # ---- bảng thương hiệu
    rw = RONG_HANG + 6
    i = kit.them_den(sid, '$954.0')
    kit.hop(sid, i, (0, 0, rw, 600))
    kit.dat_anh(sid, i, kit.mat_anh('hang-dang-nhap_%dx600' % rw, rw, 600, _ve_hang(rw, 600), nen=DEN_HANG))
    _chu(kit, sid, (36, 170, 340, 214), HANG['tieu_de'][0], HANG['tieu_de'][1], 'so-the', 'ink', 'l', nen=DEN_HANG)
    _chu(kit, sid, (36, 456, 340, 480), HANG['ten'], HANG['ten'], 'nhan-dam', 'ink', 'l', nen=DEN_HANG)
    _chu(kit, sid, (36, 480, 340, 504), HANG['noi'], HANG['noi'], 'nhan', 'ink-2', 'l', nen=DEN_HANG)
    _chu(kit, sid, (68, 519, 340, 543), HANG['dt'], HANG['dt'], 'nhan-dam', 'ink', 'l', nen=DEN_HANG)
    _chu(kit, sid, (68, 549, 340, 573), HANG['email'], HANG['email'], 'nhan', 'ink', 'l', nen=DEN_HANG)
    # ---- thẻ đăng nhập
    i = kit.them_den(sid, '$954.0')
    kit.hop(sid, i, (664, 126, 720, 182))
    kit.dat_anh(sid, i, kit.mat_anh('huy-hieu-khoa_56', 56, 56, _ve_huy_hieu_khoa(56), nen='card'))

    def h(x0, y0, x1, y1):
        return (x0 + DX, y0, x1 + DX, y1)

    i = _o_nhap(kit, sid, h(387, 290, 637, 360), '$955', 65535, 5, an=1, hien=('$863.0', 0), mo_ta=('Login PIN', 'PIN đăng nhập'))
    # Z20: ô trống vẫn hiện '*' (số 0 che thành một dấu sao — như đã gõ một số). Macro xoá $955 ngay sau khi kiểm nên ô LUÔN
    # trống -> ẩn chữ của ô (màu chữ = màu giếng) + gợi ý 'Chạm để nhập PIN' (chữ tĩnh không chặn chạm). Bàn phím vẫn hiện '***'.
    gieng = K.mau('well')
    kit.op('set_state', sid=sid, index=i, props={'FontColor': int(gieng[1:3], 16) + int(gieng[3:5], 16) * 256 + int(gieng[5:7], 16) * 65536})
    _chu(kit, sid, h(389, 292, 635, 358), 'Tap to enter PIN', 'Chạm để nhập PIN', 'nhan', 'ink-2', 'c', hien=('$863.0', 0))
    _chu(kit, sid, h(274, 368, 750, 404), 'Wrong PIN - try again.', 'Sai mã PIN - nhập lại.', 'nhan-dam', 'state-fault', 'c',
         hien=('$959.0', 1), mat='card')
    _chu(kit, sid, h(274, 368, 750, 404), 'Too many wrong PINs - wait 30 s.', 'Sai quá 5 lần - chờ 30 giây.', 'nhan-dam',
         'state-fault', 'c', hien=('$959.1', 1), mat='card')
    _chu(kit, sid, h(274, 404, 560, 440), 'Try again in (s):', 'Thử lại sau (giây):', 'nhan', 'ink', 'r', hien=('$959.1', 1))
    _so(kit, sid, h(566, 404, 650, 440), '$859', 3, hien=('$959.1', 1))
    _chu(kit, sid, h(274, 404, 560, 440), 'Temporary PIN (user 1):', 'PIN tạm (người 1):', 'nhan-dam', 'ink', 'l',
         hien=('$959.2', 1), mat='card')
    _so(kit, sid, h(560, 404, 750, 440), '$858', 4, hien=('$959.2', 1))
    # khôi phục (mã gọi OTL) — thẻ trắng đè lên thẻ đăng nhập khi $863 = 1 (hình 10.2, không phải chữ mặt đặc: chữ căn giữa
    # theo chiều cao hộp sẽ đè lên các dòng bên dưới — soi ảnh HMIApp 21:51)
    _the(kit, sid, h(264, 112, 762, 468), ('$863.0', 1))
    _chu(kit, sid, h(290, 122, 740, 150), 'PIN recovery - call OTL', 'Khôi phục PIN - gọi OTL', 'nhan-dam', 'ink', 'c',
         hien=('$863.0', 1))
    _chu(kit, sid, h(290, 156, 740, 182), 'Read this code to OTL:', 'Đọc mã này cho OTL:', 'nhan', 'ink', 'c', hien=('$863.0', 1))
    _so(kit, sid, h(330, 190, 500, 240), '$864', 3, hien=('$863.0', 1), zero=1)
    _so(kit, sid, h(526, 190, 696, 240), '$865', 3, hien=('$863.0', 1), zero=1)
    _chu(kit, sid, h(290, 250, 740, 276), 'Enter the code OTL gives you:', 'Nhập mã OTL đọc cho bạn:', 'nhan', 'ink', 'c',
         hien=('$863.0', 1))
    _o_nhap(kit, sid, h(330, 282, 500, 338), '$866', 999, 3, hien=('$863.0', 1), mo_ta=('OTL code 1', 'Mã OTL 1'))
    _o_nhap(kit, sid, h(526, 282, 696, 338), '$867', 999, 3, hien=('$863.0', 1), mo_ta=('OTL code 2', 'Mã OTL 2'))
    _nut(kit, sid, h(455, 348, 571, 404), '$868', 'OK', 'OK', 'Wait', 'Chờ', hien=('$863.0', 1), chinh=True,
         mo_ta=('OTL code OK', 'Xác nhận mã OTL'))
    _chu(kit, sid, h(290, 414, 740, 458), 'Wrong code.', 'Sai mã.', 'nhan-dam', 'state-fault', 'c', hien=('$869.1', 1), mat='card')
    _chu(kit, sid, h(290, 414, 560, 458), 'Unlocked. Temporary PIN:', 'Đã mở. PIN tạm:', 'nhan-dam', 'state-run', 'r',
         hien=('$869.2', 1), mat='card')
    _so(kit, sid, h(566, 410, 740, 460), '$858', 4, hien=('$869.2', 1))
    # Z18: 'Reset' dễ hiểu lầm + trùng ý với dòng 'Forgot your PIN? Ask the shop master.' -> nói rõ đây là đường của CHỦ XƯỞNG
    _chu(kit, sid, (700, 500, 1014, 530), 'Master PIN lost?', 'Chủ xưởng mất PIN?', 'nhan', 'ink', 'r')
    _nut(kit, sid, (868, 534, 1014, 590), '$863', 'OTL code', 'Mã OTL', 'Back', 'Quay lại', nen='page',
         mo_ta=('PIN recovery', 'Khôi phục PIN'))
    _theo_ban_ve(kit, sid)


def _so_mau(hexm):
    h = K.mau(hexm).lstrip('#')
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


def _ve_cham_phim(w=24):
    def ve(d, S):
        for r in range(3):
            for c in range(3):
                x, y = 4 + c * 8, 4 + r * 8
                d.ellipse([(x - 2.3) * S, (y - 2.3) * S, (x + 2.3) * S, (y + 2.3) * S], fill='#FFFFFF')
    return ve


def _ve_chia_khoa(w=24):
    def ve(d, S):
        d.ellipse([2 * S, 4 * S, 12 * S, 14 * S], outline=T.DO, width=int(2.4 * S))
        d.line([(10.5 * S, 12.5 * S), (21 * S, 21 * S)], fill=T.DO, width=int(2.4 * S))
        d.line([(17 * S, 17.8 * S), (14.6 * S, 20.6 * S)], fill=T.DO, width=int(2.4 * S))
        d.line([(19.6 * S, 19.9 * S), (17.6 * S, 22.3 * S)], fill=T.DO, width=int(2.4 * S))
    return ve


def _anh_nho(kit, sid, hop, ten, ve, nen, hien=None):
    x0, y0, x1, y1 = hop
    i = kit.them_den(sid, '$954.0')
    kit.hop(sid, i, hop)
    kit.dat_anh(sid, i, kit.mat_anh(ten, x1 - x0, y1 - y0, ve, nen=nen))
    if hien:
        kit.chen_khoa(sid, i, 'VisibleLink', 1)
        kit.chen_khoa(sid, i, 'VisibleVar', hien[0])
        kit.chen_khoa(sid, i, 'VisibleCondition', 0 if hien[1] == 1 else 1)
    return i


def _theo_ban_ve(kit, sid):
    """Z37 (10/10/2026, chủ máy gửi bản vẽ F:\\Project\\113_HMI\\Lock screen 1024×600.pdf: "cải tiến giao diện đăng nhập").
    Toạ độ quy từ bản vẽ 1435 × 840 (× 0,714). Soát ui-ux-pro-max: primary-action (một nút chính ĐEN 'Chạm để nhập PIN' có icon
    bàn phím), error-feedback (dòng báo sai ngay dưới nút), color-not-only ('● ĐANG KHOÁ' có chữ), touch-target (nút Mã OTL giữ
    cao 56 px — bản vẽ 48), visual-hierarchy (đồng hồ lên góc trên, bỏ thẻ đồng hồ ở đáy). Ô chạm Mã OTL / OK giữ chỗ cũ."""
    kit.flush()

    def hop(pid, h):
        kit.hop(sid, kit.idx(sid, pid), h)

    def doi(pid, dy):
        x0, y0, x1, y1 = K.hop_cua(kit.el(sid, kit.idx(sid, pid))[0])
        kit.hop(sid, kit.idx(sid, pid), (x0, y0 + dy, x1, y1 + dy))

    hop('10', (385, 128, 985, 497))                        # thẻ chính + tấm che Mã OTL cùng cỡ
    hop('11', (386, 129, 984, 496))
    hop('28', (385, 128, 985, 497))
    hop('29', (386, 129, 984, 496))
    i = kit.idx(sid, '9')                                    # ổ khoá có quầng
    kit.hop(sid, i, (643, 163, 727, 247))
    kit.dat_anh(sid, i, kit.mat_anh('huy-hieu-khoa_84', 84, 84, _ve_huy_hieu_khoa(84), nen='card'))
    hop('13', (405, 262, 965, 298))
    hop('14', (405, 302, 965, 326))
    hop('16', (405, 430, 965, 454))
    for pid, h in (('12', (524, 352, 845, 414)), ('15', (525, 353, 844, 413))):   # nút chính đen
        hop(pid, h)
        kit.op('set_prop', sid=sid, index=kit.idx(sid, pid), props={'BorderColor': _so_mau(T.DO), 'RoundRadius': 10})   # Z43 V7: nút chính ĐỎ
        kit.op('set_state', sid=sid, index=kit.idx(sid, pid), props=dict({k_: _so_mau(T.DO) for k_ in K.FILLK}))
    hop('20', (524, 352, 845, 414))
    kit.op('set_state', sid=sid, index=kit.idx(sid, '20'), props={'FontColor': _so_mau(T.DO)})
    hop('21', (626, 354, 840, 412))
    kit.chu_kieu(sid, kit.idx(sid, '21'), 'nhan-dam', 'on-header', 'l', state=0)
    _anh_nho(kit, sid, (592, 371, 616, 395), 'cham-phim_24', _ve_cham_phim(), T.DO, hien=('$863.0', 0))
    for pid in ('22', '23', '24', '25', '26', '27'):         # báo sai / khoá / PIN tạm ngay dưới nút
        doi(pid, 54)
    for pid in [str(p) for p in range(30, 45)]:             # khung Mã OTL dời theo thẻ (vẫn chứa điểm chạm cũ)
        doi(pid, 20)
    hop('1', (428, 28, 700, 62))                             # đồng hồ lên góc trên (giờ to), bỏ thẻ trắng + icon nền trắng ở đáy
    kit.chu_kieu(sid, kit.idx(sid, '1'), 'tieu-de', 'ink', 'l', state=0)
    hop('3', (428, 62, 700, 86))
    for i in sorted([kit.idx(sid, p) for p in ('17', '18', '19')], reverse=True):
        kit.op('delete_element', sid=sid, index=i)
    kit.flush()
    _anh_nho(kit, sid, (390, 42, 418, 70), 'dong-ho_28_page', lambda d, S: d._image.paste(*(lambda ic: (ic, (0, 0), ic))(
        _icon_lucide('clock', 28, K.mau('ink')).resize((28 * S, 28 * S)))), 'page')
    _anh_nho(kit, sid, (377, 544, 389, 556), 'cham-do_12', lambda d, S: d.ellipse([0, 0, 12 * S - 1, 12 * S - 1], fill=T.DO), 'page')
    _chu(kit, sid, (396, 537, 640, 563), 'LOCKED', 'ĐANG KHOÁ', 'nhan-dam', 'ink-2', 'l')
    hop('45', (540, 537, 804, 563))
    i = kit.idx(sid, '46')                                   # soi LO40: chìa khoá dính chữ 'OTL code' -> nút rộng 176, icon lề trái
    kit.hop(sid, i, (816, 521, 992, 577))
    _mat_nut(kit, sid, i, 176, 56, False, 'page')
    _anh_nho(kit, sid, (830, 537, 854, 561), 'chia-khoa_24', _ve_chia_khoa(), 'card', hien=('$863.0', 0))


def man_tai_khoan(kit):
    """Màn 31 Accounts = nhân bản màn 1 (đầu + thanh dưới + 9 khung thẻ), thay ruột."""
    kit.op('clone_screen', sid='1', new_id=MAN_TK, name_en='Accounts', name_vi='Tai khoan')
    sid = MAN_TK
    kit.flush()
    giu = []
    for i in range(kit.n(sid)):
        e = kit.el(sid, i)[0]
        x, y = int(float(W.getk(e, 'X') or 0)), int(float(W.getk(e, 'Y') or 0))
        w, h = int(float(W.getk(e, 'Width') or 0)), int(float(W.getk(e, 'Height') or 0))
        ty = (W.getk(e, 'Type'), W.getk(e, 'SubType'))
        than = 86 <= y < 515
        khung = ty == ('10', '2') and (w, h) in ((326, 132), (324, 130))
        dau_xoa = y < 86 and (420 <= x < 730)                         # nút Web / Parameters / nhãn của chúng
        ghi_chu = (x, y) == (731, 54)                                 # '# = outside allowed range' không thuộc màn này
        if (than and not khung) or dau_xoa or ghi_chu:
            continue
        giu.append(i)
    for i in sorted(set(range(kit.n(sid))) - set(giu), reverse=True):
        kit.op('delete_element', sid=sid, index=i)
    # tiêu đề
    for i in range(kit.n(sid)):
        if W.getk(kit.el(sid, i)[0], 'nPartsID') == '400':
            kit.text(sid, i, en='Settings · Accounts', vi='Cài đặt · Tài khoản')
    # thẻ 1: đang đăng nhập
    _chu(kit, sid, (20, 96, 320, 122), 'Signed in', 'Đang đăng nhập', 'nhan-dam')
    _chu(kit, sid, (20, 140, 120, 186), 'User', 'Người', 'nhan')
    _so(kit, sid, (120, 130, 200, 186), '$952', 2)
    j = kit.them_den(sid, '$951', ('Worker', 'Công nhân'), ('Master', 'Chủ xưởng'))
    kit.hop(sid, j, (206, 144, 326, 172))
    kit.op('set_prop', sid=sid, index=j, props={'Style': 3})
    for st in (0, 1):                                      # chữ mực cả hai trạng thái (trạng thái 1 mặc định chữ trắng -> mất chữ 'Master')
        kit.chu_kieu(sid, j, 'nhan-dam', 'ink', 'l', state=st)
    # thẻ 2 + 3: đổi PIN của mình
    _chu(kit, sid, (361, 96, 663, 122), 'Change my PIN', 'Đổi PIN của tôi', 'nhan-dam')
    # Z18: thứ tự đọc trái -> phải Current, New, Repeat, Save (trước: Save nằm giữa ô cũ và ô mới; nhãn chỗ trên chỗ dưới)
    _o_nhap(kit, sid, (361, 130, 477, 186), '$850', 65535, 5, an=1, mo_ta=('Current PIN', 'PIN hiện tại'))
    _chu(kit, sid, (361, 188, 477, 212), 'Current', 'Hiện tại', 'nhan', 'ink', 'c')
    _o_nhap(kit, sid, (497, 130, 613, 186), '$851', 65535, 5, an=1, mo_ta=('New PIN', 'PIN mới'))
    _chu(kit, sid, (497, 188, 613, 212), 'New', 'Mới', 'nhan', 'ink', 'c')
    _chu(kit, sid, (702, 96, 1004, 122), 'PIN: 1000 ... 65535', 'PIN: 1000 ... 65535', 'nhan-dam')
    _o_nhap(kit, sid, (702, 130, 818, 186), '$852', 65535, 5, an=1, mo_ta=('Repeat new PIN', 'Nhập lại PIN mới'))
    _chu(kit, sid, (702, 188, 818, 212), 'Repeat', 'Nhập lại', 'nhan', 'ink', 'c')
    _nut(kit, sid, (868, 130, 1004, 186), '$853', 'Save', 'Lưu', 'Wait', 'Chờ', chinh=True, mo_ta=('Save my PIN', 'Lưu PIN của tôi'))
    for bit, en, vi, mau in ((0, 'PIN changed.', 'Đã đổi PIN.', 'state-run'), (1, 'Current PIN is wrong.', 'PIN hiện tại sai.', 'state-fault'),
                             (2, 'New PINs differ / too short.', 'PIN mới không khớp / ngắn.', 'state-fault'),
                             (3, 'PIN already used.', 'PIN đã có người dùng.', 'state-fault')):
        _chu(kit, sid, (702, 96, 1004, 122), en, vi, 'nhan-dam', mau, 'l', hien=('$854.%d' % bit, 1), mat='card')
    # hàng 2–3: bảng người dùng — CHỈ chủ xưởng (hiện PIN số thật)
    the = [(8, 228), (349, 228), (690, 228), (8, 370), (349, 370)]
    for k_, (x0, y0) in enumerate(the):
        for r in range(2):
            n = 2 * k_ + r + 1
            y = y0 + 8 + r * 62
            _chu(kit, sid, (x0 + 12, y + 14, x0 + 66, y + 42), 'U%d' % n, 'N%d' % n, 'nhan-dam', hien=('$951.0', 1))
            _o_nhap(kit, sid, (x0 + 66, y, x0 + 146, y + 56), '$M%d' % (VAI0 + n - 1), 2, 1, hien=('$951.0', 1),
                    mo_ta=('User %d role' % n, 'Vai người %d' % n))
            # Z18 (chủ máy 09/10: 'người kế bên đứng xem được thì sao'): PIN trong bảng CHE '*' ($860.0); số thật chỉ hiện khi
            # chủ xưởng bấm 'Show PINs' ($860.1, tự che lại sau 10 s). Ô che -> bàn phím không hiện PIN cũ, nhật ký ghi '*****'.
            hp = (x0 + 156, y, x0 + 314, y + 56)
            _o_nhap(kit, sid, hp, '$M%d' % (PIN0 + n - 1), 65535, 5, an=1, hien=('$860.0', 1), mo_ta=('User %d PIN' % n, 'PIN người %d' % n))
            _gieng(kit, sid, hp, ('$860.1', 1))
            _so(kit, sid, hp, '$M%d' % (PIN0 + n - 1), 5, hien=('$860.1', 1))
    _chu(kit, sid, (702, 374, 1004, 418), 'Role: 2 master · 1 worker · 0 off' + K.CRLF + 'PIN 1000 ... 65535',
         'Vai: 2 chủ · 1 thợ · 0 tắt' + K.CRLF + 'PIN 1000 ... 65535', 'nhan', 'ink', 'l', hien=('$951.0', 1))
    # Z45 (11/10/2026, soát trên bộ mô phỏng): nút cũ (702, 448 .. 504) thò 3 px khỏi đáy thẻ (thẻ 371 .. 501) -> nút lên 430 .. 486
    # (lề dưới 15 px); dòng báo từ chối dời lên ĐÚNG chỗ dòng 'Role …' (mặt thẻ đặc, che dòng đó trong 6 s) thay vì chen giữa
    _nut(kit, sid, (702, 430, 858, 486), '$873', 'Show PINs', 'Hiện PIN', 'Hide PINs', 'Che PIN', hien=('$951.0', 1))
    # Z17: bảng người dùng bị Lua từ chối (trả về giá trị cũ) -> báo đỏ 6 s ($855: bit0 PIN ngắn, bit1 PIN trùng, bit2 chủ xưởng cuối)
    for bit, en, vi in ((0, 'Rejected: PIN 1000 ... 65535.', 'Từ chối: PIN 1000 ... 65535.'),
                        (1, 'Rejected: PIN already used.', 'Từ chối: PIN đã có người dùng.'),
                        (2, 'Rejected: keep one master.', 'Từ chối: phải còn 1 chủ xưởng.')):
        _chu(kit, sid, (702, 374, 1004, 418), en, vi, 'nhan-dam', 'state-fault', 'l', hien=('$855.%d' % bit, 1), mat='card')
    # Z17: đang dùng PIN TẠM (mã gọi OTL) -> phải đổi ngay; khoá nút Operate của màn này (thanh dưới khoá ở dung())
    _chu(kit, sid, (20, 188, 324, 214), 'Temporary PIN - change it now.', 'PIN tạm - đổi ngay.', 'nhan-dam',
         'state-fault', 'l', hien=('$929.0', 1), mat='card')
    i_op = _tim(kit, sid, lambda e: W.getk(e, 'GoToScreenID') == '2')
    kit.khoa(sid, i_op, '$929.0', 0, 1)
    _chu(kit, sid, (8, 228, 1016, 510), 'User list - master only', 'Danh sách người dùng - chỉ chủ xưởng', 'nhan', 'muted', 'c',
         hien=('$926.0', 1), mat='card')
    # Đăng xuất (đầu màn, chỗ nút Web cũ)
    _nut(kit, sid, (562, 15, 718, 71), '$958', 'Log out', 'Đăng xuất', 'Log out', 'Đăng xuất', nen='page')


def nut_mo_tai_khoan(kit):
    """Màn 1 Settings: nút 'Accounts' (chuyển màn 31) cạnh nút Web."""
    import ui_r0 as R0
    for j in range(kit.n('1')):
        if W.getk(kit.el('1', j)[0], 'nPartsID') == '400':              # tiêu đề: 'Settings · Machine functions' ngắt dòng khi hẹp
            kit.hop('1', j, (106, 8, 410, 78))
            kit.text('1', j, en='Settings', vi='Cài đặt')
    i0 = _tim(kit, '1', lambda e: W.getk(e, 'GoToScreenID') == '2')
    x0, y0, w, h = 440, 8, 70, 70
    i = kit.op('copy_element', sid='1', index=i0, to_screen='1', x=x0, y=y0,
               props={'Width': w, 'Height': h, 'GoToScreenID': MAN_TK, 'GoToScreenName': 'Accounts'})['to']['index']

    def ve(d, S):
        R0.P._khung(d, S, w, h, 'card', 'line-ctrl', 1, R0.BO['nut'])
        R0.P._dan_icon(d, S, 'nguoi-dung', 28, 'muc', (w - 28) / 2.0, 10)
    kit.dat_anh('1', i, kit.mat_anh('tai-khoan_%dx%d' % (w, h), w, h, ve), states=[0])
    kit.text('1', i, en='', vi='', state=0)
    _chu(kit, '1', (x0 + 2, y0 + 43, x0 + w - 2, y0 + 63), 'Account', 'T.khoản', 'nhan', 'ink', 'c')
    return i


def nut_ve_van_hanh(kit):
    """Lỗi có sẵn v28 (đo HMIApp 09/10 21:5x): Settings -> Operate -> Settings: lần bấm Settings sau KHÔNG mở (ô bật / tắt $10 còn 1,
    nút Operate không trả về 0 như nút 'Open preheat'). Mọi nút chuyển màn 2 trên màn phụ chưa có macro -> '$10 = 0'
    (màn 31 Accounts: đóng luôn 31 và 1). Trả số nút đã sửa."""
    import sys
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
    import t_alarm_macro as TM
    n = 0
    for sid in ('1', '5', '9', '10', '24', '25', '30', MAN_TK):
        kit.flush()
        for i in range(kit.n(sid)):
            e = kit.el(sid, i)[0]
            if W.getk(e, 'GoToScreenID') == '2' and (W.getk(e, 'AfterExecMacroLen') or '0') == '0':
                ma = ('CLOSESUBSCREEN(%s)\nCLOSESUBSCREEN(1)\n$10 = 0' % MAN_TK) if sid == MAN_TK else '$10 = 0'
                kit.flush()
                kit.ini, _ = TM.op_macro_write(kit.ini, ma, sid=sid, index=i, kind='AfterExecMacro')
                n += 1
    return n


def login_man_nen(kit, sid='15'):
    """Z30 (10/10 panel thật LO32): màn đăng nhập là MÀN PHỤ đè lên màn vận hành 2 -> panel thật vẽ lẫn hai lớp (đăng xuất xong lộ
    nút ± / 'FCs °C' của màn 2 và cắt chữ bảng thương hiệu; bàn phím số đóng để lại mảnh màn 2; khởi động lộ đèn chế độ) và người
    vào sau rơi vào màn Tài khoản còn mở của phiên trước. HMIApp ghép lớp đúng nên bài mô phỏng không thấy. Đổi thành MÀN NỀN riêng
    (khoá = chuyển hẳn sang màn 15; vào xong macro mở màn 2) — khoá phần đầu như màn nền 6: ScreenType 0, IsSubScreen 0, bỏ khoá
    riêng của màn phụ."""
    kit.flush()
    a_, e_, bnd, i, j = W.screen_range(kit.ini, sid)
    blk = bytes(kit.ini[bnd[i][0]:bnd[i][1]])
    if W.getk(blk, 'IsSubScreen') != '1':
        raise SystemExit('màn %s không còn là màn phụ — kiểm lại bước Z30' % sid)
    blk = W.setk(W.setk(blk, 'ScreenType', '0'), 'IsSubScreen', '0')
    for k in (b'Width', b'Height', b'CenterSubScreen', b'SubScreenX', b'SubScreenY', b'AutoCloseTime'):
        blk, n = re.subn(rb'\r\n' + k + rb'=[^\r]*', b'', blk)
        if n != 1:
            raise SystemExit('màn %s: khoá %s có %d lần (mong 1)' % (sid, k.decode(), n))
    kit.ini = kit.ini[:bnd[i][0]] + blk + kit.ini[bnd[i][1]:]


def dung(kit, may='BAN-THU-0910'):
    import ui_g3 as G3
    G3.noi_cuoi_macro(kit, 'BackgroundMacro', macro())
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_DH)
    man_login(kit)
    login_man_nen(kit)
    man_tai_khoan(kit)
    nut_mo_tai_khoan(kit)
    n_ve = nut_ve_van_hanh(kit)
    # Z17: PIN tạm chưa đổi -> khoá 3 nút điều hướng của thanh dưới màn 2 (Settings, Profiles, Alarms); nút thiết bị vẫn bấm được
    n_khoa = 0
    kit.flush()
    for i in range(kit.n('2')):
        e = kit.el('2', i)[0]
        if (W.getk(e, 'WriteVar') == '$10' or W.getk(e, 'GoToScreenID') in ('6', '23')) and W.getk(e, 'Type') == '1' \
                and (W.getk(e, 'InterLockVar') or '') in ('', 'None'):
            kit.khoa('2', i, '$929.0', 0, 1)
            n_khoa += 1
    return {'man_login': 15, 'man_tai_khoan': MAN_TK, 'nut_ve_van_hanh_tra_$10': n_ve, 'khoa_khi_pin_tam': n_khoa}
