# -*- coding: utf-8 -*-
"""AP4 bước 0 — THIẾT KẾ BỔ SUNG đợt B–E (lệnh L34, 06/10/2026: "Làm thiết kế B–E"). Cùng cách đợt A (ve_ap4.py): dùng lại bộ vẽ,
token, thành phần của v28_layout.py (G1, đóng băng — chỉ import) và lưới thẻ 3×3 của đợt A (ve_ap4.py — chỉ import).
Ra: thiet-ke/ap4/mockup/{B,C,D,E}*.png + .json, tờ ghép to_BE_VI.png / to_BE_EN.png; kiểm bằng kiem_mockup.kiem (K1–K12).
    python ve_ap4_be.py
Đợt B: màn 19 (so sánh mẻ) — 6/12/13 dùng mockup 04 (G1). Đợt C: màn 10 (nhật ký rang) — 23 dùng mockup 06 (G1).
Đợt D: hộp 11, 16, 17, 18, 20; màn 14 (làm nóng lồng), 15 (màn khoá) — hộp 8 dùng mockup 05 (G1). Đợt E: màn 1 (chức năng máy)
+ màn 30 nhận thêm $M14 (ĐNTĐ). Chữ mới chưa có trong NGU-NGHIA mục 5 ghi MỚI trong bảng chữ của báo cáo để chủ máy duyệt."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ve_ap4 as A  # noqa: E402  (đặt V.RA = thiet-ke/ap4/mockup)
V = A.V
L, CO, BO, CHU = V.L, V.CO, V.BO, V.CHU
COT, HANG, W_THE, H_THE, GIENG = A.COT, A.HANG, A.W_THE, A.H_THE, A.GIENG


# ---------------------------------------------------------------- khung chung
def khung(v, ng, tieu_de, phai, nav=0, bat=()):
    """Như A.khung_man nhưng chọn được mục điều hướng đang mở (màn 19 thuộc nhóm Hồ sơ)."""
    V.dai_trang_thai(v, ng, False, 0)
    x1 = min(h[0] for h, _i, _c, _t in phai) - 14 if phai else 718
    V.hang_tieu_de(v, ng, tieu_de, x1)
    for h, ic, c, t in phai:
        V.nut_icon(v, h, ic, c, t)
    V.thanh_duoi(v, ng, nav, bat)


def nut_lui(ng):
    return (L['trang-sau'], 'trang-truoc', CHU[ng]['truoc'], 'quay-lai')


def the_b(v, i, nhan, ng, kieu, gt=None, phai=None, cuoi=None, bat=None, mo=None, khoa=False, dang_me=False):
    """Thẻ 3×3 của đợt A, mở rộng cho màn 1:
    kieu 'so' giếng nhập · 'hien' ô chỉ hiển thị (nền thẻ, không chạm) · 'cong-tac' nút Bật/Tắt · 'nut' nút mở chức năng (mo = (chữ, icon)).
    phai: 'so' -> dải cho phép; 'cong-tac' -> câu hậu quả (\\n); 'hien' -> (nhãn đèn, đèn bật, chữ đèn).
    cuoi: (icon, chữ, màu) dòng dưới cùng; khoa=True -> dòng khoá B2 ("Khoá khi đang có mẻ") thay cho cuoi khi dang_me."""
    vi = ng == 'vi'
    x, y = COT[i % 3], HANG[i // 3]
    V.the(v, (x, y, x + W_THE, y + H_THE))
    v.chu((x, y + 4, x + W_THE, y + 42), nhan, CO['nhan'], 'ink', 1, 'l', 'card', le=12, vai='nhan-o-nhap', buoc=18)
    g = (x + GIENG[0], y + GIENG[1], x + GIENG[2], y + GIENG[3])
    bi_khoa = khoa and dang_me
    if kieu in ('so', 'hien'):
        nhap = kieu == 'so' and not bi_khoa
        v.khoi(g, 'well' if nhap else 'card', 'line-ctrl' if nhap else 'line-card', BO['gieng'])
        v.chu(g, gt, CO['so-the'], 'ink', 1, 'c', 'well' if nhap else 'card', vai='o-nhap' if nhap else 'gia-tri', le=6)
        if nhap:
            v.cham(g, 'o-nhap.%d' % i, 'ABW-04')
        if kieu == 'so':
            v.chu((x + 140, y + 46, x + W_THE, y + 66), 'Dải cho phép' if vi else 'Allowed range', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='dai')
            v.chu((x + 140, y + 70, x + W_THE, y + 94), phai, CO['nut'], 'ink', 1, 'l', 'card', le=0, vai='dai')
        else:
            nh, den, cd = phai
            v.chu((x + 140, y + 46, x + W_THE, y + 66), nh, CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='nhan')
            v.cham_tron(x + 149, y + 82, 7, den, mau_dac='state-warn', mau_rong='line-ctrl', day=2)
            v.chu((x + 160, y + 70, x + W_THE, y + 94), cd, CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='den')
    elif kieu == 'cong-tac':
        v.khoi(g, 'card', 'line-card' if bi_khoa else 'line-ctrl', BO['nut'], 1)
        v.cham_tron(g[0] + 22, (g[1] + g[3]) / 2, 8, bat, mau_rong='line-ctrl', day=2)
        v.chu((g[0] + 34, g[1], g[2], g[3]), ('Bật' if bat else 'Tắt') if vi else ('On' if bat else 'Off'), CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='nut')
        if not bi_khoa:
            v.cham(g, 'cong-tac.%d' % i, 'ABW-04')
        v.chu((x + 140, y + 46, x + W_THE, y + 94), phai, CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='hau-qua', buoc=19)
    else:
        g = (x + 12, y + 44, x + W_THE - 12, y + 100)
        V.nut(v, g, 'nut.%d' % i, ngoai_le='ABW-04')
        v.icon(mo[1], 24, 'muc', g[0] + 14, g[1] + 16)
        v.chu((g[0] + 46, g[1], g[2], g[3]), mo[0], CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='nut')
    if bi_khoa:
        cuoi = ('khoa', 'Khoá khi đang có mẻ' if vi else 'Locked while a batch runs', 'ink-2')
    if cuoi:
        ic, s, mau = cuoi
        if ic:
            v.icon(ic, 24, 'muc', x + 12, y + 103)
        v.chu((x + (40 if ic else 0), y + 104, x + W_THE, y + 126), s, CO['nhan'], mau, 0, 'l', 'card', le=0 if ic else 12, vai='ghi-chu')


def thanh_tien_trinh(v, hop, pt):
    """Thanh % (phần tử thanh 3.1 của Delta): giếng + phần đã chạy xanh (đang chạy bình thường, R-COL-01)."""
    v.khoi(hop, 'well', 'line-ctrl', 4)
    if pt > 0:
        v.khoi((hop[0] + 2, hop[1] + 2, hop[0] + 2 + (hop[2] - hop[0] - 4) * pt / 100.0, hop[3] - 2), 'state-run', None, 3)


def hop_xn(v, ng, icon, tieu_de, dong, trai, phai, nut_phai_dam=True):
    """Hộp xác nhận theo mockup 05 (G1): màn phụ nhỏ 420 × 240 ở L['hop'], không nền mờ, không che dải trạng thái.
    dong: [(chữ, đậm)] ; trai = None -> một nút giữa ; nút phải mặt đậm trung tính (D1: không dùng đỏ)."""
    v.lop = 1
    h = L['hop']
    # Ve.luu dán icon SAU CÙNG -> icon của màn nền nằm dưới hộp sẽ lòi lên trên hộp: bỏ chúng (soi ảnh D5 lượt 1)
    v.icons = [ic for ic in v.icons if not (ic[3] < h[2] and ic[3] + ic[1] > h[0] and ic[4] < h[3] and ic[4] + ic[1] > h[1])]
    v.khoi(h, 'card', 'ink', BO['the'], 2)
    v.khoi((h[0], h[1], h[2], h[1] + 50), 'header', None, BO['the'])
    v.khoi((h[0], h[1] + 30, h[2], h[1] + 50), 'header', None, 0)
    v.icon(icon, 28, 'trang', h[0] + 14, h[1] + 11)
    v.chu((h[0] + 50, h[1], h[2], h[1] + 50), tieu_de, CO['nut'], 'on-header', 1, 'l', 'header', le=0, vai='tieu-de-hop')
    for j, (s, dam) in enumerate(dong):
        yy = h[1] + 60 + 26 * j
        v.chu((h[0], yy, h[2], yy + 24), s, CO['nut'] if dam else CO['nhan'], 'ink', dam, 'l', 'card', le=20, vai='hop' if dam else 'hau-qua')
    if trai:
        a_, b_ = L['hop.huy'], L['hop.dong-y']
        V.nut(v, a_, 'hop.huy')
        v.chu(a_, trai, CO['nut'], 'ink', 1, 'c', 'card', vai='nut')
    else:
        b_ = ((h[0] + h[2]) / 2 - 80, L['hop.dong-y'][1], (h[0] + h[2]) / 2 + 80, L['hop.dong-y'][3])
    if nut_phai_dam:
        V.nut(v, b_, 'hop.dong-y', 'header', 'header')
        v.chu(b_, phai, CO['nut'], 'on-header', 1, 'c', 'header', vai='nut')
    else:
        V.nut(v, b_, 'hop.dong-y', 'card', 'ink', 2)
        v.chu(b_, phai, CO['nut'], 'ink', 1, 'c', 'card', vai='nut')
    return h


# ================================================================ ĐỢT B — màn 19 so sánh mẻ với hồ sơ
PHA = [('Sấy khô', 'Drying', 'Nạp → DE', 'Charge → DE', '04:41', '04:35', '98'),
       ('Maillard', 'Maillard', 'DE → FCs', 'DE → FCs', '04:22', '04:30', '103'),
       ('Phát triển', 'Development', 'FCs → Xả', 'FCs → Drop', '01:45', '01:20', '76'),
       ('Tổng thời gian rang', 'Total roast time', 'Nạp → Xả', 'Charge → Drop', '10:48', '10:25', '96')]


def man_19(ng):
    vi = ng == 'vi'
    v = V.Ve('B1_so-sanh-19_%s' % ng.upper(), 'Màn 19 — so sánh thời lượng từng giai đoạn của mẻ đang rang với hồ sơ (%s)' % ng)
    khung(v, ng, 'Hồ sơ · So sánh mẻ với hồ sơ' if vi else 'Profiles · Batch vs. profile', [nut_lui(ng)], nav=1)
    b = (8, 86, 718, 508)
    V.the(v, b)
    cot = [(8, 262), (262, 414), (414, 566), (566, 718)]
    for (a, c), s in zip(cot, ('Giai đoạn', 'Hồ sơ', 'Mẻ này', 'Mẻ / hồ sơ') if vi else ('Phase', 'Profile', 'This batch', 'Batch / profile')):
        v.chu((a, 92, c, 124), s, CO['nhan'], 'ink-2', 1, 'l' if a == 8 else 'c', 'card', le=16 if a == 8 else 8, vai='cot')
    v.net([(20, 128), (706, 128)], 'line-card', 1)
    for j, (nv, ne, sv, se, hs, me, pt) in enumerate(PHA):
        y = 132 + 92 * j
        if j:
            v.net([(20, y), (706, y)], 'line-card', 1)
        tong = j == 3
        v.chu((8, y + 14, 262, y + 44), nv if vi else ne, CO['nut'], 'ink', 1, 'l', 'card', le=16, vai='pha')
        v.chu((8, y + 46, 262, y + 70), sv if vi else se, CO['nhan'], 'ink-2', 0, 'l', 'card', le=16, vai='pha')
        for (a, c), s in zip(cot[1:], (hs, me, pt + ' %')):
            v.chu((a, y + 20, c, y + 70), s, CO['so-the'], 'ink', 1, 'c', 'card', le=8, vai='gia-tri')
    r = (732, 56, 1016, 290)
    V.the(v, r)
    v.chu((r[0], r[1] + 6, r[2], r[1] + 34), 'Cách đọc cột %' if vi else 'Reading the % column', CO['nut'], 'ink', 1, 'l', 'card', le=12, vai='tieu-de-the')
    for j, s in enumerate(('100 % = bằng hồ sơ', 'Trên 100 % = dài hơn hồ sơ', 'Dưới 100 % = ngắn hơn hồ sơ', 'Giai đoạn chưa tới:', '00:00 và 0 %') if vi else
                          ('100 % = same as profile', 'Over 100 % = longer', 'Under 100 % = shorter', 'Phase not reached yet:', '00:00 and 0 %')):
        v.chu((r[0], r[1] + 44 + 30 * j, r[2], r[1] + 70 + 30 * j), s, CO['nhan'], 'ink', 0, 'l', 'card', le=12, vai='giai-thich')
    p = (732, 304, 1016, 508)
    V.the(v, p)
    v.chu((p[0], p[1] + 6, p[2], p[1] + 28), 'Hồ sơ đang so' if vi else 'Profile compared', CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='nhan')
    v.chu((p[0], p[1] + 30, p[2], p[1] + 58), '05 · HOUSE-BLEND', CO['nut'], 'ink', 1, 'l', 'card', le=12, vai='ten')
    v.chu((p[0], p[1] + 76, p[2], p[1] + 98), 'Mẻ đang rang' if vi else 'Current batch', CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='nhan')
    v.chu((p[0], p[1] + 100, p[2], p[1] + 140), '10:25', CO['so-the'], 'ink', 1, 'l', 'card', le=12, vai='gia-tri')
    v.chu((p[0], p[1] + 150, p[2], p[1] + 196), 'Số liệu cập nhật mỗi giây\nkhi đang mở màn này.' if vi else 'Updated every second\nwhile this screen is open.',
          CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='giai-thich', buoc=21)
    return v


# ================================================================ ĐỢT C — màn 10 nhật ký rang (phần tử lịch sử 9.2 của Delta)
def man_10(ng):
    vi = ng == 'vi'
    v = V.Ve('C1_nhat-ky-10_%s' % ng.upper(), 'Màn 10 — nhật ký rang: đồ thị lịch sử BT, ET, gas theo giờ (phần tử 9.2 tự vẽ trục) (%s)' % ng)
    khung(v, ng, 'Cài đặt · Nhật ký rang' if vi else 'Settings · Roast log', [nut_lui(ng)])
    hop = (8, 86, 1016, 508)
    V.the(v, hop)
    x0, y0, x1, y1 = 54, 126, 968, 476
    X = lambda t: x0 + (x1 - x0) * t / 2400.0                 # 40 phút giờ máy
    Y = lambda c: y1 - (y1 - y0) * c / 300.0
    Y2 = lambda p: y1 - (y1 - y0) * p / 100.0
    for c in range(0, 301, 50):
        v.net([(x0, Y(c)), (x1, Y(c))], V.LUOI_NHAT, 1)
        v.chu((hop[0] + 2, Y(c) - 8, x0 - 4, Y(c) + 8), '%d' % c, CO['truc'], 'ink-2', 0, 'r', 'card', le=0, vai='truc')
    for p in range(0, 101, 25):
        v.chu((x1 + 4, Y2(p) - 8, hop[2] - 2, Y2(p) + 8), '%d' % p, CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='truc')
    for m in range(0, 41, 5):
        v.net([(X(m * 60), y0), (X(m * 60), y1)], V.LUOI_NHAT, 1)
        v.chu((X(m * 60) - 24, y1 + 4, X(m * 60) + 24, y1 + 20), '08:%02d' % (10 + m), CO['truc'], 'ink-2', 0, 'c', 'card', le=0, vai='truc')
    v.chu((hop[0] + 8, Y(175) - 8, x0 - 4, Y(175) + 8), '°C', CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='don-vi-truc')
    v.chu((x1 + 4, Y2(62.5) - 8, hop[2] - 2, Y2(62.5) + 8), '%', CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='don-vi-truc')
    v.khoi((x0, y0, x1 + 1, y1 + 1), None, 'line-ctrl', 0, 1)

    def me(t, t0):                                            # một mẻ bắt đầu ở t0 (giây giờ máy), 690 s rang + làm nguội
        s = t - t0
        if s < 0:
            return 200.0, 230.0, 30
        if s <= 690:
            return V._bt(s * 900 / 690.0), V._et(s * 900 / 690.0), V._gas(s * 900 / 690.0)
        k = math.exp(-(s - 690) / 120.0)
        return 200 + (V._bt(900) - 200) * k, 230 + (V._et(900) - 230) * k, 30
    ts = list(range(0, 2401, 10))
    du = [me(t, 300) if t < 1500 else me(t, 1560) for t in ts]
    v.net([(X(t), Y2(d[2])) for t, d in zip(ts, du)], 'ch-gas', 1.5)
    v.net([(X(t), Y(d[1])) for t, d in zip(ts, du)], 'ch-et', 3)
    v.net([(X(t), Y(d[0])) for t, d in zip(ts, du)], 'ch-bt', 3)
    gx, gy = x0, hop[1] + 10
    for ten, mau, day in (('BT', 'ch-bt', 3), ('ET', 'ch-et', 3), ('Gas %', 'ch-gas', 1.5)):
        v.net([(gx, gy + 9), (gx + 22, gy + 9)], mau, day)
        w = v.chu((gx + 26, gy, gx + 100, gy + 18), ten, CO['nhan'], 'ink', 0, 'l', 'card', le=0, vai='chu-giai')
        gx += 26 + w + 16
    v.chu((560, hop[1] + 8, hop[2], hop[1] + 30), 'Trục ngang: giờ của panel' if vi else 'Time axis: panel clock',
          CO['nhan'], 'ink-2', 0, 'r', 'card', le=12, vai='ghi-chu')
    return v


# ================================================================ ĐỢT D — hộp xác nhận / thông báo, màn 14, màn 15
def hop_11(ng):
    v = V.man_ho_so('D1_hop-xoa-toan-bo-11_VI', 'vi', 'Hộp 11 — xoá toàn bộ hồ sơ (mẫu hộp 05, G1) trên màn hồ sơ')
    hop_xn(v, ng, 'canh-bao', 'Xoá toàn bộ hồ sơ?', [('Cả 30 hồ sơ và tên hồ sơ sẽ bị xoá.', 0), ('Không khôi phục được.', 0)], 'Huỷ', 'Xoá toàn bộ')
    return v


def nen_van_hanh(ten, ng, tu_dong, mo_ta):
    v = V.van_hanh(ten, ng, tu_dong, 312 if not tu_dong else 4, mo_ta)
    return v


def hop_16(ng):
    vi = ng == 'vi'
    v = nen_van_hanh('D2_hop-ghi-de-16_%s' % ng.upper(), ng, False, 'Hộp 16 — rang thường, đã chọn hồ sơ, bấm Bắt đầu mẻ: ghi đè hồ sơ? (%s; nền chỉ minh hoạ)' % ng)
    hop_xn(v, ng, 'canh-bao', 'Ghi đè hồ sơ 05?' if vi else 'Overwrite profile 05?',
           [('HOUSE-BLEND', 1), ('Mẻ rang thường sẽ ghi vào hồ sơ này.' if vi else 'This manual batch is saved here.', 0),
            ('Bấm Ghi đè: mẻ bắt đầu ngay.' if vi else 'Overwrite starts the batch now.', 0)],
           'Huỷ' if vi else 'Cancel', 'Ghi đè' if vi else 'Overwrite')
    return v


def hop_17_18(ng, tu_dong):
    vi = ng == 'vi'
    ten = 'D3_hop-da-chuyen-tu-dong-17' if tu_dong else 'D4_hop-da-chuyen-rang-thuong-18'
    v = nen_van_hanh('%s_%s' % (ten, ng.upper()), ng, tu_dong, 'Hộp %s — báo đã đổi chế độ rang, một nút Đã hiểu (%s)' % ('17' if tu_dong else '18', ng))
    t = CHU[ng]
    if tu_dong:
        dong = [('Mẻ sau chạy theo hồ sơ đang chọn.' if vi else 'Next batch follows the selected profile.', 0),
                ('Gas do máy điều khiển.' if vi else 'Gas is controlled by the roaster.', 0)]
    else:
        dong = [('Thợ điều khiển gas, gió, trống.' if vi else 'You control gas, air and drum.', 0),
                ('Mẻ được ghi lại để làm hồ sơ.' if vi else 'The batch is recorded as a profile.', 0)]
    hop_xn(v, ng, 'thong-tin', ('Đã chuyển sang %s' if vi else 'Switched to %s') % (t['tu-dong'] if tu_dong else t['thuong']), dong,
           None, 'Đã hiểu' if vi else 'OK')
    return v


def hop_20(ng):
    vi = ng == 'vi'
    v = A.man_9(ng)
    v.ten = 'D5_hop-do-pid-gio-20_%s' % ng.upper()
    v.mo_ta = 'Hộp 20 — đang dò PID gió: thanh tiến trình W40125, nút Dừng dò (W40150 + macro ghi W40032 = 0) (%s)' % ng
    h = hop_xn(v, ng, 'gio', 'Đang dò PID gió' if vi else 'Air PID tuning running',
               [('Gió quét tự động để tìm thông số.' if vi else 'Air is swept to find the parameters.', 0)], None,
               'Dừng dò' if vi else 'Stop tuning', nut_phai_dam=False)
    v.chu((h[0], h[1] + 92, h[0] + 120, h[1] + 116), 'Tiến trình' if vi else 'Progress', CO['nhan'], 'ink-2', 0, 'l', 'card', le=20, vai='nhan')
    thanh_tien_trinh(v, (h[0] + 20, h[1] + 120, h[2] - 90, h[1] + 144), 45)
    v.chu((h[2] - 84, h[1] + 116, h[2], h[1] + 148), '45 %', CO['nut'], 'ink', 1, 'l', 'card', le=8, vai='gia-tri')
    return v


def buoc_chinh(v, x, y, nhan, gt, dv, dai, ten, khoa, ng):
    """Thẻ có nút −/+ (giữ phần tử 1.8/1.9 của v26): − 70 · giếng 116 · + 70, khe 14 (R-NAV-04)."""
    vi = ng == 'vi'
    V.the(v, (x, y, x + 326, y + 194))
    v.chu((x, y + 4, x + 326, y + 34), nhan, CO['nhan'], 'ink', 1, 'l', 'card', le=12, vai='nhan-o-nhap')
    tru, o, cong = (x + 21, y + 44, x + 91, y + 114), (x + 105, y + 44, x + 221, y + 114), (x + 235, y + 44, x + 305, y + 114)
    for k, h in (('tru', tru), ('cong', cong)):
        V.nut(v, h, '%s.%s' % (ten, k), 'card', 'line-card' if khoa else 'line-ctrl')
        if not khoa:
            v.icon(k, 28, 'muc', h[0] + 21, h[1] + 21)
    v.khoi(o, 'card' if khoa else 'well', 'line-card' if khoa else 'line-ctrl', BO['gieng'])
    if not khoa:
        v.cham(o, ten + '.o-nhap')
    wc = V.rong(gt, CO['so-the'], 1)
    xx = (o[0] + o[2]) / 2 - (wc + 4 + V.rong(dv, CO['nhan'])) / 2
    v.chu((xx, o[1] + 16, xx + wc + 2, o[1] + 54), gt, CO['so-the'], 'ink', 1, 'l', 'card' if khoa else 'well', le=0, vai='so-cai')
    v.chu((xx + wc + 4, o[1] + 26, o[2], o[1] + 52), dv, CO['nhan'], 'ink-2', 0, 'l', 'card' if khoa else 'well', le=0, vai='don-vi')
    v.chu((x, y + 122, x + 326, y + 146), ('Dải cho phép ' if vi else 'Allowed range ') + dai, CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='dai')
    if khoa:                                                  # chỉ hiện khi B2 = 1 (như ĐNTĐ-40 đợt A)
        v.icon('khoa', 24, 'muc', x + 12, y + 157)
        v.chu((x + 40, y + 158, x + 326, y + 180), 'Khoá khi đang có mẻ' if vi else 'Locked while a batch runs', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='ly-do')


def man_14(ng, dang_chay=True):
    vi = ng == 'vi'
    v = V.Ve('D6_lam-nong-long-14_%s' % ng.upper(), 'Màn 14 — làm nóng lồng: BT, đích, tiến trình W40125, đặt nhiệt $M52 / thời gian $M51, nút W40040 (%s)' % ng)
    khung(v, ng, 'Cài đặt · Làm nóng lồng' if vi else 'Settings · Preheat', [nut_lui(ng)])
    b = (8, 86, 334, 508)                                     # cột trái: số đo + tiến trình
    V.the(v, b)
    v.chu((b[0], b[1] + 6, b[2], b[1] + 28), 'BT °C', CO['nhan'], 'ink-2', 1, 'l', 'card', le=12, vai='pv-nhan')
    v.chu((b[0], b[1] + 30, b[2], b[1] + 84), '168.4', CO['pv'], 'ch-bt', 1, 'l', 'card', le=12, hep=0, vai='pv')
    v.chu((b[0], b[1] + 92, b[2], b[1] + 118), ('Đích %s °C' if vi else 'Target %s °C') % '200', CO['nut'], 'ink', 1, 'l', 'card', le=12, vai='gia-tri')
    v.net([(b[0] + 12, b[1] + 132), (b[2] - 12, b[1] + 132)], 'line-card', 1)
    v.chu((b[0], b[1] + 142, b[2], b[1] + 164), 'Tiến trình' if vi else 'Progress', CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='nhan')
    thanh_tien_trinh(v, (b[0] + 12, b[1] + 172, b[2] - 84, b[1] + 196), 45)
    v.chu((b[2] - 78, b[1] + 168, b[2], b[1] + 200), '45 %', CO['nut'], 'ink', 1, 'l', 'card', le=8, vai='gia-tri')
    v.cham_tron(b[0] + 22, b[1] + 230, 7, dang_chay)
    v.chu((b[0] + 30, b[1] + 218, b[2], b[1] + 242), ('Đang làm nóng' if dang_chay else 'Đã dừng') if vi else ('Preheating' if dang_chay else 'Stopped'),
          CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='trang-thai')
    v.net([(b[0] + 12, b[1] + 258), (b[2] - 12, b[1] + 258)], 'line-card', 1)
    v.chu((b[0], b[1] + 266, b[2], b[1] + 288), 'Lưu ý' if vi else 'Note', CO['nhan'], 'ink-2', 1, 'l', 'card', le=12, vai='nhan')
    v.chu((b[0], b[1] + 292, b[2], b[1] + 410),
          'Bấm Bắt đầu mẻ thì làm nóng\ndừng, gas giữ nguyên.\nKhông chạy khi đang dò\nPID gió.' if vi else
          'Start batch stops preheat;\ngas stays as it is.\nDoes not run while air\nPID tuning is active.', CO['nhan'], 'ink', 0, 'l', 'card', le=12, vai='giai-thich', buoc=24)
    buoc_chinh(v, COT[1], 86, 'Nhiệt độ đích (°C)' if vi else 'Target temperature (°C)', '200', '°C', '150 … 230 °C', 'nhiet-dich', False, ng)
    buoc_chinh(v, COT[1], 294, 'Thời gian làm nóng (phút)' if vi else 'Preheat time (min)', '20', 'phút' if vi else 'min', '2 … 60 ' + ('phút' if vi else 'min'), 'thoi-gian', False, ng)
    s = (COT[2], 86, COT[2] + 326, 280)
    V.the(v, s)
    v.chu((s[0], s[1] + 4, s[2], s[1] + 34), 'Làm nóng lồng' if vi else 'Preheat', CO['nhan'], 'ink', 1, 'l', 'card', le=12, vai='nhan')
    n = (s[0] + 12, s[1] + 44, s[2] - 12, s[1] + 114)
    V.nut(v, n, 'lam-nong.bat-tat', 'card', 'ink', 2)
    v.chu(n, ('Dừng làm nóng' if dang_chay else 'Bắt đầu làm nóng') if vi else ('Stop preheat' if dang_chay else 'Start preheat'), CO['nut'], 'ink', 1, 'c', 'card', vai='nut')
    v.chu((s[0], s[1] + 124, s[2], s[1] + 186), 'Gas và gió do máy điều khiển;\ntrống theo thợ.' if vi else 'Gas and air are controlled\nby the roaster; drum by you.',
          CO['nhan'], 'ink-2', 0, 'l', 'card', le=12, vai='hau-qua', buoc=22)
    return v


def man_15(ng):
    vi = ng == 'vi'
    v = V.Ve('D7_man-khoa-15_%s' % ng.upper(), 'Màn 15 — màn khoá: không thanh điều hướng, chạm để đăng nhập (cấp 1) rồi về màn vận hành (%s)' % ng)
    v.chu((8, 8, 600, 44), 'OTL-30A', CO['tieu-de'], 'ink', 1, 'l', 'page', le=0, vai='tieu-de')
    v.chu((8, 44, 600, 66), 'Máy rang cà phê' if vi else 'Coffee roaster', CO['nhan'], 'ink-2', 0, 'l', 'page', le=0, vai='nhan')
    c = (262, 110, 762, 470)
    V.the(v, c)
    v.icon('khoa', 40, 'muc', 492, 136)
    v.chu((c[0], 190, c[2], 226), 'Màn hình đang khoá' if vi else 'Screen locked', CO['tieu-de'], 'ink', 1, 'c', 'card', vai='tieu-de')
    v.chu((c[0], 232, c[2], 256), 'Đăng nhập để vận hành máy.' if vi else 'Log in to operate the roaster.', CO['nhan'], 'ink-2', 0, 'c', 'card', vai='giai-thich')
    n = (387, 290, 637, 360)
    V.nut(v, n, 'dang-nhap', 'header', 'header')
    v.icon('nguoi-dung', 28, 'trang', n[0] + 20, n[1] + 21)
    v.chu((n[0] + 52, n[1], n[2], n[3]), 'Chạm để đăng nhập' if vi else 'Touch to log in', CO['nut'], 'on-header', 1, 'l', 'header', le=8, vai='nut')
    v.chu((c[0], 380, c[2], 404), 'Đăng nhập xong: về màn vận hành.' if vi else 'After login: operation screen.', CO['nhan'], 'ink-2', 0, 'c', 'card', vai='giai-thich')
    d = (8, 522, 320, 592)
    V.the(v, d)
    v.icon('dong-ho', 28, 'muc', d[0] + 12, d[1] + 21)
    v.chu((d[0] + 48, d[1] + 6, d[2], d[1] + 36), '07:45:12', CO['nut'], 'ink', 1, 'l', 'card', le=0, vai='gia-tri')
    v.chu((d[0] + 48, d[1] + 38, d[2], d[1] + 62), '06/10/2026', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='gia-tri')
    return v


# ================================================================ ĐỢT E — màn 1 chức năng máy (+ màn 30 nhận $M14)
def man_1(ng, dang_me=False):
    vi = ng == 'vi'
    v = V.Ve('E1_chuc-nang-may-1_%s%s' % (ng.upper(), '_dang-co-me' if dang_me else ''),
             'Màn 1 — chức năng máy: làm nóng, PC, làm nguội, cân và hút liệu, 3 cơ cấu không có ở dock (%s%s)' % (ng, ', đang có mẻ' if dang_me else ''))
    khung(v, ng, 'Cài đặt · Chức năng máy' if vi else 'Settings · Machine functions',
          [((614, 8, 718, 78), 'cai-dat', 'Thông số' if vi else 'Parameters', 'thong-so')], bat=(4,) if dang_me else ())
    the_b(v, 0, 'Làm nóng lồng' if vi else 'Preheat', ng, 'nut', mo=('Mở làm nóng lồng' if vi else 'Open preheat', 'lua'))
    the_b(v, 1, 'Điều khiển từ PC' if vi else 'PC control', ng, 'cong-tac', bat=False, khoa=True, dang_me=dang_me,
          phai='PC/app cầm gas, gió,\ntrống khi không tự động' if vi else 'PC/app drives gas, air,\ndrum when not on auto')
    the_b(v, 2, 'Làm nguội sau xả (s)' if vi else 'Cooling after drop (s)', ng, 'so', '240', '0 … 900 s',
          cuoi=(None, '0 = không tự làm nguội' if vi else '0 = no automatic cooling', 'ink-2'))
    # L35/L36/L37: cân W40084 ×100 -> 2 số lẻ; đèn cân so LOADER_MIN_NETW = 24 kg (Config.h:274-275); $M32 0.0 … 30.0 kg
    the_b(v, 3, 'Khối lượng trên cân (kg)' if vi else 'Weight on scale (kg)', ng, 'hien', '28.60',
          ('Hút tự động' if vi else 'Auto loading', False, 'Đủ (≥ 24 kg)' if vi else 'OK (≥ 24 kg)'))
    the_b(v, 4, 'Khối lượng hút mỗi mẻ (kg)' if vi else 'Load per batch (kg)', ng, 'so', '20.0', '0.0 … 30.0 kg',
          cuoi=(None, 'Không vượt số trên cân' if vi else 'Capped at the scale reading', 'ink-2'))
    the_b(v, 5, 'Hút liệu tự động' if vi else 'Auto loader', ng, 'cong-tac', bat=True,
          phai='Rang tự động từ 2 mẻ:\nhút sau DE' if vi else 'Auto roast, 2+ batches:\nloads after DE',
          cuoi=(None, 'Cân < 24 kg thì dừng chuỗi mẻ' if vi else 'Under 24 kg the series stops', 'ink-2'))
    the_b(v, 6, 'Hút liệu' if vi else 'Loader', ng, 'cong-tac', bat=False,
          phai='Tự tắt khi đủ khối\nlượng hoặc hết giờ' if vi else 'Stops at target\nweight or time')
    the_b(v, 7, 'Tách đá' if vi else 'Destoner', ng, 'cong-tac', bat=False,
          phai='Tự chạy trong chuỗi\nlàm nguội' if vi else 'Runs by itself in\nthe cooling sequence')
    the_b(v, 8, 'Trống + quạt hút' if vi else 'Drum + exhaust fan', ng, 'cong-tac', bat=True,
          phai='Tự bật lại khi BT\nhoặc ET trên 80 °C' if vi else 'Turns back on when\nBT or ET is over 80 °C')
    return v


def man_30b(ng):
    vi = ng == 'vi'
    v = V.Ve('E2_can-30-them-M14_%s' % ng.upper(), 'Màn 30 (đợt A) nhận thêm $M14 thời gian thổi cấp liệu từ màn 1 (%s)' % ng)
    A.khung_man(v, ng, 'Cài đặt · Cân và hút liệu' if vi else 'Settings · Scale and loader',
                [((634, 8, 718, 78), 'cai-dat', 'Hệ thống' if vi else 'System', 'he-thong')])
    A.the_day(v, 0, 'Còn lại tối thiểu để hút (kg)' if vi else 'Min. weight left to load (kg)', '2.0', '0.0 … 99.9 kg', ng)
    A.the_day(v, 1, 'Thời gian thổi cấp liệu (s)' if vi else 'Feeder blow time (s)', '60', '0 … 300 s', ng)
    return v


# ================================================================ tờ ghép + kiểm
def to_ghep(ds, ra):
    w, h, cot = 512, 300, 2
    hang = (len(ds) + cot - 1) // cot
    im = Image.new('RGB', (cot * w + (cot + 1) * 12, hang * (h + 34) + 12), '#FFFFFF')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 16)
    for k, ten in enumerate(ds):
        x, y = 12 + (k % cot) * (w + 12), 12 + (k // cot) * (h + 34)
        im.paste(Image.open(os.path.join(V.RA, ten + '.png')).resize((w, h), Image.LANCZOS), (x, y + 24))
        d.text((x, y + 2), ten, font=f, fill='#1B1F24')
    im.save(os.path.join(V.RA, ra))


def main():
    ok, ten = True, {'vi': [], 'en': []}
    for ng in ('vi', 'en'):
        for v in (man_19(ng), man_10(ng), hop_16(ng), hop_17_18(ng, True), hop_17_18(ng, False), hop_20(ng), man_14(ng), man_15(ng),
                  man_1(ng), man_30b(ng)):
            ok = v.luu() and ok
            ten[ng].append(v.ten)
    for v in (hop_11('vi'), man_1('en', dang_me=True)):
        ok = v.luu() and ok
        ten['vi' if v.ten.endswith('_VI') else 'en'].append(v.ten)
    v = V.man_ho_so('_kiem_hop11_en', 'vi', '')           # chữ EN của hộp 11 phải vừa hộp (không lưu ảnh)
    hop_xn(v, 'en', 'canh-bao', 'Delete all profiles?', [('All 30 profiles and their names are deleted.', 0), ('This cannot be undone.', 0)], 'Cancel', 'Delete all')
    print('%s %s (kiểm chữ, không lưu ảnh)%s' % ('LOI' if v.loi else 'OK ', v.ten, ''.join('\n     ' + e for e in v.loi)))
    ok = ok and not v.loi
    to_ghep(ten['vi'], 'to_BE_VI.png')
    to_ghep(ten['en'], 'to_BE_EN.png')
    sys.path.insert(0, os.path.dirname(HERE))
    import kiem_mockup as KM
    KM.ABW['ABW-04'] = 'man cai dat day 3x3 (24, 25, 9, 30, 1): o nhap / nut 116 x 56 px (>= 56 px, STYLEGUIDE muc 2)'
    loi = 0
    for n in ten['vi'] + ten['en']:
        r = KM.kiem(os.path.join(V.RA, n + '.json'))
        loi += len(r['loi'])
        print('%-44s %s%s' % (n, 'OK ' if not r['loi'] else 'LOI', ' ngoai le %s' % r['ngoai_le'] if r['ngoai_le'] else ''))
        for e in r['loi'][:10]:
            print('     ', e)
    print('KET QUA ve_ap4_be:', 'OK' if ok and not loi else 'CON LOI (%d)' % loi)
    sys.exit(0 if ok and not loi else 1)


if __name__ == '__main__':
    main()
