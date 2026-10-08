# -*- coding: utf-8 -*-
"""AP4 đợt B…E của HMI OTL-30A v28 — lệnh L38 (06/10/2026: "làm đi, cái mà bạn nghĩ là nên làm" sau khi chủ máy duyệt thiết kế
B–E ở L35–L37: bao-cao/AP4_thiet-ke-bo-sung_dot-BE.md §6).

    python ui_g4b.py dung [B|C|D|E]   # v26 -> chuỗi AP3 -> đợt A (ui_g4) -> đợt B… -> OTL-30A-AI-<MMDD>-v28-AP4<đợt>.dpa
    python ui_g4b.py gac  [B|C|D|E]

Cộng dồn trên CÙNG chuỗi (như ui_g4): mọi việc chạy trong móc them() của ui_g3.dung, trước bước xoá của AP3.
Đợt B (mockup 04 G1 + B1):
  · màn hồ sơ 6 / 12 / 13 giữ là MÀN CHÍNH (R-MOD-08: firmware đọc số màn) -> thanh dưới là BẢN SAO chức năng của thanh dưới
    màn 2 (NAV-03a…c, DOCK-04a…g), mục "Hồ sơ" tô sáng
  · 10 hồ sơ / trang: nút chọn 70 × 70 (số + vòng / dấu chọn, khoá B2 ẩn biển cấm -> dòng lý do dưới tiêu đề, KHOA-B2b), ô tên
    44 px (ABW-03), dòng ngày giờ + thời lượng mẻ đọc W406xx
  · cột phải: hồ sơ đang chọn ($M1000, đèn W40119, % nạp W40121 + thanh 6 px), mốc của hồ sơ, ô DE / FCs, ô nhiệt nạp $M23
    (DNTD-11b — bản sao 2:74), So sánh · Xoá hồ sơ · Xoá toàn bộ (giữ khoá B4 / B2 + biển cấm, cấp 2)
  · màn 19 thành màn phụ 1024 × 514 (MP-01), "Vận hành" / "Trước" = bản sao nút Exit 5:24 (VH-01, VH-02), cột "Mẻ / hồ sơ",
    "--:--" khi giai đoạn chưa tới (DNTD-63: cờ $3041…$3044 nối cuối macro đồng hồ, CMP-01)
  · nút điều hướng màn nền đóng MỌI màn phụ v28 trước khi chuyển (NAV-02 mở rộng: 5, 24, 25, 9, 30, 1, 10, 14, 19)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4 as G4  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L = K.L
LK = '{Link2}1@'
B2, B6 = LK + 'B2', LK + 'B6'
RA = K.HS + '/thu-nghiem/AP4'
DOT = ('B', 'C', 'D', 'E')
MAN_PHU = ('5', '24', '25', '9', '30', '1', '10', '14', '19')     # NAV-02 mở rộng (L38)
TRANG_HS = (('6', 0, None, '12'), ('12', 10, '6', '13'), ('13', 20, '12', None))   # (màn, hồ sơ đầu, trang trước, trang sau)


def out_cua(dot):
    return '%s/OTL-30A-AI-%s-v28-AP4%s.dpa' % (G3.GOC, time.strftime('%m%d'), dot)


class A4b(G4.A4):
    """Như G4.A4 + tìm phần tử theo chức năng ở NGUỒN v26 (không gõ tay nPartsID của từng trang)."""
    def __init__(self, d, man):
        super().__init__(d)
        for s in man:
            self.nen.setdefault(s, [])

    def tim(self, sid, loai, cao=None, **kv):
        """nPartsID duy nhất ở màn sid (nguồn v26) có Type.SubType = loai, các khoá kv đúng giá trị và (nếu có) cao px. Vân tay
        chức năng không giữ khoá chỉ-hiển-thị (Width, Height…) -> chiều cao lấy từ trường 'hop' (x0, y0, x1, y1)."""
        ra = [p for (s, p), v in self.A['el'].items() if s == sid and '%s.%s' % (G._g(v, 'Type'), G._g(v, 'SubType')) == loai
              and all(G._g(v, k_) == str(x) for k_, x in kv.items()) and (cao is None or v['hop'][3] - v['hop'][1] == cao)]
        if len(ra) != 1:
            raise K.LoiKit('màn %s: tìm %s %r ra %d phần tử %r' % (sid, loai, kv, len(ra), ra))
        return ra[0]

    def itim(self, sid, loai, **kv):
        return self.ix(sid, self.tim(sid, loai, **kv))


# ------------------------------------------------------------------ dùng chung
def macro_dong_mp(a):
    """NAV-02 mở rộng (L38): viết lại Before Execute của 2:75, 2:87 và bản sao 'Cảnh báo' = macro v26 + CLOSESUBSCREEN cho MỌI màn
    phụ v28 (thay bản 5 màn của ui_g4 — macro_write ghi đè cả macro). Chạy TRƯỚC khi chép thanh dưới sang màn khác."""
    import ui_macro28 as MC
    k = a.k
    them = [G4.DONG_MP % s for s in MAN_PHU]
    for pid, goc in [(p_, p_) for p_ in G4.NAV_MP] + [(str(a.d.pid_canh_bao), '87')]:
        cu = [x for x in MC.chu(a.A['el'][('2', goc)]['mac'].get('BeforeExecMacroLen') or []) if x.strip()]
        k.op('macro_write', code='\n'.join(cu + them) + '\n', kind='BeforeExecMacro', sid='2', index=a.ix('2', pid))
    a.viec.append('NAV-02: Before Execute của 2:75, 2:87, bản sao Cảnh báo đóng %d màn phụ' % len(them))


def thanh_duoi_ban_sao(a, sid, mo):
    """Thanh dưới của màn chính khác màn 2 = BẢN SAO chức năng của thanh dưới màn 2 (đã dựng ở AP3): 3 mục điều hướng, 7 ô lệnh,
    đèn có lửa 2:36, dải lý do khoá B6. mo = mục điều hướng đang mở."""
    k, d = a.k, a.d

    def chep(pid):
        return k.op('copy_element', sid='2', index=k.idx('2', str(pid)), to_screen=sid)['to']['index']
    nav = [(chep('75'), 'cai-dat', 'Settings', 'Cài đặt'), (chep('87'), 'ho-so', 'Profiles', 'Hồ sơ'),
           (chep(d.pid_canh_bao), 'canh-bao', 'Alarms', 'Cảnh báo')]
    dock = [(chep(p_), ic, en, vi, hep) for p_, ic, en, vi, hep in G3.DOCK]
    a.nen[sid] += P.thanh_duoi(k, sid, nav, dock, mo=mo)
    chep('36')                                                # đèn có lửa: giữ hộp, ảnh, Twinkles của AP3 (COL-07)
    for idx in [x[0] for x in dock if x[1] in ('quat-lam-nguoi', 'tay-dao')]:
        if k.co_khoa(sid, idx) != (B6, '0', '0'):
            raise K.LoiKit('bản sao ô lệnh %s/%s không mang khoá B6 ẩn biển cấm của AP3: %r' % (sid, idx, k.co_khoa(sid, idx)))
    g4, g5 = L['dock'][4], L['dock'][5]
    x0, y0, x1, y1 = g4[0], g4[1] + 30, g5[2], g4[3]
    w, h = x1 - x0, y1 - y0

    def ve(dr, S_):
        o = S_ / 2.0
        dr.rounded_rectangle([o, o, w * S_ - o - 1, h * S_ - o - 1], radius=K.BO['nut'] * S_, fill=K.mau('card'), outline=K.mau('line-ctrl'),
                             width=S_, corners=(False, False, True, True))
    dai = a.den(sid, B6)
    k.hop(sid, dai, (x0, y0, x1, y1))
    k.op('set_prop', sid=sid, index=dai, props={'Style': 3})
    k.text(sid, dai, '', '')
    k.dat_anh(sid, dai, k.mat_anh('khoa-b6_%dx%d' % (w, h), w, h, ve, nen='page'), states=[1])
    k.ghi_vai(sid, dai, 'khoa-b6', mat_st={'1': 'card'})
    i = P.chu(k, sid, (x0 + 4, y0 + 1, x1 - 4, y1 - 1), 'Locked by controller', 'Bộ điều khiển đang khoá', 'nhan', 'ink-2', 'c', nen='card',
              hien=(B6, 1), rong_dong=110 if K.FONT_UI == 'Arial' else None)   # Noto: 2 dòng cần 44 px > dải 38 -> một dòng
    k.ghi_vai(sid, i, 'ly-do-khoa', mat='card')


def dai_trang_thai(a, sid):
    a.nen[sid] += P.dai_trang_thai(a.k, sid, a.den(sid, LK + 'W40023'))


def so(a, sid, idx, hop, vai='nhan', mau_='ink-2', can='c', hep=False):
    P.o_so(a.k, sid, idx, hop, vai, mau_, can, hep=hep)


def mat_nut(k, w, h, nen, vien, day, ten, ve_them=None):
    def ve(dr, S_):
        P._khung(dr, S_, w, h, nen, vien, day, K.BO['nut'])
        if ve_them:
            ve_them(dr, S_)
    return k.mat_anh(ten, w, h, ve, nen='page')


# ------------------------------------------------------------------ ĐỢT B — màn hồ sơ 6 / 12 / 13
def chon_ho_so(a, sid, idx, hop, so_ho_so):
    """Nút chọn hồ sơ 70 × 70 (công tắc 1.5 v26, ghi W402xx): chưa chọn = mặt trắng + vòng rỗng góc dưới phải; đang chọn = mặt
    header + dấu chọn trắng. Số hồ sơ (không đổi theo ngôn ngữ — TK5 cho phép) VẼ TRONG ẢNH MẶT góc trên trái như mockup: chữ của
    nút căn trái thì Delta vẽ sát mép (bộ gác L38: lề 0 px), căn trên chạm viền (PH-44). Khoá B2 giữ, ẩn biển cấm (KHOA-B2b)."""
    from PIL import ImageFont
    k = a.k
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    k.hop(sid, idx, hop)
    P._nut_trong(k, sid, idx)

    def so_(mau_):
        def ve(dr, S_):
            f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', K.VAI['tieu-de'][0] * S_)
            dr.text((8 * S_, 17 * S_), '%02d' % so_ho_so, font=f, fill=K.mau(mau_), anchor='lm')
        return ve
    p0 = mat_nut(k, w, h, 'card', 'line-ctrl', 1, 'chon-hs_0_%02d_%dx%d' % (so_ho_so, w, h),
                 lambda dr, S_: (so_('ink')(dr, S_), P._cham(dr, S_, 52, 52, 8, False, mau_rong='line-ctrl', day=2)))
    p1 = mat_nut(k, w, h, 'header', 'header', 1, 'chon-hs_1_%02d_%dx%d' % (so_ho_so, w, h),
                 lambda dr, S_: (so_('on-header')(dr, S_), P._dan_icon(dr, S_, 'dong-y', 24, 'trang', 40, 40)))
    k.dat_anh(sid, idx, p0, states=[0])
    k.dat_anh(sid, idx, p1, states=[1])
    k.text(sid, idx, en='', vi='')
    k.ghi_vai(sid, idx, 'chon-ho-so', mat_st={'0': 'card', '1': 'header'})
    G4._khoa_an_bien_cam(a, sid, idx)


def dong_ngay(a, sid, x, y, n):
    """Dòng dưới ô tên: ngày W40601+7n / +1 / +2, giờ +3 : +4 (lúc rang) · thời lượng mẻ +5 : +6 (cột 'Time' của v26)."""
    k = a.k
    w0 = 40601 + 7 * n
    c = [(w0, 20), ('/', 7), (w0 + 1, 20), ('/', 7), (w0 + 2, 20), (None, 8), (w0 + 3, 20), (':', 5), (w0 + 4, 20),
         ('·', 14), (w0 + 5, 20), (':', 5), (w0 + 6, 20)]
    xx = x
    for v, wd in c:
        if isinstance(v, int):
            so(a, sid, a.itim(sid, '5.1', ReadVar=LK + 'W%d' % v), (xx, y, xx + wd, y + 20))
        elif v:
            P.chu(k, sid, (xx, y, xx + wd, y + 20), v, v, 'nhan', 'ink-2', 'c', mot_dong=True)
        xx += wd
    return xx


def so_gio(a, sid, x1, y, ten_mm, ten_ss, dv=None, so_idx=None, w_so=46):
    """Cụm căn PHẢI tới x1: [số đo][đơn vị] · [mm]:[ss]. Trả x trái của cụm."""
    k = a.k
    x = x1
    if ten_ss:
        so(a, sid, ten_ss, (x - 20, y, x, y + 20), 'nhan-dam', 'ink', 'c')
        P.chu(k, sid, (x - 25, y, x - 20, y + 20), ':', ':', 'nhan-dam', 'ink', 'c', mot_dong=True)
        so(a, sid, ten_mm, (x - 45, y, x - 25, y + 20), 'nhan-dam', 'ink', 'c')
        x -= 45
    if so_idx is not None:
        if ten_ss:
            P.chu(k, sid, (x - 14, y, x, y + 20), '·', '·', 'nhan-dam', 'ink', 'c', mot_dong=True)
            x -= 14
        P.chu(k, sid, (x - 26, y, x, y + 20), dv, dv, 'nhan-dam', 'ink', 'l', mot_dong=True)
        x -= 26
        so(a, sid, so_idx, (x - w_so, y, x, y + 20), 'nhan-dam', 'ink', 'r')
        x -= w_so
    return x


def nut_xoa(a, sid, idx, hop, dong2):
    """Nút Xoá (cấp 2): giữ khoá B4 / B2 của v26 nhưng ẨN biển cấm Delta (KHOA-XOA) — soi ảnh L38: biển cấm 38 px đè cả hai dòng chữ
    của nút 70 px (như nút chế độ màn 2, ĐNTĐ-16 B). Thay bằng icon khoá 24 px giữa nút = đèn đọc CHÍNH coil khoá."""
    k = a.k
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    k.hop(sid, idx, hop)
    P._nut_trong(k, sid, idx)
    k.dat_anh(sid, idx, mat_nut(k, w, h, 'card', 'line-ctrl', 1, 'nut-xoa_%dx%d' % (w, h)))
    k.text(sid, idx, en='', vi='')
    k.ghi_vai(sid, idx, 'nut-xoa', mat='card')
    coil, khi = G4._khoa_an_bien_cam(a, sid, idx)
    den = a.den(sid, coil)
    xk = hop[0] + (w - 24) // 2
    k.hop(sid, den, (xk, hop[1] + 23, xk + 24, hop[1] + 47))
    k.op('set_prop', sid=sid, index=den, props={'Style': 3})
    k.text(sid, den, '', '')
    k.dat_anh(sid, den, k.icon('khoa', 24, 'muc', 'card'), states=[khi])
    k.ghi_vai(sid, den, 'icon-khoa')
    P.chu(k, sid, (hop[0] + 4, hop[1] + 2, hop[2] - 4, hop[1] + 22), 'Delete', 'Xoá', 'nut', 'ink', 'c', nen='card', mot_dong=True)
    P.chu(k, sid, (hop[0] + 4, hop[1] + 48, hop[2] - 4, hop[1] + 68), dong2[0], dong2[1], 'nhan-dam', 'ink', 'c', nen='card', mot_dong=True)


def man_ho_so(a, sid, dau, truoc, sau):
    k = a.k
    P.man_chinh(k, sid)
    trang = dau // 10 + 1
    # ---- hàng tiêu đề
    P.o_dieu_huong(k, sid, a.itim(sid, '1.10', GoToScreenID=2), L['ve'], 've-van-hanh', 'Operate', 'Vận hành')
    P.chu(k, sid, (106, 10, 452, 46), 'Profiles · page %d/3' % trang, 'Hồ sơ rang · trang %d/3' % trang, 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    i = P.chu(k, sid, (106, 50, 452, 74), 'Batch running: selection locked', 'Đang có mẻ: không đổi được hồ sơ', 'nhan', 'ink-2', 'l', nen='page',
              mot_dong=True, hien=(B2, 1))
    k.ghi_vai(sid, i, 'ly-do-khoa')
    P.o_dieu_huong(k, sid, a.itim(sid, '1.5', WriteVar=LK + 'W40039'), L['lam-moi'], 'lam-moi', 'Refresh', 'Làm mới')
    if truoc:
        P.o_dieu_huong(k, sid, a.itim(sid, '1.10', GoToScreenID=truoc), L['trang-truoc'], 'trang-truoc', 'Back', 'Trước')
    if sau:
        P.o_dieu_huong(k, sid, a.itim(sid, '1.10', GoToScreenID=sau), L['trang-sau'], 'trang-sau', 'Next', 'Sau')
    dai_trang_thai(a, sid)
    # ---- 10 hồ sơ
    for r in range(10):
        n = dau + r
        x, y = L['hs.cot'][r // 5], L['hs.dong'][r % 5]
        chon_ho_so(a, sid, a.itim(sid, '1.5', WriteVar=LK + 'W%d' % (40201 + n)), (x, y, x + 70, y + 70), n + 1)
        g = (x + 84, y, x + 348, y + 44)
        a.nen[sid].append(P.gieng(k, sid, g))
        ten = a.itim(sid, '6.2', WriteVar='$M%d' % (100 + 30 * n))
        P.o_so(k, sid, ten, (g[0] + 8, g[1], g[2] - 8, g[3]), 'nhan-dam', 'ink', 'l')
        k.ghi_vai(sid, ten, 'o-ten-ho-so')
        dong_ngay(a, sid, x + 92, y + 48, n)
    # ---- cột phải: hồ sơ đang chọn
    c = L['hs.chon']
    a.nen[sid].append(P.the(k, sid, c))
    P.chu(k, sid, (c[0] + 12, c[1] + 4, c[2] - 12, c[1] + 24), 'Selected profile', 'Hồ sơ đang chọn', 'nhan', 'ink-2', 'l', mot_dong=True)
    so(a, sid, a.itim(sid, '5.2', ReadVar='$M1000'), (c[0] + 12, c[1] + 25, c[2] - 12, c[1] + 49), 'nut', 'ink', 'l')
    cham = a.itim(sid, '2.1', cao=50, ReadVar=LK + 'W40119')
    k.hop(sid, cham, (c[0] + 12, c[1] + 54, c[0] + 26, c[1] + 68))
    k.op('set_prop', sid=sid, index=cham, props={'Style': 3})
    k.bo_anh(sid, cham)
    k.text(sid, cham, '', '')
    k.dat_anh(sid, cham, k.mat_anh('moc_0', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 5, False, mau_rong='muted', day=1.5), nen='card'), states=[0])
    k.dat_anh(sid, cham, k.mat_anh('moc_1', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 5, True), nen='card'), states=[1])
    k.op('set_state', sid=sid, index=cham, props={'Twinkles': 0})
    hl = a.itim(sid, '2.1', cao=24, ReadVar=LK + 'W40119')
    P._den_chu(k, sid, hl, (c[0] + 30, c[1] + 50, c[0] + 150, c[1] + 72), 'nhan-dam', 'ink', 'l')
    k.bo_anh(sid, hl)
    k.text(sid, hl, 'Not loaded', 'Chưa nạp', state=0)
    k.text(sid, hl, 'Valid', 'Hợp lệ', state=1)
    k.op('set_state', sid=sid, index=hl, props={'Twinkles': 0})
    P.chu(k, sid, (c[0] + 130, c[1] + 50, c[2] - 64, c[1] + 72), 'Loaded', 'Đã nạp', 'nhan', 'ink-2', 'r', mot_dong=True)
    so(a, sid, a.itim(sid, '5.1', ReadVar=LK + 'W40121'), (c[2] - 60, c[1] + 50, c[2] - 30, c[1] + 72), 'nhan-dam', 'ink', 'r')
    P.chu(k, sid, (c[2] - 28, c[1] + 50, c[2] - 12, c[1] + 72), '%', '%', 'nhan-dam', 'ink', 'l', mot_dong=True)
    thanh = a.itim(sid, '3.1', ReadVar=LK + 'W40121')
    k.hop(sid, thanh, (c[0] + 12, c[1] + 74, c[2] - 12, c[1] + 79))
    a.thanh_nap = getattr(a, 'thanh_nap', []) + ['%s:%s' % (sid, k.pid(sid, thanh))]
    # ---- mốc của hồ sơ
    m = L['hs.moc']
    a.nen[sid].append(P.the(k, sid, m))
    for j, (en, vi, so_, mm, ss, dv) in enumerate((
            ('Charge', 'Nhiệt nạp', 40103, None, None, '°C'), ('TP', 'TP', 40104, 40105, 40106, '°C'),
            ('DEV', 'DEV', 40113, 40114, 40115, '%'), ('Drop', 'Xả', 40116, 40117, 40118, '°C'))):
        yy = m[1] + 4 + 21 * j
        P.chu(k, sid, (m[0] + 12, yy, m[0] + 100, yy + 20), en, vi, 'nhan', 'ink-2', 'l', mot_dong=True)
        so_gio(a, sid, m[2] - 12, yy, a.itim(sid, '5.1', ReadVar=LK + 'W%d' % mm) if mm else None,
               a.itim(sid, '5.1', ReadVar=LK + 'W%d' % ss) if ss else None, dv, a.itim(sid, '5.1', ReadVar=LK + 'W%d' % so_))
    # ---- ngưỡng DE / FCs của hồ sơ (ô nhập 1 số lẻ của v26: chữ 18 đậm cho vừa giếng 70 px)
    for g, en, vi, ghi, mm, ss in ((L['hs.de'], 'DE °C', 'DE °C', 40107, 40108, 40109), (L['hs.fcs'], 'FCs °C', 'FCs °C', 40110, 40111, 40112)):
        a.nen[sid].append(P.gieng(k, sid, g))
        o = a.itim(sid, '6.1', WriteVar=LK + 'W%d' % ghi)
        P.o_so(k, sid, o, g, 'nut', 'ink', 'c')
        k.ghi_vai(sid, o, 'gieng-nguong')
        P.chu(k, sid, (g[0] - 58, g[1] + 8, g[0] - 4, g[1] + 30), en, vi, 'nhan-dam', 'ink', 'l', nen='page', mot_dong=True)
        x = g[0] - 58
        so(a, sid, a.itim(sid, '5.1', ReadVar=LK + 'W%d' % mm), (x, g[1] + 36, x + 20, g[1] + 58), 'nhan', 'ink-2', 'c')
        P.chu(k, sid, (x + 20, g[1] + 36, x + 26, g[1] + 58), ':', ':', 'nhan', 'ink-2', 'c', nen='page', mot_dong=True)
        so(a, sid, a.itim(sid, '5.1', ReadVar=LK + 'W%d' % ss), (x + 26, g[1] + 36, x + 46, g[1] + 58), 'nhan', 'ink-2', 'c')
    # ---- nhiệt nạp rang thường $M23 (DNTD-11b: bản sao chức năng của 2:74, khoá B8 + biển cấm)
    n_ = L['hs.nhiet-nap']
    a.nen[sid].append(P.gieng(k, sid, n_))
    o = k.op('copy_element', sid='2', index=k.idx('2', '74'), to_screen=sid, x=n_[0], y=n_[1])['to']['index']
    P.o_so(k, sid, o, n_, 'so-the', 'ink', 'c')
    k.ghi_vai(sid, o, 'gieng-nguong')
    for j, (en, vi, vai, mau_) in enumerate((('Charge temp.', 'Nhiệt nạp', 'nhan-dam', 'ink'), ('manual (°C)', 'rang thường (°C)', 'nhan', 'ink'),
                                             ('0.0 … 250.0', '0.0 … 250.0', 'nhan', 'ink-2'))):
        P.chu(k, sid, (732, n_[1] + 2 + 22 * j, n_[0] - 6, n_[1] + 24 + 22 * j), en, vi, vai, mau_, 'l', nen='page', mot_dong=True)
    # ---- So sánh · Xoá hồ sơ · Xoá toàn bộ
    b0, b1, b2 = L['hs.nut']
    P.o_dieu_huong(k, sid, a.itim(sid, '1.10', GoToScreenID=19), b0, 'do-thi', 'Compare', 'So sánh')
    nut_xoa(a, sid, a.itim(sid, '1.10', GoToScreenID=8), b1, ('profile', 'hồ sơ'))
    nut_xoa(a, sid, a.itim(sid, '1.10', GoToScreenID=11), b2, ('all', 'toàn bộ'))
    P.chu(k, sid, (732, 488, 1016, 508), 'Delete needs level 2 access', 'Xoá cần quyền cấp 2', 'nhan', 'ink-2', 'l', nen='page', mot_dong=True)
    thanh_duoi_ban_sao(a, sid, 1)


# ------------------------------------------------------------------ ĐỢT B — màn 19 so sánh mẻ với hồ sơ
PHA = (('Drying', 'Sấy khô', 'Charge → DE', 'Nạp → DE'), ('Maillard', 'Maillard', 'DE → FCs', 'DE → FCs'),
       ('Development', 'Phát triển', 'FCs → Drop', 'FCs → Xả'), ('Total roast time', 'Tổng thời gian rang', 'Charge → Drop', 'Nạp → Xả'))
CO_PHA = ('$3041.0', '$3042.0', '$3043.0', '$3044.0')       # DNTD-63: bit 0 = 1 khi giai đoạn đã có số liệu mẻ (macro đồng hồ, CMP-01)
MACRO_PHA = '''#v28 AP4 dot B (DNTD-63, L38): co "giai doan da co so lieu me" cho man 19 - bit 0 cua $3041 say kho, $3042 Maillard, $3043 phat trien, $3044 tong
$3041 = {Link2}1@W40074 + {Link2}1@W40075
IF $3041 > 0
	$3041 = 1
ENDIF
$3042 = {Link2}1@W40077 + {Link2}1@W40078
IF $3042 > 0
	$3042 = 1
ENDIF
$3043 = {Link2}1@W40080 + {Link2}1@W40081
IF $3043 > 0
	$3043 = 1
ENDIF
$3044 = {Link2}1@W40068 + {Link2}1@W40069
IF $3044 > 0
	$3044 = 1
ENDIF
'''


def bo_thanh_tieu_de(a, sid):
    """TB-01 (L38): tắt thanh tiêu đề hệ thống của Delta (IsUseTitleBar 1 -> 0). Bật thì runtime vẽ thanh xám có nút — / ✕ ở mép
    trên màn phụ và đẩy cả màn xuống ~40 px, che thanh dưới (soi ảnh màn 19 lượt 1). Màn phải có nút đóng riêng."""
    k = a.k
    k.flush()
    _a, _e, bnd, i, _j = W.screen_range(k.ini, sid)
    scr = k.ini[bnd[i][0]:bnd[i][1]]
    if W.getk(scr, 'IsUseTitleBar') != '1':
        raise K.LoiKit('màn %s không có IsUseTitleBar=1' % sid)
    k.ini = k.ini[:bnd[i][0]] + W.setk(scr, 'IsUseTitleBar', 0) + k.ini[bnd[i][1]:]


def nut_exit(a, sid, hop, goto, icon, en, vi):
    """Bản sao nút Exit 5:24 (goto, CloseScreen = 1) chỉ khác đích (VH-01 -> 2, VH-02 -> màn khác)."""
    k = a.k
    i = k.op('copy_element', sid='5', index=a.ix('5', '24'), to_screen=sid, x=hop[0], y=hop[1],
             props={'GoToScreenID': goto})['to']['index']
    P.o_dieu_huong(k, sid, i, hop, icon, en, vi)
    return i


def man_19(a):
    k, s = a.k, '19'
    G4.man_phu(a, s)
    bo_thanh_tieu_de(a, s)
    nut_exit(a, s, L['ve'], 2, 've-van-hanh', 'Operate', 'Vận hành')
    nut_exit(a, s, L['trang-sau'], 6, 'trang-truoc', 'Back', 'Trước')
    P.chu(k, s, (106, 8, 634, 78), 'Profiles · Batch vs. profile', 'Hồ sơ · So sánh mẻ với hồ sơ', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    dai_trang_thai(a, s)
    b = (8, 86, 718, 508)
    a.nen[s].append(P.the(k, s, b))
    cot = ((8, 262), (262, 414), (414, 566), (566, 718))
    for (x0, x1), en, vi in zip(cot, ('Phase', 'Profile', 'This batch', 'Batch / profile'), ('Giai đoạn', 'Hồ sơ', 'Mẻ này', 'Mẻ / hồ sơ')):
        P.chu(k, s, (x0 + (16 if x0 == 8 else 8), 92, x1 - 8, 124), en, vi, 'nhan-dam', 'ink-2', 'l' if x0 == 8 else 'c', mot_dong=True)
    a.nen[s].append(k.pid(s, P.net(k, s, (20, 128, 706, 129), 'line-card')))
    for j, (en, vi, sen, svi) in enumerate(PHA):
        y = 132 + 92 * j
        if j:
            a.nen[s].append(k.pid(s, P.net(k, s, (20, y, 706, y + 1), 'line-card')))
        P.chu(k, s, (24, y + 14, 258, y + 44), en, vi, 'nut', 'ink', 'l', mot_dong=True)
        P.chu(k, s, (24, y + 46, 258, y + 70), sen, svi, 'nhan', 'ink-2', 'l', mot_dong=True)
        for (x0, x1), mm, ss in ((cot[1], 3010 + 2 * j, 3011 + 2 * j), (cot[2], 3020 + 2 * j, 3021 + 2 * j)):
            xc = (x0 + x1) // 2
            so(a, s, a.itim(s, '5.1', ReadVar='$%d' % mm), (xc - 50, y + 24, xc - 6, y + 68), 'so-the', 'ink', 'r')
            P.chu(k, s, (xc - 6, y + 24, xc + 6, y + 68), ':', ':', 'so-the', 'ink', 'c', mot_dong=True)
            so(a, s, a.itim(s, '5.1', ReadVar='$%d' % ss), (xc + 6, y + 24, xc + 50, y + 68), 'so-the', 'ink', 'l')
        so(a, s, a.itim(s, '5.1', ReadVar='$%d' % (3030 + j)), (582, y + 24, 666, y + 68), 'so-the', 'ink', 'r')
        P.chu(k, s, (668, y + 24, 702, y + 68), '%', '%', 'so-the', 'ink', 'l', mot_dong=True)
        # DNTD-63: giai đoạn chưa có số liệu mẻ -> "--:--" / "--" (chữ tĩnh mặt trắng che ô số, chỉ hiện khi bit 0 = 0)
        for hop, t in (((cot[2][0] + 4, y + 20, cot[2][1] - 4, y + 72), '--:--'), ((cot[3][0] + 4, y + 20, cot[3][1] - 4, y + 72), '--')):
            i = P.chu(k, s, hop, t, t, 'so-the', 'ink-2', 'c', mot_dong=True, hien=(CO_PHA[j], 0), mat='card')
            k.ghi_vai(s, i, 'chua-toi')
    r = (732, 56, 1016, 290)
    a.nen[s].append(P.the(k, s, r))
    P.chu(k, s, (r[0] + 12, r[1] + 6, r[2] - 12, r[1] + 34), 'Reading the % column', 'Cách đọc cột %', 'nut', 'ink', 'l', mot_dong=True)
    for j, (en, vi) in enumerate((('100 % = same as profile', '100 % = bằng hồ sơ'), ('Over 100 % = longer', 'Trên 100 % = dài hơn hồ sơ'),
                                  ('Under 100 % = shorter', 'Dưới 100 % = ngắn hơn hồ sơ'), ('Phase not reached yet:', 'Giai đoạn chưa tới:'),
                                  ('--:-- and --', '--:-- và --'))):
        P.chu(k, s, (r[0] + 12, r[1] + 44 + 30 * j, r[2] - 12, r[1] + 70 + 30 * j), en, vi, 'nhan', 'ink', 'l', mot_dong=True)
    p = (732, 304, 1016, 508)
    a.nen[s].append(P.the(k, s, p))
    P.chu(k, s, (p[0] + 12, p[1] + 6, p[2] - 12, p[1] + 28), 'Profile compared', 'Hồ sơ đang so', 'nhan', 'ink-2', 'l', mot_dong=True)
    i = k.them_so(s, (p[0] + 12, p[1] + 30, p[0] + 40, p[1] + 58), LK + 'W40016', 'nut', 'ink', 'l', so_nguyen=2, so_le=0)
    P.chu(k, s, (p[0] + 40, p[1] + 30, p[0] + 56, p[1] + 58), '·', '·', 'nut', 'ink', 'c', mot_dong=True)
    t = k.op('copy_element', sid='6', index=a.ix('6', a.tim('6', '5.2', ReadVar='$M1000')), to_screen=s, x=p[0] + 56, y=p[1] + 30)['to']['index']
    so(a, s, t, (p[0] + 56, p[1] + 30, p[2] - 12, p[1] + 58), 'nut', 'ink', 'l')
    P.chu(k, s, (p[0] + 12, p[1] + 76, p[2] - 12, p[1] + 98), 'Current batch', 'Mẻ đang rang', 'nhan', 'ink-2', 'l', mot_dong=True)
    k.them_so(s, (p[0] + 12, p[1] + 100, p[0] + 56, p[1] + 140), LK + 'W40068', 'so-the', 'ink', 'r', so_nguyen=2, so_le=0)
    P.chu(k, s, (p[0] + 56, p[1] + 100, p[0] + 66, p[1] + 140), ':', ':', 'so-the', 'ink', 'c', mot_dong=True)
    k.them_so(s, (p[0] + 66, p[1] + 100, p[0] + 110, p[1] + 140), LK + 'W40069', 'so-the', 'ink', 'l', so_nguyen=2, so_le=0)
    P.chu(k, s, (p[0] + 12, p[1] + 150, p[2] - 12, p[1] + 196), 'Updated every second\r\nwhile this screen is open.',
          'Số liệu cập nhật mỗi giây\r\nkhi đang mở màn này.', 'nhan', 'ink-2', 'l')


def dot_b(d, a):
    for sid, dau, truoc, sau in TRANG_HS:
        man_ho_so(a, sid, dau, truoc, sau)
    man_19(a)
    n = G3.noi_cuoi_macro(a.k, 'ClockMacro', MACRO_PHA)
    a.viec.append('CMP-01: nối cuối macro đồng hồ %d dòng (cờ $3041…$3044)' % n)


MAN_DOT = {'B': ('6', '12', '13', '19')}


def xoa_trang_tri(a, man):
    k, n = a.k, 0
    for s in man:
        tt = sorted((p_ for (s_, p_), v in a.A['el'].items() if s_ == s and G._trang_tri_thuan(v)), key=int)
        for p_ in tt:
            k.op('delete_element', sid=s, index=a.ix(s, p_))
        n += len(tt)
        k.lop(s, a.nen[s])
    a.viec.append('xoá %d phần tử trang trí thuần của màn %s' % (n, ', '.join(man)))


def chuoi(dot):
    """Hàm them() cho ui_g3.dung: đợt A (ui_g4) rồi các đợt B… tới dot."""
    def them(d):
        G4.dot_a(d)
        man = [s for x in DOT[:DOT.index(dot) + 1] for s in MAN_DOT.get(x, ())]
        a = A4b(d, man)
        macro_dong_mp(a)
        if 'B' <= dot:
            dot_b(d, a)
        xoa_trang_tri(a, man)
        d.a4b = a
        d.viec += a.viec
    return them


def dung(dot='B'):
    os.makedirs(RA, exist_ok=True)
    ra_json = RA + '/dung_AP4%s.json' % dot
    o, h = G3.dung(out=out_cua(dot), them=chuoi(dot), ra_json=ra_json)
    print('  ra %s %s' % (os.path.basename(o), h))
    return o, h


def gac(dot='B', phat_hanh=False):
    man = ('2',) + G4.MAN_A + tuple(s for x in DOT[:DOT.index(dot) + 1] for s in MAN_DOT.get(x, ()))
    r = G.chay(K.SRC, out_cua(dot), goi='AP4', kieu=man, ra=RA + '/gac_AP4%s.json' % dot, phat_hanh=phat_hanh)
    print('BỘ GÁC (gói AP4, đợt %s): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép · %d nợ bàn giao' % (
        dot, len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep']), len(r['no_ban_giao'])))
    for v in r['vi_pham_chuc_nang'][:60]:
        print('  CN', str(v)[:260])
    for v in r['vi_pham_kieu'][:60]:
        print('  KIỂU', str(v)[:220])
    for v in r['no_ban_giao']:
        print('  NỢ', v)
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    dot = sys.argv[2] if len(sys.argv) > 2 else 'B'
    if lenh == 'dung':
        dung(dot)
        gac(dot)
    elif lenh == 'gac':
        gac(dot)
