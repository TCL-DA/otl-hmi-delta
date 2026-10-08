# -*- coding: utf-8 -*-
"""AP4 đợt D của HMI OTL-30A v28 — lệnh L42 (06/10/2026: "dựng D rồi E liền, báo một lần"; thiết kế duyệt ở L35–L37,
bao-cao/AP4_thiet-ke-bo-sung_dot-BE.md §2, §3, §6; mockup thiet-ke/ap4/mockup/D1…D7 + 05 của G1).

    python ui_g4d.py dung     # v26 -> AP3 -> A -> B -> C -> D -> OTL-30A-AI-<MMDD>-v28-AP4D.dpa + bằng chứng C-TT-01 + bộ gác
    python ui_g4d.py gac

Hộp 8, 11, 16, 17, 18, 20 (ĐNTĐ-50, 51): màn phụ nhỏ 420 × 240 ở L['hop'] (HOP-01), không thanh tiêu đề hệ thống (TB-01), thanh tiêu
đề tối + icon, nút chính bên phải mặt đậm trung tính (D1: không dùng đỏ). Nút của v26 GIỮ NGUYÊN chức năng — chỉ đổi mặt, chữ, chỗ.
Màn 14 (ĐNTĐ-52): màn phụ cài đặt 1024 × 514 (MP-01); 4 nút ± khoá theo B2 như ô nhập (PH-90, KHOA-14), ẩn biển cấm, lý do hiện khi B2 = 1.
Màn 15 (ĐNTĐ-53, ABW-06): màn khoá không thanh điều hướng; ngày của v26 (DataFmt=1) ĐÃ là DD/MM/YYYY trên HMIApp
(thu-nghiem/AP4/thi_nghiem_ngay_53.py) -> không đổi khoá.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4 as G4  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L = K.L
LK = '{Link2}1@'
B2 = LK + 'B2'
MAN_D = ('8', '11', '16', '17', '18', '20', '14', '15')
HOP = (0, 0, 420, 240)                                           # hộp trong toạ độ của chính màn phụ (đặt ở L['hop'] trên màn)
O_TRAI, O_PHAI = (28, 156, 188, 226), (232, 156, 392, 226)        # = L['hop.huy'], L['hop.dong-y'] trừ gốc L['hop']
O_GIUA = (130, 156, 290, 226)
MAN_HOP = {'Width': 420, 'Height': 240, 'CenterSubScreen': 0, 'SubScreenX': L['hop'][0], 'SubScreenY': L['hop'][1]}
COT = [8 + 341 * i for i in range(3)]                            # lưới thẻ 326 px, khe 15 (như đợt A)


# ------------------------------------------------------------------ hộp
def man_hop(a, sid):
    k = a.k
    k.flush()
    _a, _e, bnd, i, _j = W.screen_range(k.ini, sid)
    scr = k.ini[bnd[i][0]:bnd[i][1]]
    for k_, v in MAN_HOP.items():
        scr = W.setk(scr, k_, v)
    if W.getk(scr, 'IsUseTitleBar') == '1':
        scr = W.setk(scr, 'IsUseTitleBar', 0)                    # TB-01
    k.ini = k.ini[:bnd[i][0]] + scr + k.ini[bnd[i][1]:]
    k.nen_man(sid, 'page')


def khung_hop(a, sid, icon, tieu_de, dong):
    """Khung hộp như mockup 05 / D1…D5: viền ink, thanh tiêu đề tối bo hai góc trên, icon trắng 28, tiêu đề 18 đậm; dong = [(en, vi, đậm)]
    từ y 60, bước 26."""
    k = a.k
    man_hop(a, sid)
    a.nen[sid].append(k.pid(sid, k.khoi(sid, HOP, 'card', 'ink', K.BO['the'], vai='hop')))
    # thanh tiêu đề bo HAI góc trên = ảnh tĩnh (khối bo + miếng vá vuông thì bộ gác coi miếng vá là khung chứa chữ tiêu đề -> lề âm)
    w, h = 420, 50

    def ve(dr, S_):
        dr.rounded_rectangle([0, 0, w * S_ - 1, h * S_ - 1], radius=K.BO['the'] * S_, fill=K.mau('header'), corners=(True, True, False, False))
    sid0, i0 = k._mau('anh')
    i = k.op('copy_element', sid=sid0, index=i0, to_screen=sid, x=0, y=0, props={'Width': w, 'Height': h})['to']['index']
    k.dat_anh(sid, i, k.mat_anh('hop-tieu-de_%dx%d' % (w, h), w, h, ve, nen='card'))
    k.ghi_vai(sid, i, 'hop-tieu-de', nen='header')
    a.nen[sid].append(k.pid(sid, i))
    P.icon(k, sid, 14, 11, icon, 28, 'trang', 'header')
    P.chu(k, sid, (50, 6, 408, 44), tieu_de[0], tieu_de[1], 'nut', 'on-header', 'l', nen='header', mot_dong=True)
    for j, (en, vi, dam) in enumerate(dong):
        y = 60 + 26 * j
        if en is not None:
            P.chu(k, sid, (20, y, 400, y + 24), en, vi, 'nut' if dam else 'nhan', 'ink', 'l', nen='card', mot_dong=True)


def nut_vien_dam(k, sid, idx, hop, chu_st):
    """Nút mặt trắng viền ink 2 px (Dừng dò, Bắt đầu / Dừng làm nóng — như nút Dừng chương trình). chu_st = [(en, vi)] theo State."""
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    for en, vi in chu_st:
        P._vua_nut(w, 'nut', en, vi)
    k.hop(sid, idx, hop)
    P._nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, k.mat_anh('nut-vien-dam_%dx%d' % (w, h), w, h, lambda d, S: P._khung(d, S, w, h, 'card', 'ink', 2, K.BO['nut'])))
    for st, (en, vi) in enumerate(chu_st):
        k.text(sid, idx, en=en, vi=vi, state=st if len(chu_st) > 1 else None)
    k.chu_kieu(sid, idx, 'nut', 'ink', 'c')
    k.ghi_vai(sid, idx, 'nut-chu', chinh=False, mat='card')


def dong_ho_so(a, sid, so_idx=None):
    """Dòng đầu hộp 8 / 16: số hồ sơ W40016 · tên $M1000 (18 đậm). so_idx = ô số sẵn có của màn (16:7), không có thì thêm ô hiển thị."""
    k = a.k
    if so_idx is None:
        so_idx = k.them_so(sid, (20, 60, 48, 84), LK + 'W40016', 'nut', 'ink', 'l', so_nguyen=2, so_le=0)
    else:
        P.o_so(k, sid, so_idx, (20, 60, 48, 84), 'nut', 'ink', 'l')
    P.chu(k, sid, (48, 60, 62, 84), '·', '·', 'nut', 'ink', 'c', nen='card', mot_dong=True)
    t = k.op('copy_element', sid='6', index=a.ix('6', a.tim('6', '5.2', ReadVar='$M1000')), to_screen=sid, x=62, y=60)['to']['index']
    P.o_so(k, sid, t, (62, 60, 400, 84), 'nut', 'ink', 'l')


def hop_8(a):
    s = '8'
    khung_hop(a, s, 'canh-bao', ('Delete profile?', 'Xoá hồ sơ?'), [(None, None, 1), ('This cannot be undone.', 'Không khôi phục được.', 0)])
    dong_ho_so(a, s)
    P.nut_chu(a.k, s, a.ix(s, '1'), O_TRAI, 'Cancel', 'Huỷ', False)
    P.nut_chu(a.k, s, a.ix(s, '2'), O_PHAI, 'Delete', 'Xoá', True)


def hop_11(a):
    s = '11'
    khung_hop(a, s, 'canh-bao', ('Delete all profiles?', 'Xoá toàn bộ hồ sơ?'),
              [('All 30 profiles and their names are deleted.', 'Cả 30 hồ sơ và tên hồ sơ sẽ bị xoá.', 0),
               ('This cannot be undone.', 'Không khôi phục được.', 0)])
    P.nut_chu(a.k, s, a.ix(s, '1'), O_TRAI, 'Cancel', 'Huỷ', False)
    P.nut_chu(a.k, s, a.ix(s, '2'), O_PHAI, 'Delete all', 'Xoá toàn bộ', True)


def hop_16(a):
    """Rang thường đã chọn hồ sơ, bấm Bắt đầu mẻ (macro-v26.txt:207-216). Số hồ sơ chuyển từ tiêu đề xuống dòng tên (chữ tiêu đề
    không phụ thuộc độ rộng số — EN / VI dài khác nhau)."""
    s = '16'
    khung_hop(a, s, 'canh-bao', ('Overwrite profile?', 'Ghi đè hồ sơ?'),
              [(None, None, 1), ('This manual batch is saved here.', 'Mẻ rang thường sẽ ghi vào hồ sơ này.', 0),
               ('Overwrite starts the batch now.', 'Bấm Ghi đè: mẻ bắt đầu ngay.', 0)])
    dong_ho_so(a, s, a.ix(s, '7'))
    P.nut_chu(a.k, s, a.ix(s, '6'), O_TRAI, 'Cancel', 'Huỷ', False)            # 16:6 "No" (W40152)
    P.nut_chu(a.k, s, a.ix(s, '4'), O_PHAI, 'Overwrite', 'Ghi đè', True)       # 16:4 "Yes" (W40152)


def hop_17_18(a, s):
    if s == '17':
        td, dong = ('Switched to AUTO ROAST', 'Đã chuyển sang RANG TỰ ĐỘNG'), [
            ('Next batch follows the selected profile.', 'Mẻ sau chạy theo hồ sơ đang chọn.', 0),
            ('Gas is controlled by the roaster.', 'Gas do máy điều khiển.', 0)]
    else:
        td, dong = ('Switched to MANUAL ROAST', 'Đã chuyển sang RANG THƯỜNG'), [
            ('You control gas, air and drum.', 'Thợ điều khiển gas, gió, trống.', 0),
            ('The batch is recorded as a profile.', 'Mẻ được ghi lại để làm hồ sơ.', 0)]
    khung_hop(a, s, 'thong-tin', td, dong)
    P.nut_chu(a.k, s, a.ix(s, '1'), O_GIUA, 'OK', 'Đã hiểu', True)


def thanh_pt(k, sid, idx, hop):
    """Thanh % 3.1 của v26 (W40125): giếng + phần đã chạy xanh (R-COL-01). Chỉ khoá màu. Phần đã chạy = FgFill* của State, phần nền =
    BgFill* (v26: cam / xanh chuyển sắc trên nền đen #141414 — soi ảnh L42 lượt 1)."""
    k.hop(sid, idx, hop)
    r, w_, l = K.mau('state-run'), K.mau('well'), K.mau('line-ctrl')
    k.op('set_prop', sid=sid, index=idx, props={'BorderColor': l})
    k.op('set_state', sid=sid, index=idx, props={'FgColor': r, 'FgFillType': 1, 'FgFillColor': r, 'FgFillStopColor0': r, 'FgFillStopColor1': r,
                                                 'BgColor': w_, 'BgFillType': 1, 'BgFillColor': w_, 'BgFillStopColor0': w_, 'BgFillStopColor1': w_})


def chu_pt(k, sid, idx, hop):
    """Chữ '%' của v26 (10.6 mang ReadVar W40125 — không phải trang trí thuần, giữ): nền tô xanh -> màu thẻ, bỏ viền."""
    P.o_so(k, sid, idx, hop, 'nut', 'ink', 'l')
    c = K.mau('card')                                            # nền tô là FgFill* (FillStyle=0 chưa đủ — soi ảnh L42 lượt 2)
    k.op('set_state', sid=sid, index=idx, props={'FillStyle': 0, 'BorderStyle': 0, 'FgColor': c, 'FgFillType': 1, 'FgFillColor': c,
                                                 'FgFillStopColor0': c, 'FgFillStopColor1': c})


def hop_20(a):
    """ĐNTĐ-51: nút "Close" của v26 thực chất DỪNG dò (macro ghi W40032 = 0, :650-653) -> chữ "Dừng dò", mặt viền đậm."""
    k, s = a.k, '20'
    khung_hop(a, s, 'gio', ('Air PID tuning running', 'Đang dò PID gió'),
              [('Air is swept to find the parameters.', 'Gió quét tự động để tìm thông số.', 0)])
    P.chu(k, s, (20, 92, 160, 116), 'Progress', 'Tiến trình', 'nhan', 'ink-2', 'l', nen='card', mot_dong=True)
    thanh_pt(k, s, a.ix(s, '1'), (20, 120, 330, 144))
    P.o_so(k, s, a.ix(s, '4'), (334, 116, 376, 148), 'nut', 'ink', 'r')
    chu_pt(k, s, a.ix(s, '5'), (378, 116, 400, 148))
    nut_vien_dam(k, s, a.ix(s, '2'), O_GIUA, [('Stop tuning', 'Dừng dò')])


# ------------------------------------------------------------------ màn 14 — làm nóng lồng
def the_cong_tru(a, s, x, y, nhan, tru, o, cong, don_vi, dai):
    """Thẻ − 70 · giếng 116 · + 70 (khe 14), giữ 1.8 / 6.1 / 1.9 của v26; nút ± khoá B2 như ô nhập (PH-90, KHOA-14), ẩn biển cấm;
    dòng lý do chỉ hiện khi B2 = 1."""
    k = a.k
    a.nen[s].append(P.the(k, s, (x, y, x + 326, y + 194)))
    P.chu(k, s, (x + 12, y + 4, x + 314, y + 34), nhan[0], nhan[1], 'nhan-dam', 'ink', 'l', mot_dong=True)
    # Noto Sans (08/10): 'phút' 37 px không vừa giếng 116 px còn lề 8 -> nút − / + ra sát lề thẻ 12 px (khe 14, nút 70 giữ nguyên),
    # giếng 116 -> 134 px: ô số = vùng chạm 70 px, đơn vị 40 px, lề 8
    xt, xg0, xg1, xc = (21, 105, 221, 235) if K.FONT_UI == 'Arial' else (12, 96, 230, 244)
    for idx, h, dau in ((tru, (x + xt, y + 44, x + xt + 70, y + 114), 'tru'), (cong, (x + xc, y + 44, x + xc + 70, y + 114), 'cong')):
        P.nut_cong_tru(k, s, idx, h, dau)
        k.khoa(s, idx, B2, muc=0, xem=0)
    g = (x + xg0, y + 44, x + xg1, y + 114)
    a.nen[s].append(P.gieng(k, s, g))
    P.o_so(k, s, o, (g[0] + 6, g[1], g[0] + 76, g[3]), 'so-the', 'ink', 'r')
    k.khoa(s, o, B2, muc=0, xem=0)
    k.ghi_vai(s, o, 'gieng-nguong')
    P.chu(k, s, (g[0] + 78, g[1] + 24, g[2] - 8 if K.FONT_UI != 'Arial' else g[2] - 4, g[1] + 48), don_vi[0], don_vi[1], 'nhan', 'ink-2', 'l', nen='well', mot_dong=True)
    P.chu(k, s, (x + 12, y + 122, x + 314, y + 146), 'Allowed range ' + dai[0], 'Dải cho phép ' + dai[1], 'nhan', 'ink-2', 'l', mot_dong=True)
    den = a.den(s, B2)
    k.hop(s, den, (x + 12, y + 157, x + 36, y + 181))
    k.op('set_prop', sid=s, index=den, props={'Style': 3})
    k.text(s, den, '', '')
    k.dat_anh(s, den, k.icon('khoa', 24, 'muc', 'card'), states=[1])
    k.ghi_vai(s, den, 'icon-khoa')
    i = P.chu(k, s, (x + 40, y + 158, x + 314, y + 180), 'Locked while a batch runs', 'Khoá khi đang có mẻ', 'nhan', 'ink-2', 'l',
              mot_dong=True, hien=(B2, 1))
    k.ghi_vai(s, i, 'ly-do-khoa')


def man_14(a):
    k, s = a.k, '14'
    G4.man_phu(a, s)
    G4B.bo_thanh_tieu_de(a, s)
    G4B.nut_exit(a, s, L['ve'], 2, 've-van-hanh', 'Operate', 'Vận hành')
    G4B.nut_exit(a, s, L['trang-sau'], 1, 'trang-truoc', 'Back', 'Trước')    # VH-03: về màn 1 (nơi mở màn 14)
    P.chu(k, s, (106, 8, L['trang-sau'][0] - 14, 78), 'Settings · Preheat', 'Cài đặt · Làm nóng lồng', 'tieu-de', 'ink', 'l', nen='page',
          mot_dong=True, hep='en')
    G4B.dai_trang_thai(a, s)
    # ---- cột trái: BT, đích, tiến trình, trạng thái, lưu ý
    b = (8, 86, 334, 508)
    a.nen[s].append(P.the(k, s, b))
    P.chu(k, s, (b[0] + 12, b[1] + 6, b[2] - 12, b[1] + 28), 'BT °C', 'BT °C', 'nhan-dam', 'ink-2', 'l', mot_dong=True)
    P.o_so(k, s, a.ix(s, '7'), (b[0] + 12, b[1] + 30, b[2] - 12, b[1] + 84), 'pv', 'ch-bt', 'l')
    # Noto Sans (08/10): 'Target' 60 px đúng bằng ô 60 px -> cả hàng dời phải 8 px
    dx = 8 if K.FONT_UI != 'Arial' else 0
    P.chu(k, s, (b[0] + 12, b[1] + 92, b[0] + 72 + dx, b[1] + 118), 'Target', 'Đích', 'nut', 'ink', 'l', mot_dong=True)
    P.o_so(k, s, a.ix(s, '9'), (b[0] + 72 + dx, b[1] + 92, b[0] + 116 + dx, b[1] + 118), 'nut', 'ink', 'r')
    P.chu(k, s, (b[0] + 120 + dx, b[1] + 92, b[0] + 160 + dx, b[1] + 118), '°C', '°C', 'nut', 'ink', 'l', mot_dong=True)
    a.nen[s].append(k.pid(s, P.net(k, s, (b[0] + 12, b[1] + 132, b[2] - 12, b[1] + 133), 'line-card')))
    P.chu(k, s, (b[0] + 12, b[1] + 142, b[2] - 12, b[1] + 164), 'Progress', 'Tiến trình', 'nhan', 'ink-2', 'l', mot_dong=True)
    thanh_pt(k, s, a.ix(s, '1'), (b[0] + 12, b[1] + 172, b[2] - 84, b[1] + 196))
    P.o_so(k, s, a.ix(s, '4'), (b[2] - 78, b[1] + 168, b[2] - 34, b[1] + 200), 'nut', 'ink', 'r')
    chu_pt(k, s, a.ix(s, '5'), (b[2] - 32, b[1] + 168, b[2] - 12, b[1] + 200))
    cham = a.den(s, LK + 'W40040')
    k.hop(s, cham, (b[0] + 12, b[1] + 223, b[0] + 26, b[1] + 237))
    k.op('set_prop', sid=s, index=cham, props={'Style': 3})
    k.text(s, cham, '', '')
    k.dat_anh(s, cham, k.mat_anh('moc_0', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 5, False, mau_rong='muted', day=1.5), nen='card'), states=[0])
    k.dat_anh(s, cham, k.mat_anh('moc_1', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 5, True), nen='card'), states=[1])
    tt = a.den(s, LK + 'W40040', ('Stopped', 'Đã dừng'), ('Preheating', 'Đang làm nóng'))
    P._den_chu(k, s, tt, (b[0] + 34, b[1] + 218, b[2] - 12, b[1] + 242), 'nut', 'ink', 'l')
    a.nen[s].append(k.pid(s, P.net(k, s, (b[0] + 12, b[1] + 258, b[2] - 12, b[1] + 259), 'line-card')))
    P.chu(k, s, (b[0] + 12, b[1] + 266, b[2] - 12, b[1] + 288), 'Note', 'Lưu ý', 'nhan-dam', 'ink-2', 'l', mot_dong=True)
    P.chu(k, s, (b[0] + 12, b[1] + 292, b[2] - 12, b[1] + 410),
          'Start batch stops preheat;\r\ngas stays as it is.\r\nDoes not run while air\r\nPID tuning is active.',
          'Bấm Bắt đầu mẻ thì làm nóng\r\ndừng, gas giữ nguyên.\r\nKhông chạy khi đang dò\r\nPID gió.', 'nhan', 'ink', 'l')
    # ---- cột giữa: nhiệt độ đích $M52 150…230, thời gian $M51 2…60 phút
    the_cong_tru(a, s, COT[1], 86, ('Target temperature (°C)', 'Nhiệt độ đích (°C)'), a.ix(s, '14'), a.ix(s, '17'), a.ix(s, '15'),
                 ('°C', '°C'), ('150 … 230 °C', '150 … 230 °C'))
    the_cong_tru(a, s, COT[1], 294, ('Preheat time (min)', 'Thời gian làm nóng (phút)'), a.ix(s, '27'), a.ix(s, '23'), a.ix(s, '28'),
                 ('min', 'phút'), ('2 … 60 min', '2 … 60 phút'))
    # ---- cột phải: nút làm nóng (W40040) + nguồn điều khiển
    c = (COT[2], 86, COT[2] + 326, 280)
    a.nen[s].append(P.the(k, s, c))
    P.chu(k, s, (c[0] + 12, c[1] + 4, c[2] - 12, c[1] + 34), 'Preheat', 'Làm nóng lồng', 'nhan-dam', 'ink', 'l', mot_dong=True)
    nut_vien_dam(k, s, a.ix(s, '2'), (c[0] + 12, c[1] + 44, c[2] - 12, c[1] + 114),
                 [('Start preheat', 'Bắt đầu làm nóng'), ('Stop preheat', 'Dừng làm nóng')])
    P.chu(k, s, (c[0] + 12, c[1] + 124, c[2] - 12, c[1] + 186), 'Gas and air are controlled\r\nby the roaster; drum by you.',
          'Gas và gió do máy điều khiển;\r\ntrống theo thợ.', 'nhan', 'ink-2', 'l')


# ------------------------------------------------------------------ màn 15 — màn khoá
def man_15(a):
    k, s = a.k, '15'
    P.man_chinh(k, s)
    P.chu(k, s, (8, 8, 600, 44), 'OTL-30A', 'OTL-30A', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    P.chu(k, s, (8, 44, 600, 66), 'Coffee roaster', 'Máy rang cà phê', 'nhan', 'ink-2', 'l', nen='page', mot_dong=True)
    c = (262, 110, 762, 470)
    a.nen[s].append(P.the(k, s, c))
    try:
        P.icon(k, s, 492, 136, 'khoa', 40, 'muc', 'card')
    except K.LoiKit:
        P.icon(k, s, 498, 142, 'khoa', 28, 'muc', 'card')
    P.chu(k, s, (c[0] + 12, 190, c[2] - 12, 226), 'Screen locked', 'Màn hình đang khoá', 'tieu-de', 'ink', 'c', mot_dong=True)
    P.chu(k, s, (c[0] + 12, 232, c[2] - 12, 256), 'Log in to operate the roaster.', 'Đăng nhập để vận hành máy.', 'nhan', 'ink-2', 'c', mot_dong=True)
    n = (387, 290, 637, 360)
    i = a.ix(s, '4')                                              # 1.10 v26: về màn 2, cấp 1 (đăng nhập)
    w, h = n[2] - n[0], n[3] - n[1]

    def ve(d, S):
        P._khung(d, S, w, h, 'header', 'header', 1, K.BO['nut'])
        P._dan_icon(d, S, 'nguoi-dung', 28, 'trang', 20, (h - 28) / 2.0)
    k.hop(s, i, n)
    P._nut_trong(k, s, i)
    k.dat_anh(s, i, k.mat_anh('nut-dang-nhap_%dx%d' % (w, h), w, h, ve))
    k.text(s, i, en='', vi='')
    k.ghi_vai(s, i, 'nut-chu', chinh=True, mat='header')
    P.chu(k, s, (n[0] + 56, n[1] + 2, n[2] - 8, n[3] - 2), 'Touch to log in', 'Chạm để đăng nhập', 'nut', 'on-header', 'l', nen='header',
          mot_dong=True)
    P.chu(k, s, (c[0] + 12, 380, c[2] - 12, 404), 'After login: operation screen.', 'Đăng nhập xong: về màn vận hành.', 'nhan', 'ink-2', 'c',
          mot_dong=True)
    d = (8, 522, 320, 592)
    a.nen[s].append(P.the(k, s, d))
    P.icon(k, s, d[0] + 12, d[1] + 21, 'dong-ho', 28, 'muc', 'card')
    P.o_so(k, s, a.ix(s, '1'), (d[0] + 48, d[1] + 6, d[2] - 12, d[1] + 36), 'nut', 'ink', 'l')        # giờ 5.4
    P.o_so(k, s, a.ix(s, '3'), (d[0] + 48, d[1] + 38, d[2] - 12, d[1] + 62), 'nhan', 'ink-2', 'l')    # ngày 5.3 (DD/MM/YYYY)


def dot_d(d, a):
    for f in (hop_8, hop_11, hop_16, hop_20, man_14, man_15):
        f(a)
    for s in ('17', '18'):
        hop_17_18(a, s)
    a.viec.append('đợt D: hộp 8, 11, 16, 17, 18, 20 (HOP-01), màn 14 (MP-01, KHOA-14), màn 15')


def chuoi_d(d):
    """Hàm them() cho ui_g3.dung: A (ui_g4) -> B (ui_g4b) -> C (ui_g4c) -> D."""
    G4.dot_a(d)
    man = list(G4B.MAN_DOT['B']) + list(G4C.MAN_C) + list(MAN_D)
    a = G4B.A4b(d, man)
    G4C.macro_dong_mp_c(a)
    G4B.dot_b(d, a)
    G4C.dot_c(d, a)
    dot_d(d, a)
    G4B.xoa_trang_tri(a, man)
    d.a4b = a
    d.viec += a.viec


def dung_d():
    os.makedirs(G4B.RA, exist_ok=True)
    o, h = G3.dung(out=G4B.out_cua('D'), them=chuoi_d, ra_json=G4B.RA + '/dung_AP4D.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    return o, h


def gac_d(phat_hanh=False):
    G4B.MAN_DOT.setdefault('C', G4C.MAN_C)
    G4B.MAN_DOT.setdefault('D', MAN_D)
    return G4B.gac('D', phat_hanh=phat_hanh)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_d()
        gac_d()
    elif lenh == 'gac':
        gac_d()
