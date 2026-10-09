# -*- coding: utf-8 -*-
"""THÀNH PHẦN v28 (AP2) — mỗi thành phần của STYLEGUIDE §6 / KE-HOACH §5.6 là MỘT hàm, nhận Kit28.

Quy ước:
  · Hàm KHÔNG đổi địa chỉ, macro, khoá của phần tử có sẵn — chỉ hình học, font, màu, chữ, ảnh. Đổi chức năng
    (khoá B12/B13, con trỏ đồ thị…) chỉ qua hàm riêng của Kit và phải có trong thiet-ke/cho-phep-doi-chuc-nang.json.
  · Hộp lấy từ bảng L của v28_layout.py (đóng băng ở G1); hàm nhận hộp làm tham số để dùng lại ở màn khác.
  · Mặt nút nhiều trạng thái = ảnh PIL (khung + icon + đèn); chữ đổi theo ngôn ngữ là chữ của phần tử (TK5).
  · Trả về danh sách nPartsID của khối nền đã thêm (để xếp lớp xuống dưới bằng k.lop).
Luật đo ở AP2 (ảnh HMIApp thật, thu-nghiem/AP2/):
  · Chữ nút căn trên / dưới nằm sát mép 1–3 px, chạm viền (PH-44) -> nhãn đặt lệch tâm là PHẦN TỬ RIÊNG căn giữa trong
    hộp của nó: chữ tĩnh (nhãn cố định) hoặc đèn 2 trạng thái đọc cùng địa chỉ với nút (nhãn đổi theo trạng thái).
    Chữ tĩnh và đèn đặt trên nút KHÔNG chặn chạm (đo: chạm ô lệnh qua nhãn, chạm nút chế độ qua đèn lý do).
  · Chữ của chính nút chỉ dùng căn giữa (tab, nút chữ, nút xác nhận).
  · Dòng chữ không vừa hộp bị Delta ngắt giữa từ (PH-42) -> Kit tự ngắt ở dấu cách; hàm ở đây chỉ truyền lề mong muốn.
  · Arial Narrow chỉ có tác dụng với chữ vẽ lúc chạy (đèn, ô số, chữ tĩnh cách 'chay') và chỉ cho chuỗi Latin-1.
"""
import math
import os

from PIL import Image

import ui_kit_v28 as K
from ui_kit_v28 import W
from ui_kit_v28 import mau, BO, TK

S_ICON = {'the': 24, 'dieu-huong': 28, 'cong-tru': 28}
LE = 8                                                   # lề chữ tới khung chứa (R-QA-04)
LUI_DO_THI = 3                                           # đồ thị 9.1 lùi vào trong thẻ nền (ĐNTĐ-37, L29)


# ------------------------------------------------------------------ vẽ mặt nút (PIL 4×)
def _dan_icon(d, S, ten, co, mau_icon, x, y):
    """Dán icon AP1 (RGBA) lên ảnh đang vẽ ở 4×: phóng icon bản 4 lần cỡ để nét vẫn 2 px sau khi thu."""
    f = '%s/icons/%s_%d_%s.png' % (TK, ten, co, mau_icon)
    ic = Image.open(f).convert('RGBA').resize((co * S, co * S), Image.LANCZOS)
    d._image.paste(ic, (int(x * S), int(y * S)), ic)


def _khung(d, S, w, h, nen, vien, day, bo):
    o = day * S / 2.0
    d.rounded_rectangle([o, o, w * S - o - 1, h * S - o - 1], radius=bo * S, fill=mau(nen),
                        outline=mau(vien) if vien else None, width=int(round(day * S)) if vien else 0)


def _cham(d, S, cx, cy, r, dac, mau_dac='state-run', mau_rong='line-ctrl', day=2):
    box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
    if dac:
        d.ellipse(box, fill=mau(mau_dac))
    else:
        d.ellipse(box, outline=mau(mau_rong), width=int(day * S))


def _nut_trong(k, sid, idx):
    """Nút mặt ảnh: Style 3 (không sơn mặt) + chữ vẽ lúc chạy (UseBMPText=0 — chữ nút mượt, T-BTN). Khoá chưa có thì
    chèn trước antialiasing (setk nối cuối khối — sai thứ tự Delta tự lưu, DG5)."""
    k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
    k.chen_khoa(sid, idx, 'UseBMPText', 0)
    # R-COL-07: không nhấp nháy đảo màu. 'Twinkles' của Delta là XOR màu (Phụ lục B) — nút 2:42 'Mở cửa trống' của v26 mang
    # Twinkles=1 ở trạng thái BẬT nên ô lệnh v28 hiện nền ĐEN viền TÍM từng nhịp (PH-57, lộ ra ở ảnh trạng thái c)
    k.op('set_state', sid=str(sid), index=idx, props={'Twinkles': 0})


def _vua_nut(w, vai, *chuoi):
    """Chữ căn giữa của chính nút (vẽ lúc chạy) phải vừa bề rộng nút trừ lề 8 + 8; không vừa thì Delta ngắt giữa từ."""
    co, dam = K.VAI[vai]
    for t in chuoi:
        r = K.rong_chu(t, co, dam, 0, 'chay', True)
        if r > w - 2 * LE:
            raise K.LoiKit('chữ nút %r rộng ~%d px > %d px (nút %d px trừ lề): đổi chữ hoặc nới nút' % (t, r, w - 2 * LE, w))


def _den_chu(k, sid, idx, hop, vai, mau_, can='c'):
    """Đèn 2.x làm NHÃN đổi theo trạng thái: mặt trong suốt, chữ căn trong hộp của đèn (vẽ lúc chạy)."""
    k.hop(sid, idx, hop)
    k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
    k.chu_kieu(sid, idx, vai, mau_, can)


# ------------------------------------------------------------------ khung màn
def man_chinh(k, sid):
    """Nền trang #DADDE1 (D8)."""
    k.nen_man(sid, 'page')


def the(k, sid, hop, vien='line-card'):
    """Thẻ trắng bo 8, viền 1 px line-card (R-SHP-01)."""
    return k.pid(sid, k.khoi(sid, hop, 'card', vien, BO['the'], vai='the'))


def net(k, sid, hop, mau_):
    """Nét mảnh 1–2 px (vạch chia, vạch mẫu chú giải): hình 10.2 CÓ viền cùng màu. Đo AP2: hình 10.2 không viền rộng hoặc
    cao 1 px KHÔNG được runtime vẽ (vạch chia điều hướng và vạch mẫu RoR biến mất); bật viền 1 px thì nét hiện."""
    return k.khoi(sid, hop, mau_, mau_, 0, vai='net')


def gieng(k, sid, hop, khoa=False):
    """Giếng nhập số bo 6, viền line-ctrl; khoa=True: ô chỉ hiển thị (nền thẻ, viền line-card)."""
    return k.pid(sid, k.khoi(sid, hop, 'card' if khoa else 'well', 'line-card' if khoa else 'line-ctrl', BO['gieng'], vai='gieng'))


def chu(k, sid, hop, en, vi, vai='nhan', mau_='ink', can='l', nen=None, hep=False, **them):
    """Chữ tĩnh trang trí (mượt; màu nền, ngắt dòng, bù lệch căn lề do Kit lo). Font Noto: nhãn ngắn ở chỗ chật theo K.NHAN_NOTO."""
    en, vi = K.nhan(en, vi)
    return k.them_chu(sid, hop, en, vi, vai, mau_, can, nen, hep, **them)


def icon(k, sid, x, y, ten, co=24, mau_icon='muc', nen='card'):
    """Icon tĩnh AP1 tại (x, y), làm phẳng lên màu ô nen (Delta không trộn alpha). Chỉ hiển thị."""
    return k.them_icon(sid, x, y, ten, co, mau_icon, nen)


def o_so(k, sid, idx, hop, vai='so-the', mau_='ink', can='c', hep=False):
    """Ô số / ô nhập có sẵn: đặt hộp + font theo vai; mặt trong suốt (giếng vẽ bằng khối riêng bên dưới)."""
    k.hop(sid, idx, hop)
    k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
    k.chu_kieu(sid, idx, vai, mau_, can, hep=hep)
    K.SO_KIT.add((str(sid), k.pid(sid, idx)))       # hộp do nơi gọi tính theo số thực tế -> ui_font không hạ cỡ theo mẫu '888…'


# ------------------------------------------------------------------ dải trạng thái (D14) — chỉ hiển thị
def dai_trang_thai(k, sid, chip_idx, huy_hieu_idx=None, so_canh_bao_idx=None, chip_chu=None):
    """Dải 40 px góc trên phải: chip chế độ (2 trạng thái theo W40023: VIỀN = rang thường, ĐẶC = rang tự động — R-MOD-03)
    + huy hiệu cảnh báo (viền xám / nền đỏ) + số cảnh báo. chip_idx, huy_hieu_idx: đèn 2.x đọc địa chỉ (AP3 chọn).
    chip_chu = ((EN, VI) trạng thái 0, (EN, VI) trạng thái 1)."""
    nen = [k.pid(sid, k.khoi(sid, L_('dai-trang-thai'), 'header', None, BO['the'], vai='dai-trang-thai'))]
    c = L_('chip-che-do')
    w, h = c[2] - c[0], c[3] - c[1]
    r = BO['vien-trang-thai'] + 4
    p0 = k.mat_anh('chip_thuong', w, h, lambda d, S: _khung(d, S, w, h, 'header', 'on-header', 1.5, r), nen='header')
    p1 = k.mat_anh('chip_tu-dong', w, h, lambda d, S: _khung(d, S, w, h, 'on-header', None, 0, r), nen='header')
    k.hop(sid, chip_idx, c)
    k.op('set_prop', sid=str(sid), index=chip_idx, props={'Style': 3})
    k.dat_anh(sid, chip_idx, p0, states=[0])
    k.dat_anh(sid, chip_idx, p1, states=[1])
    st0, st1 = chip_chu or (('MANUAL ROAST', 'RANG THƯỜNG'), ('AUTO ROAST', 'RANG TỰ ĐỘNG'))
    _vua_nut(w, 'nhan-dam', *(st0 + st1))
    k.text(sid, chip_idx, en=st0[0], vi=st0[1], state=0)
    k.text(sid, chip_idx, en=st1[0], vi=st1[1], state=1)
    k.chu_kieu(sid, chip_idx, 'nhan-dam', 'on-header', 'c', state=0)
    k.chu_kieu(sid, chip_idx, 'nhan-dam', 'header', 'c', state=1)
    k.ghi_vai(sid, chip_idx, 'chip-che-do', mat_st={'0': 'header', '1': 'on-header'})
    if huy_hieu_idx is not None:
        hb = L_('huy-hieu')
        w2, h2 = hb[2] - hb[0], hb[3] - hb[1]

        def mat(dac):
            def ve(d, S):
                _khung(d, S, w2, h2, 'state-fault' if dac else 'header', None if dac else 'on-header-2', 1, r)
                _dan_icon(d, S, 'canh-bao', 24, 'trang', 12, 3)
            return ve
        k.hop(sid, huy_hieu_idx, hb)
        k.op('set_prop', sid=str(sid), index=huy_hieu_idx, props={'Style': 3})
        k.dat_anh(sid, huy_hieu_idx, k.mat_anh('huy-hieu_0', w2, h2, mat(False), nen='header'), states=[0])
        k.dat_anh(sid, huy_hieu_idx, k.mat_anh('huy-hieu_1', w2, h2, mat(True), nen='header'), states=[1])
        k.text(sid, huy_hieu_idx, en='', vi='')
        k.ghi_vai(sid, huy_hieu_idx, 'huy-hieu')
    if so_canh_bao_idx is not None:
        hb = L_('huy-hieu')
        k.hop(sid, so_canh_bao_idx, (hb[0] + 40, hb[1], hb[2], hb[3]))
        k.op('set_prop', sid=str(sid), index=so_canh_bao_idx, props={'Style': 3})
        k.chu_kieu(sid, so_canh_bao_idx, 'nut', 'on-header', 'c')
    return nen


# ------------------------------------------------------------------ khối PV (BT / ET)
def the_pv(k, sid, hop, so_idx, ror_idx, kenh, nhan_en, nhan_vi):
    """Thẻ 138×84: nhãn 16 đậm ink-2, số 48 đậm MÀU KÊNH căn giữa (R-COL-05, D13), 'RoR x.x' 16 (nhãn + khe 4 px + số)."""
    nen = [the(k, sid, hop)]
    chu(k, sid, (hop[0] + LE, hop[1] + 3, hop[2] - LE, hop[1] + 23), nhan_en, nhan_vi, 'nhan-dam', 'ink-2', 'l', mot_dong=True)
    o_so(k, sid, so_idx, (hop[0] + 4, hop[1] + 21, hop[2] - 4, hop[1] + 65), 'pv', kenh, 'c')
    wl = int(math.ceil(k.rong('RoR', 16, 0, True))) + 1
    chu(k, sid, (hop[0] + LE, hop[1] + 63, hop[0] + LE + wl, hop[1] + 82), 'RoR', 'RoR', 'nhan', 'ink-2', 'l', mot_dong=True)
    o_so(k, sid, ror_idx, (hop[0] + LE + wl + 4, hop[1] + 63, hop[2] - LE, hop[1] + 82), 'nhan', 'ink-2', 'l')
    return nen


# ------------------------------------------------------------------ bộ ± (R-MOD-06: khoá theo TỪNG cơ cấu)
def nut_cong_tru(k, sid, idx, hop, dau):
    """Nút 70×70 mặt trắng viền line-ctrl, icon 'cong'/'tru' 28 ở giữa. Biển cấm của Delta tự vẽ ở giữa khi khoá."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]

    def ve(d, S):
        _khung(d, S, w, h, 'card', 'line-ctrl', 1, BO['nut'])
        _dan_icon(d, S, dau, 28, 'muc', (w - 28) / 2.0, (h - 28) / 2.0)
    k.hop(sid, idx, hop)
    k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
    k.dat_anh(sid, idx, k.mat_anh('nut_%s_%dx%d' % (dau, w, h), w, h, ve))
    k.text(sid, idx, en='', vi='')
    k.ghi_vai(sid, idx, 'nut-cong-tru', mat='card')


def dong_thuc(k, sid, o, so_idx, so_mau, don_vi, hep=False, le_toi_thieu=LE, nhan=('Actual', 'Thực')):
    """Dòng 'Thực 53 %' trong giếng o: nhãn chữ tĩnh căn PHẢI + ô số căn phải (rộng theo chuỗi mẫu so_mau) + đơn vị chữ
    tĩnh căn trái; cả cụm căn giữa giếng theo nhãn dài nhất. hep=True: ô số dùng Arial Narrow (vẽ lúc chạy, Latin-1).
    Lề cụm tới khung < le_toi_thieu -> LoiKit (R-QA-04; ngoại lệ phải có ĐNTĐ)."""
    nhan = K.nhan(*nhan)
    y0, y1 = o[1] + 49, o[1] + 68
    wl = max(k.rong(t, 16, 0) for t in nhan)
    wn = K.rong_chu(so_mau, 16, 0, hep, 'chay', True)
    wu = max(k.rong(t, 16, 0) for t in don_vi)
    khe = 4
    rong_cum = wl + khe + wn + khe + wu
    le = (o[2] - o[0] - rong_cum) / 2.0
    if le < le_toi_thieu - 0.5:
        raise K.LoiKit('dòng %r %s %r rộng ~%d px trong giếng %d px: lề %.1f < %d (R-QA-04)' % (nhan[0], so_mau, don_vi[0], rong_cum, o[2] - o[0], le, le_toi_thieu))
    xl = int(round(o[0] + le + wl))                        # mép phải mực của nhãn
    chu(k, sid, (o[0] + 2, y0, xl, y1), nhan[0], nhan[1], 'nhan', 'ink-2', 'r', mot_dong=True)
    xn = int(round(xl + khe + wn))
    o_so(k, sid, so_idx, (xl + khe - 2, y0, xn + 1, y1), 'nhan', 'ink-2', 'r', hep=hep)
    xu = xn + khe
    chu(k, sid, (xu, y0, min(o[2] - 2, xu + int(math.ceil(max(k.rong(t, 16, 0, True) for t in don_vi))) + 1), y1),
        don_vi[0], don_vi[1], 'nhan', 'ink-2', 'l', mot_dong=True)
    return le


def bo_cong_tru(k, sid, ten, tru_idx, o_idx, cong_idx, nhan, thuc=None, nguon=None, khoa=False, don_vi=('%', '%')):
    """Hàng ± theo L[ten] = {'tru','o','cong'}: [−] 70 · ô 116 (nhãn trục, nguồn, giá trị cài 32, 'Thực …') · [+] 70.
    khoa=True (gas khi W40015 = 2): ô thành ô hiển thị nền thẻ; khoá B13 đặt bằng k.khoa (danh sách cho phép MOD-06a).
    thuc = (ô số, chuỗi mẫu dài nhất, (đơn vị EN, VI), hep, lề tối thiểu) — xem dong_thuc.
    nguon = (đèn word đọc nguồn 0/1, bit 'tự động' hoặc None, ((EN, VI) 0, (EN, VI) 1, (EN, VI) tự động)[, đèn bit]) — chữ
    nguồn 3 giá trị: đèn 2 trạng thái + MỘT chữ tĩnh mặt đặc màu nền chỉ hiện khi bit = 1, nằm trên đèn và che đèn
    (v26 không có đèn từ 3 trạng thái; ẩn/hiện chữ tĩnh theo coil là cơ chế v26 đang dùng). Chỉ hiển thị.
    Phần tử thứ 4 (đèn kiểu BIT đọc cùng coil): dùng đèn có mặt ảnh đặc thay cho chữ tĩnh — cần khi chữ tĩnh dạng ảnh
    không đủ chỗ ('Tự động' 67 px + đệm của mặt đặc không vừa cạnh nhãn 'Gas')."""
    b = K.L[ten]
    if khoa:                                                 # CX-08: thành phần có giao diện khoá tự kiểm khoá đã đặt thật chưa
        ks = [k.co_khoa(sid, i_) for i_ in (tru_idx, o_idx, cong_idx)]
        if None in ks or len({x[:2] for x in ks}) != 1:
            raise K.LoiKit('bo_cong_tru(%s, khoa=True): ba phần tử [−] · ô · [+] phải khoá CÙNG coil, cùng chiều bằng k.khoa() '
                           'trước khi dựng: %r' % (ten, ks))
    nut_cong_tru(k, sid, tru_idx, b['tru'], 'tru')
    nut_cong_tru(k, sid, cong_idx, b['cong'], 'cong')
    o = b['o']
    mat = 'card' if khoa else 'well'
    nen = [gieng(k, sid, o, khoa)]
    o_so(k, sid, o_idx, o, 'so-the', 'ink', 'c')          # ô nhập phủ CẢ giếng 116×70 = vùng chạm (R-NAV-04)
    wl = int(math.ceil(max(k.rong(t, 16, 1, True) for t in nhan))) + 1      # hộp nhãn vừa khít chữ dài nhất của hai ngôn ngữ
    chu(k, sid, (o[0] + LE, o[1] + 3, o[0] + LE + wl, o[1] + 23), nhan[0], nhan[1], 'nhan-dam', 'ink', 'l', mot_dong=True)
    chu(k, sid, (o[2] - 28, o[1] + 26, o[2] - LE, o[1] + 46), don_vi[0], don_vi[1], 'nhan', 'ink-2', 'l', mot_dong=True)
    if thuc is not None:
        t = tuple(thuc)
        dong_thuc(k, sid, o, t[0], t[1], t[2], t[3] if len(t) > 3 else False, t[4] if len(t) > 4 else LE)
    if nguon is not None:
        den, bit, chu_ng = nguon[:3]
        den_b = nguon[3] if len(nguon) > 3 else None
        chu_ng = chu_ng or (('Hand', 'Thợ'), ('PC', 'PC'), ('Auto', 'Tự động'))
        xn = o[0] + LE + int(math.ceil(max(k.rong(t, 16, 1) for t in nhan))) + 4   # chữ nguồn chiếm phần còn lại của dòng nhãn, căn phải
        _den_chu(k, sid, den, (xn, o[1] + 3, o[2] - LE - 1, o[1] + 23), 'nhan', 'ink' if khoa else 'ink-2', 'r')
        k.text(sid, den, chu_ng[0][0], chu_ng[0][1], state=0)
        k.text(sid, den, chu_ng[1][0], chu_ng[1][1], state=1)
        for t in chu_ng[0] + chu_ng[1]:
            if K.rong_chu(t, 16, 0, 0, 'chay', True) > o[2] - LE - 1 - xn:
                raise K.LoiKit('chữ nguồn %r không vừa %d px cạnh nhãn %r' % (t, o[2] - LE - 1 - xn, nhan))
        if den_b is not None:                                # đèn kiểu bit, mặt ảnh đặc màu nền che đèn word (rộng hơn 2 px mỗi phía)
            hb = (xn - 4, o[1] + 2, o[2] - LE + 1, o[1] + 24)
            _den_chu(k, sid, den_b, hb, 'nhan', 'ink', 'r')
            k.text(sid, den_b, '', '', state=0)
            k.text(sid, den_b, chu_ng[2][0], chu_ng[2][1], state=1)
            p = k.mat_anh('che-nguon_%s_%dx%d' % (mat, hb[2] - hb[0], hb[3] - hb[1]), hb[2] - hb[0], hb[3] - hb[1], lambda d, S: None, nen=mat)
            k.dat_anh(sid, den_b, p, states=[1])
            k.ghi_vai(sid, den_b, 'nguon-tu-dong')
        elif bit:
            i = chu(k, sid, (xn - 4, o[1] + 2, o[2] - LE, o[1] + 24), chu_ng[2][0], chu_ng[2][1], 'nhan', 'ink', 'r',
                    mot_dong=True, hien=(bit, 1), mat=mat)
            k.ghi_vai(sid, i, 'nguon-tu-dong')
    return nen


# ------------------------------------------------------------------ nút chế độ, START/STOP
def nut_che_do(k, sid, idx, hop, nhan_idx, ly_do_idx=None, khoa_idx=None):
    """Nút 112×70 (R-MOD-02/04): mặt trắng viền line-ctrl, KHÔNG chữ của nút. nhan_idx: đèn 2 trạng thái đọc cùng địa chỉ
    chế độ (W40023) ghi chế độ hiện tại 16 thường ở dòng dưới; giữa để TRỐNG cho biển cấm của Delta (K8);
    ly_do_idx: đèn đọc trạng thái mẻ ghi 'Đang có mẻ' ở dòng trên. Hai đèn nằm trên nút, không chặn chạm (đo AP2)."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    co = k.co_khoa(sid, idx)
    if co is None:                                           # CX-08 · R-MOD-04: nút đổi chế độ phải khoá bằng coil khi đang có mẻ
        raise K.LoiKit('nut_che_do: phần tử %s/%s chưa có khoá liên động hiệu lực — gọi k.khoa() trước' % (sid, idx))
    # ĐNTĐ-16 phương án B (duyệt ở lệnh L22): biển cấm 38 px của Delta đè lên cả dòng lý do (3 px) và nhãn chế độ (1 px) ->
    # khoá KHÔNG hiện biển cấm Delta (xem=0); thay bằng icon khoá 24 px ở giữa nút, là đèn kiểu bit đọc CHÍNH coil khoá
    if co[2] != '0' or khoa_idx is None:
        raise K.LoiKit('nut_che_do: khoá phải đặt với xem=0 (ẩn biển cấm Delta) và phải có đèn icon khoá khoa_idx đọc coil %s (ĐNTĐ-16)' % co[0])
    if W.getk(k.el(sid, khoa_idx)[0], 'ReadVar') != co[0]:
        raise K.LoiKit('nut_che_do: đèn icon khoá phải đọc đúng coil khoá %s' % co[0])
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('nut-che-do_%dx%d' % (w, h), w, h, lambda d, S: _khung(d, S, w, h, 'card', 'line-ctrl', 1, BO['nut'])))
    k.text(sid, idx, en='', vi='')
    _den_chu(k, sid, nhan_idx, (hop[0] + 4, hop[1] + 49, hop[2] - 4, hop[1] + 68), 'nhan', 'ink')
    if ly_do_idx is not None:
        _den_chu(k, sid, ly_do_idx, (hop[0] + 4, hop[1] + 1, hop[2] - 4, hop[1] + 19), 'nhan', 'ink-2')
    xk = hop[0] + (w - 24) // 2                              # icon khoá 24 × 24: +23…+47, cách dòng lý do và nhãn chế độ ≥ 2 px
    k.hop(sid, khoa_idx, (xk, hop[1] + 23, xk + 24, hop[1] + 47))
    k.text(sid, khoa_idx, '', '')
    k.dat_anh(sid, khoa_idx, k.icon('khoa', 24, 'muc', 'card'), states=[1])
    k.ghi_vai(sid, khoa_idx, 'icon-khoa')
    k.ghi_vai(sid, idx, 'nut-che-do', mat='card')


def nut_start(k, sid, idx, hop, nhan_idx, hau_qua_idx=None):
    """START/STOP 158×70 (R-COL-02, R-SAF-04): mặt trắng viền ink 2 px, KHÔNG chữ của nút. nhan_idx: đèn 2 trạng thái đọc
    cùng địa chỉ với nút (W40151) ghi 'Bắt đầu mẻ' / 'Dừng chương trình' 16 thường ở dòng trên; trạng thái 1 có chấm
    xanh đặc ở dòng hậu quả; hau_qua_idx: đèn đọc trạng thái mẻ ghi 'Gas sẽ tắt' (căn trái sau chấm)."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    if k.co_khoa(sid, idx) is None:                          # CX-08 · R-SAF-04: START giữ khoá chiều bật (B3) của v26
        raise K.LoiKit('nut_start: phần tử %s/%s không còn khoá liên động hiệu lực (v26: B3)' % (sid, idx))
    whq = 0
    if hau_qua_idx is not None:                              # cụm 'chấm + chữ hậu quả' căn giữa theo chữ dài nhất của hai ngôn ngữ
        st1 = k.el(sid, hau_qua_idx)[1][-1]
        whq = max(K.LY.rong(W.getstr(st1, x) or '', 16) for x in ('wTextLen0', 'wTextLen1'))     # như mockup: bề rộng PIL
    xc = w / 2.0 - whq / 2.0 - 12                            # tâm chấm, tính từ mép trái nút (công thức của v28_layout.van_hanh)
    if hau_qua_idx is not None and xc - 6 < 4:
        raise K.LoiKit('dòng hậu quả dài ~%d px không vừa nút %d px: chấm cách viền %.1f px (< 4)' % (whq, w, xc - 6))

    def mat(chay):
        def ve(d, S):
            _khung(d, S, w, h, 'card', 'ink', 2, BO['nut'])
            if chay:
                _cham(d, S, xc, 56, 6, True)
        return ve
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('start_0_%dx%d' % (w, h), w, h, mat(False)), states=[0])
    k.dat_anh(sid, idx, k.mat_anh('start_1_%dx%d' % (w, h), w, h, mat(True)), states=[1])
    k.text(sid, idx, en='', vi='')
    _den_chu(k, sid, nhan_idx, (hop[0] + 4, hop[1] + 1, hop[2] - 4, hop[1] + 19), 'nhan', 'ink')   # mockup +3…+27 đè biển cấm thật 5 px
    if hau_qua_idx is not None:
        _den_chu(k, sid, hau_qua_idx, (hop[0] + int(round(xc)) + 10, hop[1] + 45, hop[2] - 4, hop[1] + 67), 'nhan', 'ink-2', 'l')
    k.ghi_vai(sid, idx, 'nut-start', mat='card')


# ------------------------------------------------------------------ thanh dưới: điều hướng + dock lệnh máy
def o_dieu_huong(k, sid, idx, hop, icon, en, vi, dang_mo=False):
    """Mục điều hướng 86×70 (R-NAV-02/03): icon 28 trên, nhãn 16 dưới; đang mở = nền header + chữ trắng đậm.
    Nhãn là CHỮ TĨNH riêng căn giữa hộp 20 px (tâm cách đỉnh nút 53 px như mockup) — chữ của nút căn dưới chạm viền (PH-44)."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]

    def ve(d, S):
        _khung(d, S, w, h, 'header' if dang_mo else 'card', 'header' if dang_mo else 'line-ctrl', 1, BO['nut'])
        _dan_icon(d, S, icon, 28, 'trang' if dang_mo else 'muc', (w - 28) / 2.0, 8)
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('nav_%s_%d_%dx%d' % (icon, int(dang_mo), w, h), w, h, ve))
    k.text(sid, idx, en='', vi='')
    mat = 'header' if dang_mo else 'card'
    k.ghi_vai(sid, idx, 'dieu-huong', dang_mo=dang_mo, mat=mat)
    i = chu(k, sid, (hop[0] + 2, hop[1] + 43, hop[2] - 2, hop[1] + 63), en, vi, 'nhan-dam' if dang_mo else 'nhan',
            'on-header' if dang_mo else 'ink', 'c', nen=mat, mot_dong=True)
    k.ghi_vai(sid, i, 'nhan-dieu-huong')
    return i


def o_tab(k, sid, idx, hop, en, vi, dang_mo=False):
    """Tab / công tắc phân đoạn: như mục điều hướng nhưng không icon, chữ CỦA NÚT căn giữa (vẽ lúc chạy)."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    vai = 'nhan-dam' if dang_mo else 'nhan'
    _vua_nut(w, vai, en, vi)
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('tab_%d_%dx%d' % (int(dang_mo), w, h), w, h,
                                  lambda d, S: _khung(d, S, w, h, 'header' if dang_mo else 'card', 'header' if dang_mo else 'line-ctrl', 1, BO['nut'])))
    k.text(sid, idx, en=en, vi=vi)
    k.chu_kieu(sid, idx, vai, 'on-header' if dang_mo else 'ink', 'c')
    k.ghi_vai(sid, idx, 'tab', dang_mo=dang_mo, mat='header' if dang_mo else 'card')


def o_lenh(k, sid, idx, hop, icon, en, vi, hep=False, le_nhan=LE):
    """Ô lệnh máy 88×70 (D3, R-COL-01, R-ICO-03): icon 24 góc trái trên, đèn lệnh góc phải trên
    (TẮT = vòng rỗng, BẬT = chấm đặc xanh + viền 2,5 px xanh), nhãn 16 thường ở dưới. State theo địa chỉ lệnh.
    Nhãn = chữ tĩnh RIÊNG căn giữa hộp 80×38 đặt trên nút (không chặn chạm); CẬN TRÊN bề rộng mực của mỗi dòng ≤ ô trừ
    2 × le_nhan (mặc định lề 8 + 8 -> 72 px, R-QA-04) — Kit từ chối dòng vượt, kể cả khi nơi gọi đã ghi '\\r\\n' (CX-07).
    le_nhan nhỏ hơn 8 là NỚI LỀ CÓ CHỦ Ý, nơi gọi phải khai rõ (bản thử chữ tĩnh dạng ảnh: 4 — cái giá ghi ở ĐNTĐ-15).
    Chỗ xuống dòng do nơi gọi ghi bằng '\\r\\n' theo mockup, thiếu thì Kit tự ngắt ở dấu cách. hep='en': khe tiếng Anh
    dùng Arial Narrow — chỉ khi chữ tĩnh vẽ lúc chạy (PH-41)."""
    # Noto Sans (08/10): 2 dòng cỡ 16 cần 44 px (bước 22 — panel thật T-FONT5 cắt chân dòng 2 trong ô 38 px) -> icon + chấm lên
    # 1 px, ô nhãn y+26 … đáy nút (44 px), lề nhãn 4 (= lề ô nhãn tới viền nút; ngoại lệ ghi ở ui_guard2.NGOAI_LE)
    # 09/10 panel thật R0: ô nhãn y+26…đáy -> chân chữ dòng 2 ('drop') chạm viền dưới (mực tới y 591 = viền). Ô nhãn 44 px
    # dời lên 4 (y+22 … đáy − 4), icon + chấm lên thêm 1 -> dòng 1 cách icon 3 px, chân dòng 2 cách viền 3 px
    y_icon, y_nhan, d_nhan = (5, 29, 3) if K.FONT_UI == 'Arial' else (3, 22, 4)
    if K.FONT_UI != 'Arial':
        le_nhan = 4
        en, vi = K.nhan(en, vi)
    w, h = hop[2] - hop[0], hop[3] - hop[1]

    def mat(bat):
        def ve(d, S):
            _khung(d, S, w, h, 'card', 'state-run' if bat else 'line-ctrl', 2.5 if bat else 1, BO['nut'])
            _dan_icon(d, S, icon, 24, 'muc', 8, y_icon)
            _cham(d, S, w - 18, y_icon + 12, 8, bat)
        return ve
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    e, sts = k.el(sid, idx)
    for st in range(len(sts)):
        k.dat_anh(sid, idx, k.mat_anh('lenh_%s_%d_%dx%d' % (icon, min(st, 1), w, h), w, h, mat(st >= 1)), states=[st])
    k.text(sid, idx, en='', vi='')
    k.ghi_vai(sid, idx, 'o-lenh', mat='card')
    i = chu(k, sid, (hop[0] + 4, hop[1] + y_nhan, hop[2] - 4, hop[3] - d_nhan), en, vi, 'nhan', 'ink', 'c', nen='card', hep=hep,
            rong_dong=w - 2 * le_nhan)
    k.ghi_vai(sid, i, 'nhan-o-lenh')
    return i


def thanh_duoi(k, sid, nav, dock, mo=None, le_nhan=LE):
    """nav = [(idx, icon, en, vi)] ×3 theo L['nav']; dock = [(idx, icon, en, vi[, hep])] ×7 theo L['dock'] (R-NAV-06).
    le_nhan: lề nhãn ô lệnh tới viền ô (xem o_lenh)."""
    for i, (idx, ic, en, vi) in enumerate(nav):
        o_dieu_huong(k, sid, idx, K.L['nav'][i], ic, en, vi, mo == i)
    vc = K.L['vach-chia']
    nen = [k.pid(sid, net(k, sid, (vc[0], vc[1], vc[0] + 1, vc[3]), 'line-ctrl'))]
    for i, muc in enumerate(dock):
        idx, ic, en, vi = muc[:4]
        o_lenh(k, sid, idx, K.L['dock'][i], ic, en, vi, muc[4] if len(muc) > 4 else False, le_nhan)
    return nen


# ------------------------------------------------------------------ hàng mốc, đồ thị, con trỏ
def o_moc(k, sid, hop, nhan_en, nhan_vi, gia_tri_idx=None, gio_idx=None, den_idx=None):
    """Ô mốc trong hàng mốc (ĐNTĐ-04): đèn chấm (đèn 2.x — 0 vòng rỗng / 1 chấm xanh), nhãn 16 đậm, giá trị 16 đậm, giờ 16."""
    x0, y0, x1, y1 = hop
    if den_idx is not None:
        p0 = k.mat_anh('moc_0', 14, 14, lambda d, S: _cham(d, S, 7, 7, 5, False, mau_rong='muted', day=1.5), nen='card')
        p1 = k.mat_anh('moc_1', 14, 14, lambda d, S: _cham(d, S, 7, 7, 5, True), nen='card')
        k.hop(sid, den_idx, (x0 + 4, y0 + 7, x0 + 18, y0 + 21))
        k.op('set_prop', sid=str(sid), index=den_idx, props={'Style': 3})
        k.dat_anh(sid, den_idx, p0, states=[0])
        k.dat_anh(sid, den_idx, p1, states=[1])
        k.text(sid, den_idx, en='', vi='')
    chu(k, sid, (x0 + 19, y0 + 4, x1, y0 + 24), nhan_en, nhan_vi, 'nhan-dam', 'ink', 'l', mot_dong=True)
    if gia_tri_idx is not None:
        o_so(k, sid, gia_tri_idx, (x0 + 6, y0 + 25, x1 - 4, y0 + 45), 'nhan-dam', 'ink', 'l')
    if gio_idx is not None:
        o_so(k, sid, gio_idx, (x0 + 6, y0 + 46, x1 - 4, y0 + 66), 'nhan', 'ink-2', 'l')


def gieng_nguong(k, sid, idx, hop):
    """Giếng ngưỡng DE/FCs 70×70 chạm được (ĐNTĐ-10): giếng + số 32 đậm."""
    nen = [gieng(k, sid, hop)]
    o_so(k, sid, idx, hop, 'so-the', 'ink', 'c')          # phủ cả giếng 70×70 = vùng chạm
    k.ghi_vai(sid, idx, 'gieng-nguong')
    return nen


def thanh_tien_trinh(k, sid, den_idx, doan):
    """Thanh tiến trình 3 đoạn (ĐNTĐ-04) theo cờ W40094–96: đèn 2.x — 0 line-card / 1 state-run. doan = [(x0, x1)]×3."""
    y0, y1 = K.L['tien-trinh'][1], K.L['tien-trinh'][3]
    for idx, (x0, x1) in zip(den_idx, doan):
        w, h = x1 - x0, y1 - y0
        k.hop(sid, idx, (x0, y0, x1, y1))
        k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
        k.dat_anh(sid, idx, k.mat_anh('tien-trinh_0_%d' % w, w, h, lambda d, S, w=w, h=h: _khung(d, S, w, h, 'line-card', None, 0, 2), nen='card'), states=[0])
        k.dat_anh(sid, idx, k.mat_anh('tien-trinh_1_%d' % w, w, h, lambda d, S, w=w, h=h: _khung(d, S, w, h, 'state-run', None, 0, 2), nen='card'), states=[1])
        k.text(sid, idx, en='', vi='')


def do_thi(k, sid, idx, hop=None, chep=None, mau_duong=None):
    """Đồ thị 9.1 (R-CHT-01, D10, ĐNTĐ-10): hộp L['do-thi'] (710×422) trên thẻ trắng. chep={số đường: địa chỉ}
    bật con trỏ native (ĐNTĐ-09; danh sách cho phép CUR-01). Dải 40 px trên cùng để trống (K11, ui_guard2)."""
    hop = hop or K.L['do-thi']
    nen = [the(k, sid, hop)]
    # ĐNTĐ-37 (L29, PH-81): đồ thị 9.1 vẽ hộp vuông kín (viền BorderColor + nền) — trùng hộp thẻ thì phủ mất góc bo 8. Lùi 3 px mỗi phía
    # (điểm góc (x0+3, y0+3) cách tâm cung bo 7,1 px < 8: nằm trong thẻ) và viền đồ thị lấy màu thẻ (không thấy)
    k.hop(sid, idx, (hop[0] + LUI_DO_THI, hop[1] + LUI_DO_THI, hop[2] - LUI_DO_THI, hop[3] - LUI_DO_THI))
    c = mau('card')                                        # nền phẳng trắng (v26: chuyển sắc xám, BgFillType=6)
    k.op('set_state', sid=str(sid), index=idx, props={'BgFillType': 1, 'BgFillColor': c, 'BgFillEndColor': c, 'BgFillStopColor0': c,
                                                      'BgFillStopColor1': c, 'BgColor': c, 'FontColor': mau('ink-2')})
    props = {'GridColor': K.LY.LUOI_NHAT, 'BorderColor': c}
    for n_, m in (mau_duong or {1: 'ch-gas', 4: 'ch-ror', 5: 'ch-et', 6: 'ch-bt'}).items():
        props['CurveColor%d' % n_] = mau(m)
        props['CurveGradColor%d' % n_] = mau(m)
    k.op('set_prop', sid=str(sid), index=idx, props=props)
    if chep:
        k.con_tro_do_thi(sid, idx, chep)
    k.ghi_vai(sid, idx, 'do-thi')
    return nen


def the_con_tro(k, sid, hop, so_idx, nhan=('BT', 'ET', 'RoR', 'Gas'), so_mau=('399.9', '399.9', '-50.0', '100'), khe_toi_thieu=8,
                le=LE, vai_nhan='nhan-dam', mau_nhan='ink-2', g1=3):
    """Thẻ số con trỏ (ĐNTĐ-09): 4 cặp nhãn + ô số đọc $966 · $965 · $964 · $961 (BT · ET · RoR · Gas), chỉ hiển thị.
    SỐ = ô số 16 đậm Arial Narrow (vẽ lúc chạy, Latin-1). NHÃN = chữ tĩnh 16 đậm: Arial Narrow khi chữ tĩnh vẽ lúc chạy
    (như mockup), Arial thường khi chữ tĩnh dạng ảnh (Arial Narrow không có tác dụng — PH-41). Bề rộng từng cặp tính theo
    nhãn và chuỗi số DÀI NHẤT (so_mau); khe giữa các cặp chia đều, nhỏ hơn khe_toi_thieu -> LoiKit."""
    nen = [the(k, sid, hop)]
    hep_nhan = k.chu_tinh == 'chay'
    wl = [int(math.ceil(K.rong_chu(t, 16, K.VAI[vai_nhan][1], hep_nhan, k.chu_tinh, True))) for t in nhan]
    wn = [int(math.ceil(K.rong_chu(t, 16, 1, 1, 'chay', True))) for t in so_mau]
    tong = sum(wl) + sum(wn) + g1 * len(nhan)
    khe = (hop[2] - hop[0] - 2 * le - tong) / float(max(1, len(nhan) - 1))
    if khe < khe_toi_thieu:
        raise K.LoiKit('thẻ con trỏ: 4 cặp cần %d px + 3 khe ≥ %d trong %d px — khe %.1f px' % (tong, khe_toi_thieu, hop[2] - hop[0] - 2 * le, khe))
    x = float(hop[0] + le)
    for i, idx in enumerate(so_idx):
        x0 = int(round(x))
        chu(k, sid, (x0, hop[1] + 2, x0 + wl[i] + 1, hop[3] - 2), nhan[i], nhan[i], vai_nhan, mau_nhan, 'l', hep=hep_nhan, mot_dong=True)
        o_so(k, sid, idx, (x0 + wl[i] + g1, hop[1] + 2, x0 + wl[i] + g1 + wn[i] + 2, hop[3] - 2), 'nhan-dam', 'ink', 'l', hep=True)
        x += wl[i] + g1 + wn[i] + khe
    return nen


def chu_giai(k, sid, x, y, muc):
    """Chú giải đồ thị CHỈ HIỂN THỊ (ĐNTĐ-05): muc = [(en, vi, mau kênh, bề dày)]; vạch màu là khối 22 px. Gọi SAU do_thi:
    vạch và chữ phải nằm TRÊN đồ thị (mặt đồ thị đặc) nên không đưa vào danh sách xếp xuống đáy."""
    nen = []
    for en, vi, m, day in muc:
        dy = max(1, int(round(day)))
        net(k, sid, (x, y + 9 - dy // 2, x + 22, y + 9 - dy // 2 + dy), m)
        w = int(math.ceil(max(k.rong(en, 16, 0, True), k.rong(vi, 16, 0, True)))) + 2
        chu(k, sid, (x + 26, y, x + 26 + w, y + 18), en, vi, 'nhan', 'ink', 'l', mot_dong=True)
        x += 26 + w + 16
    return nen


# ------------------------------------------------------------------ màn phụ
def hang_tieu_de(k, sid, ve_idx, tieu_de_en, tieu_de_vi, x1=466, ve_chu=('Operate', 'Vận hành')):
    """Hàng tiêu đề màn phụ: nút 'Vận hành' 86×70 (về màn 2) + tiêu đề 24 đậm MỘT DÒNG trên nền trang."""
    o_dieu_huong(k, sid, ve_idx, K.L['ve'], 've-van-hanh', ve_chu[0], ve_chu[1])
    tieu_de_en, tieu_de_vi = K.nhan(tieu_de_en, tieu_de_vi)
    return chu(k, sid, (106, 8, x1, 78), tieu_de_en, tieu_de_vi, 'tieu-de', 'ink', 'l', mot_dong=True)


def the_cai_dat(k, sid, hop, o_idx, nhan_en, nhan_vi, dai_en, dai_vi, can_quyen=True):
    """Thẻ ô cài đặt (màn 5): tiêu đề 16 đậm có đơn vị, giếng số 32 đậm, 'Dải cho phép' + dải, dòng khoá quyền (D17)."""
    x0, y0, x1, y1 = hop
    nen = [the(k, sid, hop)]
    t0, t1 = (8, 48) if K.FONT_UI == 'Arial' else (6, 50)     # Noto: 2 dòng cỡ 16 cần 44 px (panel thật T-FONT5)
    chu(k, sid, (x0 + 12, y0 + t0, x1 - 12, y0 + t1), nhan_en, nhan_vi, 'nhan-dam', 'ink', 'l')
    g = (x0 + 12, y0 + 54, x0 + 126, y0 + 124)
    nen += gieng_nguong(k, sid, o_idx, g)
    chu(k, sid, (x0 + 134, y0 + 60, x1 - LE, y0 + 82), 'Allowed range', 'Dải cho phép', 'nhan', 'ink-2', 'l', mot_dong=True)
    chu(k, sid, (x0 + 134, y0 + 84, x1 - LE, y0 + 106), dai_en, dai_vi, 'nhan-dam', 'ink', 'l', mot_dong=True)
    if can_quyen:
        icon(k, sid, x0 + 12, y0 + 127, 'khoa', 24, 'muc', 'card')
        chu(k, sid, (x0 + 40, y0 + 128, x1 - LE, y0 + 150), 'Service access required', 'Cần quyền dịch vụ', 'nhan', 'ink-2', 'l', mot_dong=True)
    return nen


def nut_chu(k, sid, idx, hop, en, vi, chinh=False):
    """Nút chữ 18 đậm (hộp xác nhận, Đăng xuất…): phụ = viền trắng; chính = nền header chữ trắng (R-SAF-02, D1)."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    _vua_nut(w, 'nut', en, vi)
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('nut-chu_%d_%dx%d' % (int(chinh), w, h), w, h,
                                  lambda d, S: _khung(d, S, w, h, 'header' if chinh else 'card', 'header' if chinh else 'line-ctrl', 1, BO['nut'])))
    k.text(sid, idx, en=en, vi=vi)
    k.chu_kieu(sid, idx, 'nut', 'on-header' if chinh else 'ink', 'c')
    k.ghi_vai(sid, idx, 'nut-chu', chinh=chinh, mat='header' if chinh else 'card')


def nut_xac_nhan_canh_bao(k, sid, idx, hop, en='Acknowledge', vi='Xác nhận đã xem'):
    """Nút xác nhận cảnh báo nghiêm trọng (R-ALM-05): nền state-act ('cần thao tác'), chữ trắng 18 đậm."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    _vua_nut(w, 'nut', en, vi)
    k.hop(sid, idx, hop)
    _nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('nut-xac-nhan_%dx%d' % (w, h), w, h, lambda d, S: _khung(d, S, w, h, 'state-act', None, 0, BO['nut'])))
    k.text(sid, idx, en=en, vi=vi)
    k.chu_kieu(sid, idx, 'nut', 'on-state', 'c')
    k.ghi_vai(sid, idx, 'nut-xac-nhan', mat='state-act')


def hop_xac_nhan(k, sid, hop, tieu_de, ten, hau_qua, huy_idx, dong_y_idx, dong_y_chu):
    """Hộp xác nhận 3 phần (R-SAF-02, ĐNTĐ-03): thanh tiêu đề tối + icon + câu hỏi; tên 18 đậm; hậu quả 16 (Kit tự ngắt
    dòng ở dấu cách); 'Huỷ' trái, nút chính phải. Màn phụ nhỏ không nền mờ, đặt tránh BT/ET (R-NAV-07)."""
    x0, y0, x1, y1 = hop
    nen = [k.pid(sid, k.khoi(sid, hop, 'card', 'ink', BO['the'], vai='hop')),
           k.pid(sid, k.khoi(sid, (x0, y0, x1, y0 + 50), 'header', None, 0, vai='hop-tieu-de'))]
    icon(k, sid, x0 + 14, y0 + 11, 'canh-bao', 28, 'trang', 'header')
    chu(k, sid, (x0 + 50, y0 + 6, x1 - LE, y0 + 44), tieu_de[0], tieu_de[1], 'nut', 'on-header', 'l', mot_dong=True)
    chu(k, sid, (x0 + 20, y0 + 60, x1 - 20, y0 + 84), ten[0], ten[1], 'nut', 'ink', 'l', mot_dong=True)
    chu(k, sid, (x0 + 20, y0 + 88, x1 - 20, y0 + 134), hau_qua[0], hau_qua[1], 'nhan', 'ink', 'l')
    w = (x1 - x0 - 56 - 44) // 2
    nut_chu(k, sid, huy_idx, (x0 + 28, y1 - 84, x0 + 28 + w, y1 - 14), 'Cancel', 'Huỷ', False)
    nut_chu(k, sid, dong_y_idx, (x1 - 28 - w, y1 - 84, x1 - 28, y1 - 14), dong_y_chu[0], dong_y_chu[1], True)
    return nen


def cong_tac(k, sid, idx, hop):
    """Công tắc gạt 2 trạng thái (cài đặt): vùng chạm ≥ 70×70 (R-NAV-04), rãnh 64×36 vẽ giữa ô. TẮT: rãnh viền line-ctrl
    + núm trái; BẬT: rãnh đặc header + núm phải (không xanh lá / đỏ: đây là cài đặt, không phải trạng thái máy — D1)."""
    x0, y0, x1, y1 = hop
    w, h = max(70, x1 - x0), max(70, y1 - y0)
    x0, y0 = int((x0 + x1 - w) / 2), int((y0 + y1 - h) / 2)
    sw, sh = 64, 36
    ox, oy = (w - sw) / 2.0, (h - sh) / 2.0

    def mat(bat):
        def ve(d, S):
            d.rounded_rectangle([(ox + 2) * S, (oy + 2) * S, (ox + sw - 2) * S, (oy + sh - 2) * S], radius=(sh - 4) * S // 2,
                                fill=mau('header') if bat else mau('card'), outline=mau('header') if bat else mau('line-ctrl'), width=2 * S)
            r = sh - 12
            x = ox + ((sw - 6 - r) if bat else 6)
            d.ellipse([x * S, (oy + 6) * S, (x + r) * S, (oy + 6 + r) * S], fill=mau('card') if bat else mau('line-ctrl'))
        return ve
    k.hop(sid, idx, (x0, y0, x0 + w, y0 + h))
    k.op('set_prop', sid=str(sid), index=idx, props={'Style': 3})
    k.dat_anh(sid, idx, k.mat_anh('cong-tac_0_%dx%d' % (w, h), w, h, mat(False), nen='card'), states=[0])
    k.dat_anh(sid, idx, k.mat_anh('cong-tac_1_%dx%d' % (w, h), w, h, mat(True), nen='card'), states=[1])
    k.text(sid, idx, en='', vi='')
    k.ghi_vai(sid, idx, 'cong-tac', mat='card')


def pie_dem_nguoc(k, sid, hop, dia_chi, max_=100):
    """Vòng đếm ngược Pie 13.2 (T-ARC): nhập từ ví dụ Delta Full_Element_Demo màn 12 phần tử 16; chỉ đọc dia_chi."""
    x0, y0, x1, y1 = [int(v) for v in hop]
    r = k.op('el_import', sid=str(sid), src=K.FD, src_screen='12', src_index=16, x=x0, y=y0, w=x1 - x0, h=y1 - y0)
    i = r['new_index']
    k.op('set_prop', sid=str(sid), index=i, props={'ReadVar': dia_chi, 'MinValue': 0, 'MaxValue': max_})
    k.ghi_vai(sid, i, 'pie')
    return i


def lop_mat_ket_noi(k, sid, hop, bit, en='BOARD CONNECTION LOST', vi='MẤT KẾT NỐI BOARD'):
    """Lớp báo mất kết nối board (R-SEM-07, ĐNTĐ-07): MỘT chữ tĩnh mặt đỏ đặc + chữ trắng 18 đậm, chỉ hiện khi bit = 1."""
    i = chu(k, sid, hop, en, vi, 'nut', 'on-state', 'c', mot_dong=True, hien=(bit, 1), mat='state-fault')
    k.ghi_vai(sid, i, 'mat-ket-noi')
    return i


def L_(ten):
    return K.L[ten]
