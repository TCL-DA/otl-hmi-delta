# -*- coding: utf-8 -*-
"""AP4 — CÁC MÀN CÒN LẠI của HMI OTL-30A v28. Lệnh L33 "dựng đợt A" (thiết kế duyệt L32: bao-cao/AP4_thiet-ke-bo-sung_dot-A.md).

    python ui_g4.py dung        # v26 -> (chuỗi AP3 của ui_g3) -> đợt A -> OTL-30A-AI-<MMDD>-v28-AP4A.dpa + bộ gác gói AP4
    python ui_g4.py gac

Cộng dồn TRÊN CÙNG chuỗi từ v26 (sổ tay AP4 bước 1): gọi ui_g3.dung(them=...) — việc của AP4 chạy ngay trước bước xoá của AP3 (Kit còn
lấy mẫu từ màn 2, 3). Đợt A = màn phụ cài đặt 5, 24, 25, 9, 30:
  · màn phụ 1024 × 514 ở (0, 0) (ĐNTĐ-45, MP-01): thanh dưới (điều hướng + dock) là của màn nền; nút điều hướng màn nền mang macro
    Before Execute CLOSESUBSCREEN (NAV-02, NAV-01 luat_macro)
  · hàng tiêu đề: "Vận hành" = bản sao nút Exit 5:24 trỏ màn 2 (VH-01); "Hệ thống" = nút Exit cũ (→ 9, ĐNTĐ-46); Trước / Sau = Back / Next
  · màn 5: thẻ 3×2 của G1 (P.the_cai_dat); 24, 25, 9, 30: thẻ dày 3×3 (ĐNTĐ-39, ABW-04: giếng / nút 116 × 56)
  · khoá B2: ẩn biển cấm Delta, lớp che làm giếng thành ô hiển thị + dòng "Khoá khi đang có mẻ" (ĐNTĐ-40, KHOA-B2)
  · công tắc: chấm + chữ Bật / Tắt — chấm BẬT màu header, KHÔNG xanh (D1: cài đặt không phải trạng thái máy) (ĐNTĐ-41)
  · màn 30: bỏ 6 ô cân $M38…$M43 firmware không đọc (ĐNTĐ-43, CAN-01); $M30, $M44 một số lẻ (DOT-01)
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_g3 as G3  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L, LE = K.L, P.LE
LK = '{Link2}1@'
B2 = LK + 'B2'
MAN_A = ('5', '24', '25', '9', '30')
OUT = '%s/OTL-30A-AI-%s-v28-AP4A.dpa' % (G3.GOC, time.strftime('%m%d'))
RA = K.HS + '/thu-nghiem/AP4'
COT = [8 + 341 * i for i in range(3)]
HANG3 = [86 + 142 * j for j in range(3)]                    # thẻ dày 326 × 132 (ĐNTĐ-39)
HANG2 = [92 + 170 * j for j in range(2)]                    # thẻ G1 màn 5: 326 × 156 (v28_layout.man_cai_dat)
MP = {'Width': 1024, 'Height': 514, 'CenterSubScreen': 0, 'SubScreenX': 0, 'SubScreenY': 0}
O_TRUOC, O_SAU, O_THU3 = L['trang-truoc'], L['trang-sau'], L['lam-moi']   # 70 · 70 · 84 px
DONG_MP = 'CLOSESUBSCREEN %s'


class A4:
    def __init__(self, d):
        self.d, self.k = d, d.k
        self.A = d.A
        self.nen = {s: [] for s in MAN_A}
        self.viec = []
        self.pid_moi = {}

    def ix(self, sid, pid):
        return self.k.idx(sid, str(pid))

    def den(self, sid, dia_chi, c0=('', ''), c1=('', '')):
        return self.k.them_den(sid, dia_chi, c0, c1)


# ------------------------------------------------------------------ khung màn phụ
def man_phu(a, sid):
    k = a.k
    k.flush()
    a_, e, bnd, i, j = W.screen_range(k.ini, sid)
    scr = k.ini[bnd[i][0]:bnd[i][1]]
    for k_, v in MP.items():
        scr = W.setk(scr, k_, v)
    k.ini = k.ini[:bnd[i][0]] + scr + k.ini[bnd[i][1]:]
    k.nen_man(sid, 'page')


def hang_tieu_de(a, sid, en, vi, nut):
    """nut = [(pid hoặc None, hộp, icon, en, vi)] — pid None: bản sao nút Exit 5:24 trỏ màn 2 ('Vận hành', VH-01)."""
    k = a.k
    x1 = min(h[0] for _p, h, _i, _e, _v in nut if h != L['ve']) - 14
    for pid, hop, ic, e_, v_ in nut:
        if pid is None:
            i = k.op('copy_element', sid='5', index=a.ix('5', '24'), to_screen=sid, x=hop[0], y=hop[1],
                     props={'GoToScreenID': 2, 'GoToScreenName': 'PROGRAM MANUAL'})['to']['index']
            a.pid_moi.setdefault(sid, {})['van-hanh'] = k.pid(sid, i)
        else:
            i = a.ix(sid, pid)
        P.o_dieu_huong(k, sid, i, hop, ic, e_, v_)
    en, vi = K.nhan(en, vi)
    P.chu(k, sid, (106, 8, x1, 78), en, vi, 'tieu-de', 'ink', 'l', mot_dong=True, hep='en')   # tiêu đề EN: Arial Narrow (Latin-1)
    chip = a.den(sid, LK + 'W40023')
    a.nen[sid] += P.dai_trang_thai(k, sid, chip)


# ------------------------------------------------------------------ thẻ
LY_DO = {B2: ('Locked while a batch runs', 'Khoá khi đang có mẻ'),          # NGU-NGHIA dòng 159
         LK + 'B8': ('Auto roast only', 'Chỉ dùng ở rang tự động')}          # NGU-NGHIA dòng 164 ($M11 bấm được khi B8 = 1)


def _dong_khoa(a, sid, x, y, khoa):
    """Dòng dưới thẻ: icon khoá + "Cần quyền dịch vụ"; có khoá (coil, giá trị coil lúc khoá) thì chữ lý do thay chữ quyền đúng lúc khoá
    (ĐNTĐ-40)."""
    k = a.k
    P.icon(k, sid, x + 12, y, 'khoa', 24, 'muc', 'card')
    h = (x + 40, y + 1, x + 314, y + 23)
    if khoa is None:
        P.chu(k, sid, h, 'Service access required', 'Cần quyền dịch vụ', 'nhan', 'ink-2', 'l', mot_dong=True)
        return
    coil, khi = khoa
    P.chu(k, sid, h, 'Service access required', 'Cần quyền dịch vụ', 'nhan', 'ink-2', 'l', mot_dong=True, hien=(coil, 1 - khi))
    i = P.chu(k, sid, h, LY_DO[coil][0], LY_DO[coil][1], 'nhan', 'ink-2', 'l', mot_dong=True, hien=(coil, khi))
    k.ghi_vai(sid, i, 'ly-do-khoa')


def _khoa_an_bien_cam(a, sid, idx):
    """Giữ khoá liên động của v26 (coil, mức), chỉ ẩn biển cấm Delta (KHOA-B2)."""
    co = a.k.co_khoa(sid, idx)
    if co is None:
        return None
    a.k.khoa(sid, idx, co[0], muc=co[1], xem=0)
    return co[0], (1 if co[1] == '0' else 0)            # (coil, giá trị coil lúc KHOÁ): mức 0 = khoá khi coil = 1


def the_so(a, sid, o, pid, en, vi, dai_en, dai_vi, hep=False):
    """Thẻ dày 3×3: tiêu đề 16 đậm · giếng 116 × 56 số 32 đậm (ô nhập của v26) · dải cho phép · dòng khoá."""
    k = a.k
    x, y = COT[o % 3], HANG3[o // 3]
    a.nen[sid].append(P.the(k, sid, (x, y, x + 326, y + 132)))
    P.chu(k, sid, (x + 12, y + 4, x + 314, y + 42), en, vi, 'nhan-dam', 'ink', 'l', hep=hep)
    g = (x + 12, y + 44, x + 128, y + 100)
    idx = a.ix(sid, pid)
    coil = _khoa_an_bien_cam(a, sid, idx)
    a.nen[sid].append(P.gieng(k, sid, g))
    if coil:                                                  # lớp che: đang có mẻ -> ô hiển thị nền thẻ (dưới ô nhập, trên giếng)
        che = P.chu(k, sid, g, '', '', 'nhan', 'ink', 'l', hien=coil, mat='card')
        k.ghi_vai(sid, che, 'che-gieng')
        a.nen[sid].append(k.pid(sid, che))
    P.o_so(k, sid, idx, g, 'so-the', 'ink', 'c')
    k.ghi_vai(sid, idx, 'gieng-day')
    P.chu(k, sid, (x + 140, y + 46, x + 314, y + 66), 'Allowed range', 'Dải cho phép', 'nhan', 'ink-2', 'l', mot_dong=True)
    P.chu(k, sid, (x + 140, y + 70, x + 314, y + 94), dai_en, dai_vi, 'nut', 'ink', 'l', mot_dong=True)
    _dong_khoa(a, sid, x, y + 103, coil)


def the_cong_tac(a, sid, o, pid, en, vi, mo_en, mo_vi):
    """Thẻ công tắc (nút đa trạng thái v26): mặt 116 × 56 chấm vòng rỗng / đặc màu header + chữ CỦA NÚT Tắt / Bật (ĐNTĐ-41, D1)."""
    k = a.k
    x, y = COT[o % 3], HANG3[o // 3]
    a.nen[sid].append(P.the(k, sid, (x, y, x + 326, y + 132)))
    P.chu(k, sid, (x + 12, y + 4, x + 314, y + 42), en, vi, 'nhan-dam', 'ink', 'l')
    g = (x + 12, y + 44, x + 128, y + 100)
    idx = a.ix(sid, pid)
    coil = _khoa_an_bien_cam(a, sid, idx)
    w, h = g[2] - g[0], g[3] - g[1]

    def mat(bat):
        def ve(dr, S):
            P._khung(dr, S, w, h, 'card', 'line-ctrl', 1, K.BO['nut'])
            P._cham(dr, S, 22, h / 2.0, 8, bat, mau_dac='header', mau_rong='line-ctrl', day=2)
        return ve
    k.hop(sid, idx, g)
    P._nut_trong(k, sid, idx)
    for st in (0, 1):
        k.dat_anh(sid, idx, k.mat_anh('cong-tac-cham_%d_%dx%d' % (st, w, h), w, h, mat(st == 1), nen='card'), states=[st])
    k.text(sid, idx, en='Off', vi='Tắt', state=0)
    k.text(sid, idx, en='On', vi='Bật', state=1)
    for st in (0, 1):
        k.chu_kieu(sid, idx, 'nut', 'ink', 'c', state=st)
    k.ghi_vai(sid, idx, 'cong-tac-cham', mat='card')
    P.chu(k, sid, (x + 140, y + 46, x + 314, y + 98), mo_en, mo_vi, 'nhan', 'ink-2', 'l')
    _dong_khoa(a, sid, x, y + 103, coil)


def the_nut(a, sid, o, pid, en, vi, nhan, icon, nhan1=None):
    """Thẻ nút mở chức năng: nút cả bề rộng thẻ 302 × 56, icon 24 + chữ 18 đậm (chữ tĩnh trên mặt nút, không chặn chạm). Nút đa
    trạng thái (dò PID gió W40032) dùng chữ CỦA NÚT theo trạng thái (nhan, nhan1)."""
    k = a.k
    x, y = COT[o % 3], HANG3[o // 3]
    a.nen[sid].append(P.the(k, sid, (x, y, x + 326, y + 132)))
    P.chu(k, sid, (x + 12, y + 4, x + 314, y + 42), en, vi, 'nhan-dam', 'ink', 'l')
    g = (x + 12, y + 44, x + 314, y + 100)
    idx = a.ix(sid, pid)
    coil = _khoa_an_bien_cam(a, sid, idx)
    w, h = g[2] - g[0], g[3] - g[1]

    def ve(dr, S):
        P._khung(dr, S, w, h, 'card', 'line-ctrl', 1, K.BO['nut'])
        P._dan_icon(dr, S, icon, 24, 'muc', 14, (h - 24) / 2.0)
    k.hop(sid, idx, g)
    e0, s0 = k.el(sid, idx)
    if (W.getk(e0, 'Type'), W.getk(e0, 'SubType')) == ('12', '7'):
        # PH-86 (L33): Report List 12.7 — byte cao của Style chọn nơi lưu báo cáo: Style 0…4 -> DIAScreen "HMI does not support SMC
        # card", KHÔNG biên dịch (thi_nghiem_report.py). Style 256 (v26) vẽ viền VUÔNG đè khung bo của ảnh mặt; 259 = 256 + 3 (không
        # vẽ mặt, như Style 3 của nút khác) dịch được, chỉ còn ảnh mặt (thi_nghiem_report2.py, T-REPORT2/man30.png)
        k.op('set_prop', sid=str(sid), index=idx, props={'Style': 259})
        k.chen_khoa(sid, idx, 'UseBMPText', 0)
        k.op('set_state', sid=str(sid), index=idx, props={'Twinkles': 0})
    else:
        P._nut_trong(k, sid, idx)
    for st in range(len(s0)):
        k.dat_anh(sid, idx, k.mat_anh('nut-the_%s_%dx%d' % (icon, w, h), w, h, ve, nen='card'), states=[st])
    if nhan1:                                                 # chữ của nút theo trạng thái, căn giữa phần bên phải icon
        k.text(sid, idx, en=nhan[0], vi=nhan[1], state=0)
        k.text(sid, idx, en=nhan1[0], vi=nhan1[1], state=1)
        for st in (0, 1):
            k.chu_kieu(sid, idx, 'nut', 'ink', 'c', state=st)
    else:
        k.text(sid, idx, en='', vi='')
        P.chu(k, sid, (g[0] + 46, g[1] + 6, g[2] - 8, g[3] - 6), nhan[0], nhan[1], 'nut', 'ink', 'l', mot_dong=True, nen='card')
    k.ghi_vai(sid, idx, 'nut-the', mat='card')
    if coil:
        _dong_khoa(a, sid, x, y + 103, coil)


# ------------------------------------------------------------------ từng màn
def man_5(a):
    k, s = a.k, '5'
    man_phu(a, s)
    hang_tieu_de(a, s, 'Settings · Doors, gas correction', 'Cài đặt · Mở cửa, bù gas',
                 [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('24', O_THU3, 'thong-tin', 'System', 'Hệ thống'),
                  ('22', O_TRUOC, 'trang-truoc', 'Back', 'Trước'), ('23', O_SAU, 'trang-sau', 'Next', 'Sau')])
    import v28_layout as V
    for o, (pid, ts) in enumerate(zip(('10', '12', '14', '17', '19', '21'), V.THAM_SO)):
        x, y = COT[o % 3], HANG2[o // 3]
        en, vi = ts[2].replace('\n', '\r\n'), ts[1].replace('\n', '\r\n')
        dai = '%s %s' % (ts[5], ts[4])
        a.nen[s] += P.the_cai_dat(k, s, (x, y, x + 326, y + 156), a.ix(s, pid), en, vi, dai, dai)
    u = (8, 438, 864, 508)
    a.nen[s].append(P.the(k, s, u))
    P.icon(k, s, u[0] + 14, u[1] + 21, 'nguoi-dung', 28, 'muc', 'card')
    P.chu(k, s, (u[0] + 50, u[1] + 24, u[0] + 300, u[1] + 46), 'User accounts and passwords', 'Tài khoản và mật khẩu', 'nhan', 'ink', 'l',
          mot_dong=True)
    tk = a.ix(s, '25')                                        # 12.2 bảng mật khẩu (Password Table Setting)
    P.nut_chu(k, s, tk, (u[2] - 8 - 220, u[1] + 7, u[2] - 8, u[3] - 7), 'Manage', 'Quản lý', False)
    P.nut_chu(k, s, a.ix(s, '26'), (878, 438, 1016, 508), 'Log out', 'Đăng xuất', False)   # 12.5 Set Low Security


def man_24(a):
    s = '24'
    man_phu(a, s)
    hang_tieu_de(a, s, 'Settings · Charge, smoke, destoner', 'Cài đặt · Nạp, khói, tách đá',
                 [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('33', O_THU3, 'thong-tin', 'System', 'Hệ thống'),
                  ('31', O_TRUOC, 'trang-truoc', 'Back', 'Trước'), ('32', O_SAU, 'trang-sau', 'Next', 'Sau')])
    TS = [('12', 'Charge temperature tolerance (°C)', 'Dung sai nhiệt độ nạp (°C)', '1 … 10 °C'),
          ('14', 'Gas while heating to charge (%)', 'Gas khi gia nhiệt chờ nạp (%)', '5 … 100 %'),
          ('16', 'Gas restart temperature drop (°C)', 'Độ giảm nhiệt để bật lại gas (°C)', '10 … 100 °C'),
          ('19', 'Afterburner on temperature (°C)', 'Nhiệt độ bật đốt khói (°C)', '100 … 500 °C'),
          ('21', 'Afterburner run-on after drop (s)', 'Đốt khói chạy thêm sau khi xả (s)', '0 … 180 s'),
          ('23', 'Early cooling offset (°C)', 'Độ lệch bật làm nguội sớm (°C)', '0.0 … 1.0 °C'),
          ('26', 'Destoner run time (s)', 'Thời gian chạy tách đá (s)', '0 … 500 s'),
          ('28', 'Destoner lead time (s)', 'Bật tách đá trước khi hết giờ (s)', '0 … 15 s'),
          ('30', 'Maximum gas limit (%)', 'Trần gas (%)', '10 … 100 %')]
    for o, (pid, en, vi, dai) in enumerate(TS):
        the_so(a, s, o, pid, en, vi, dai, dai)
    a.k.op('set_prop', sid=s, index=a.ix(s, '23'), props={'DotNum': 1})        # DOT-01: $M30 thang 0,1 °C


def man_25(a):
    s = '25'
    man_phu(a, s)
    hang_tieu_de(a, s, 'Settings · Controller, burner', 'Cài đặt · Điều khiển, đầu đốt',
                 [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('31', O_THU3, 'thong-tin', 'System', 'Hệ thống'),
                  ('29', O_TRUOC, 'trang-truoc', 'Back', 'Trước'), ('30', O_SAU, 'trang-sau', 'Next', 'Sau')])
    TS = [(0, '12', 'BT / ET read register', 'Thanh ghi đọc BT / ET', '0 … 65534'),
          (1, '14', 'BT controller setpoint (°C)', 'Giá trị đặt đồng hồ BT (°C)', '180 … 300 °C'),
          (2, '16', 'BT setpoint register', 'Thanh ghi giá trị đặt BT', '0 … 65535'),
          (3, '19', 'PC Modbus slave ID', 'Địa chỉ Modbus của PC', '1 … 99'),
          (4, '21', 'PC Modbus baud rate', 'Tốc độ Modbus của PC (baud)', '9600 … 57600')]
    for o, pid, en, vi, dai in TS:
        the_so(a, s, o, pid, en, vi, dai, dai)
    # C4-M11b (Phụ lục C.4): ô nhập số mẻ lặp $M11 = bản sao chức năng của 2:67 (khoá B8 mức 1) ở chỗ trống của lưới
    i = a.k.op('copy_element', sid='2', index=a.ix('2', '67'), to_screen=s, x=0, y=0)['to']['index']
    a.pid_moi.setdefault(s, {})['M11'] = a.k.pid(s, i)
    the_so(a, s, 5, a.k.pid(s, i), 'Auto batch repeat count', 'Số mẻ lặp tự động', '1 … 15', '1 … 15')
    the_cong_tac(a, s, 6, '24', 'Auto gas off at drop / stop', 'Tự tắt gas khi xả / dừng',
                 'Gas off at drop\r\nand at program stop', 'Tắt gas lúc xả và\r\nlúc dừng chương trình')
    the_cong_tac(a, s, 7, '26', 'Premix burner', 'Đầu đốt premix', 'No flame signal wait;\r\ngas limit max. 50 %',
                 'Không chờ tín hiệu lửa;\r\ntrần gas tối đa 50 %')
    the_cong_tac(a, s, 8, '28', 'Vacuum pressure control', 'Điều áp hút (PID gió)', 'Air follows the\r\nvacuum setpoint (Pa)',
                 'Gió chạy theo áp hút\r\nđặt (Pa)')


def man_9(a):
    s = '9'
    man_phu(a, s)
    hang_tieu_de(a, s, 'Settings · System', 'Cài đặt · Hệ thống',
                 [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('3', O_THU3, 'cai-dat', 'Settings', 'Thông số'),
                  ('30', O_TRUOC, 'can', 'Scale', 'Cân'), ('31', O_SAU, 'khoa', 'Lock', 'Khoá')])
    # thẻ 0: 12.6 = MENU HỆ THỐNG của panel (mockup L32 ghi nhầm "Tài khoản" — tài khoản 12.2 nằm ở màn 5)
    the_nut(a, s, 0, '57', 'Panel system menu', 'Menu hệ thống panel', ('Open menu', 'Mở menu'), 'thong-tin')
    the_nut(a, s, 1, '2', 'Screen brightness', 'Độ sáng màn hình', ('Adjust', 'Chỉnh độ sáng'), 'thong-tin')
    the_nut(a, s, 2, '5', 'Panel report', 'Báo cáo panel', ('Open report', 'Xem báo cáo'), 'thong-tin')
    the_nut(a, s, 3, '7', 'Date and time', 'Ngày và giờ', ('Set date and time', 'Đặt ngày giờ'), 'dong-ho')
    the_nut(a, s, 4, '11', 'Roast log', 'Nhật ký rang', ('View past batches', 'Xem đồ thị mẻ cũ'), 'do-thi')
    the_cong_tac(a, s, 5, '24', 'Tray discharge mode', 'Chế độ xả khay', 'Auto tray discharge\r\nafter cooling',
                 'Tự động xả khay\r\nsau làm nguội')
    the_so(a, s, 6, '17', 'Pressure sensor lower limit (Pa)', 'Giới hạn dưới cảm biến áp (Pa)', '-2000 … 2000 Pa', '-2000 … 2000 Pa')
    the_so(a, s, 7, '16', 'Pressure sensor upper limit (Pa)', 'Giới hạn trên cảm biến áp (Pa)', '-2000 … 2000 Pa', '-2000 … 2000 Pa')
    the_nut(a, s, 8, '27', 'Air PID auto-tuning', 'Tự dò PID gió', ('Start tuning', 'Bắt đầu dò'), 'gio', nhan1=('Stop tuning', 'Dừng dò'))


def man_30(a):
    s = '30'
    man_phu(a, s)
    hang_tieu_de(a, s, 'Settings · Scale and loader', 'Cài đặt · Cân và hút liệu',
                 [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('17', (634, 8, 718, 78), 'cai-dat', 'Settings', 'Thông số')])
    the_so(a, s, 0, '16', 'Min. weight left to load (kg)', 'Còn lại tối thiểu để hút (kg)', '0.0 … 99.9 kg', '0.0 … 99.9 kg')
    a.k.op('set_prop', sid=s, index=a.ix(s, '16'), props={'DotNum': 1})        # DOT-01: $M44 thang 0,1 kg (Program.h:2483)


CAN_XOA = ('4', '6', '8', '10', '12', '14')                   # $M38…$M43 — firmware 3.13 không đọc (PH-84, ĐNTĐ-43, CAN-01)
NAV_MP = ('75', '87')                                         # nút điều hướng màn nền (màn 2) + bản sao "Cảnh báo" (NAV-01)


def macro_dong_mp(a):
    """NAV-02 (ĐNTĐ-45): nút điều hướng màn nền mang Before Execute CLOSESUBSCREEN cho mọi màn phụ cài đặt — chạm khi màn phụ đang mở
    thì màn phụ đóng rồi mới chuyển màn (E-NAV2). Macro cũ (nếu có) giữ ở đầu (luật chỉ nối cuối)."""
    import ui_macro28 as MC
    k = a.k
    them = [DONG_MP % s for s in MAN_A]
    for pid, goc in [(p_, p_) for p_ in NAV_MP] + [(str(a.d.pid_canh_bao), '87')]:
        cu = MC.chu(a.A['el'][('2', goc)]['mac'].get('BeforeExecMacroLen') or [])   # macro Before Execute của v26 (bản sao: của gốc 2:87)
        cu = [x for x in cu if x.strip()]
        k.op('macro_write', code='\n'.join(cu + them) + '\n', kind='BeforeExecMacro', sid='2', index=a.ix('2', pid))
        a.viec.append('2:%s Before Execute: %d dòng cũ + %d CLOSESUBSCREEN' % (pid, len(cu), len(them)))


def dot_a(d):
    a = A4(d)
    for f in (man_5, man_24, man_25, man_9, man_30):
        f(a)
    macro_dong_mp(a)
    # ---- xoá ở CUỐI: 6 ô cân (CAN-01) + mọi phần tử trang trí thuần của 5 màn (TT-AP4A, luật ĐNTĐ-21)
    k = a.k
    for p_ in CAN_XOA:
        k.op('delete_element', sid='30', index=a.ix('30', p_))
    n_tt = 0
    for s in MAN_A:
        tt = sorted((p_ for (s_, p_), v in a.A['el'].items() if s_ == s and G._trang_tri_thuan(v)), key=int)
        for p_ in tt:
            k.op('delete_element', sid=s, index=a.ix(s, p_))
        n_tt += len(tt)
        k.lop(s, a.nen[s])
    a.viec.append('xoá 6 ô cân (CAN-01) + %d phần tử trang trí thuần của 5 màn (TT-AP4A)' % n_tt)
    d.a4 = a


def dung(out=OUT):
    os.makedirs(RA, exist_ok=True)
    o, h = G3.dung(out=out, them=dot_a, ra_json=RA + '/dung_AP4A.json')
    j = json.load(open(RA + '/dung_AP4A.json', encoding='utf-8'))
    print('  ra %s %s' % (os.path.basename(o), h))
    return o, h


def gac(out=OUT, phat_hanh=False):
    r = G.chay(K.SRC, out, goi='AP4', kieu=('2',) + MAN_A, ra=RA + '/gac_AP4A.json', phat_hanh=phat_hanh)
    print('BỘ GÁC (gói AP4%s): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép · %d nợ bàn giao' % (
        ', phát hành' if phat_hanh else '', len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep']), len(r['no_ban_giao'])))
    for v in r['vi_pham_chuc_nang'][:40]:
        print('  CN', str(v)[:230])
    for v in r['vi_pham_kieu'][:40]:
        print('  KIỂU', str(v)[:200])
    for v in r['no_ban_giao']:
        print('  NỢ', v)
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        o, _h = dung()
        gac(o)
    elif lenh == 'gac':
        gac()
