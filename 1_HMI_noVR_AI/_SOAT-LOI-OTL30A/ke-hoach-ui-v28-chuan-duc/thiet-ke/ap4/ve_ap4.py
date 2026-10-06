# -*- coding: utf-8 -*-
"""AP4 bước 0 (lệnh L31, 05/10/2026) — THIẾT KẾ BỔ SUNG cho các màn chưa có bố cục duyệt ở G1. Dùng lại bộ vẽ + token + thành phần
của v28_layout.py (G1, đóng băng — chỉ import, KHÔNG sửa). Ra: thiet-ke/ap4/mockup/*.png + *.json (kiểm bằng kiem_mockup.kiem: K1–K12).
    python ve_ap4.py
Đợt A: màn 24, 25 (cài đặt dày 3×3), 9 (hệ thống), 30 (cân). Chữ: NGU-NGHIA mục 5 khi đã có; chữ mới đánh dấu MOI trong bảng chữ
(bao-cao/AP4_thiet-ke-bo-sung.md) để chủ máy duyệt."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import v28_layout as V  # noqa: E402

V.RA = os.path.join(HERE, 'mockup').replace('\\', '/')
L, CO, BO, CHU = V.L, V.CO, V.BO, V.CHU

# ---------------------------------------------------------------- lưới thẻ dày 3×3 (ĐỀ NGHỊ — ABW-04: ô nhập 56 px, STYLEGUIDE §2 cho phép)
COT = [8 + 341 * i for i in range(3)]                       # như màn 5 (G1): thẻ 326 px, khe 15
HANG = [86 + 142 * j for j in range(3)]                    # thẻ 132 px, khe 10 -> 86…502
W_THE, H_THE = 326, 132
GIENG = (12, 44, 128, 100)                                  # 116 × 56 trong thẻ


def the_day(v, i, nhan, gt, dai, ng, kieu='so', bat=None, khoa_me=False, dang_me=False, mo=None):
    """Thẻ thông số dày. kieu: 'so' giếng số · 'cong-tac' nút bật/tắt (chữ + chấm, không chỉ màu) · 'nut' nút mở chức năng (mo = chữ nút).
    khoa_me: thông số khoá B2 khi đang có mẻ; dang_me: vẽ trạng thái đang có mẻ (dòng lý do thay dòng quyền)."""
    vi = ng == 'vi'
    x, y = COT[i % 3], HANG[i // 3]
    V.the(v, (x, y, x + W_THE, y + H_THE))
    v.chu((x, y + 4, x + W_THE, y + 42), nhan, CO['nhan'], 'ink', 1, 'l', 'card', le=12, vai='nhan-o-nhap', buoc=18)
    g = (x + GIENG[0], y + GIENG[1], x + GIENG[2], y + GIENG[3])
    bi_khoa = khoa_me and dang_me
    if kieu == 'so':
        v.khoi(g, 'card' if bi_khoa else 'well', 'line-card' if bi_khoa else 'line-ctrl', BO['gieng'])
        v.chu(g, gt, CO['so-the'], 'ink', 1, 'c', 'card' if bi_khoa else 'well', vai='o-nhap', le=6)
        if not bi_khoa:
            v.cham(g, 'o-nhap.%d' % i, 'ABW-04')
        v.chu((x + 140, y + 46, x + W_THE, y + 66), 'Dải cho phép' if vi else 'Allowed range', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='dai')
        v.chu((x + 140, y + 70, x + W_THE, y + 94), dai, CO['nut'], 'ink', 1, 'l', 'card', le=0, vai='dai')
    elif kieu == 'cong-tac':
        v.khoi(g, 'card', 'line-ctrl' if not bi_khoa else 'line-card', BO['nut'], 1)
        v.cham_tron(g[0] + 22, (g[1] + g[3]) / 2, 8, bat, mau_rong='line-ctrl', day=2)
        v.chu((g[0] + 34, g[1], g[2], g[3]), ('Bật' if bat else 'Tắt') if vi else ('On' if bat else 'Off'), CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='nut')
        if not bi_khoa:
            v.cham(g, 'cong-tac.%d' % i, 'ABW-04')
        v.chu((x + 140, y + 46, x + W_THE, y + 94), dai, CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='dai', buoc=19)
    else:                                                   # nút mở chức năng, cả bề rộng thẻ
        g = (x + 12, y + 44, x + W_THE - 12, y + 100)
        V.nut(v, g, 'nut.%d' % i, ngoai_le='ABW-04')
        v.icon(mo[1], 24, 'muc', g[0] + 14, g[1] + 16)
        v.chu((g[0] + 46, g[1], g[2], g[3]), mo[0], CO['nut'], 'ink', 1, 'l', 'card', le=4, vai='nut')
    if bi_khoa:
        v.icon('khoa', 24, 'muc', x + 12, y + 103)
        v.chu((x + 40, y + 104, x + W_THE, y + 126), 'Khoá khi đang có mẻ' if vi else 'Locked while a batch runs', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='ly-do')
    elif kieu != 'nut':
        v.icon('khoa', 24, 'muc', x + 12, y + 103)
        v.chu((x + 40, y + 104, x + W_THE, y + 126), 'Cần quyền dịch vụ' if vi else 'Service access required', CO['nhan'], 'muted', 0, 'l', 'card', le=0, vai='ghi-chu')


def khung_man(v, ng, tieu_de, phai, dang_me=False):
    """Hàng tiêu đề (G1: Vận hành + tiêu đề 24 đậm) + nút bên phải (danh sách (hộp, icon, chữ, tên)) + dải trạng thái + thanh dưới."""
    V.dai_trang_thai(v, ng, False, 0)
    x1 = min(h[0] for h, _i, _c, _t in phai) - 14 if phai else 718
    V.hang_tieu_de(v, ng, tieu_de, x1)
    for h, ic, c, t in phai:
        V.nut_icon(v, h, ic, c, t)
    V.thanh_duoi(v, ng, 0, bat=(4,) if dang_me else ())


def man_24(ng):
    vi = ng == 'vi'
    v = V.Ve('A1_cai-dat-24_%s' % ng.upper(), 'Màn 24 — cài đặt dày 3×3: nạp, đốt khói, tách đá (%s)' % ng)
    t = CHU[ng]
    khung_man(v, ng, 'Cài đặt · Nạp, đốt khói, tách đá' if vi else 'Settings · Charge, afterburner, destoner',
              [(L['trang-truoc'], 'trang-truoc', t['truoc'], 'trang-truoc'), (L['trang-sau'], 'trang-sau', t['sau'], 'trang-sau')])
    TS = [('Dung sai nhiệt độ nạp (°C)', 'Charge temperature tolerance (°C)', '2', '1 … 10 °C'),
          ('Gas khi gia nhiệt chờ nạp (%)', 'Gas while heating to charge (%)', '45', '5 … 100 %'),
          ('Độ giảm nhiệt để bật lại gas (°C)', 'Gas restart temperature drop (°C)', '20', '10 … 100 °C'),
          ('Nhiệt độ bật đốt khói (°C)', 'Afterburner on temperature (°C)', '180', '100 … 500 °C'),
          ('Đốt khói chạy thêm sau khi xả (s)', 'Afterburner run-on after drop (s)', '60', '0 … 180 s'),
          ('Độ lệch bật làm nguội sớm (°C)', 'Early cooling offset (°C)', '0.2', '0.0 … 1.0 °C'),
          ('Thời gian chạy tách đá (s)', 'Destoner run time (s)', '120', '0 … 500 s'),
          ('Bật tách đá trước khi hết giờ (s)', 'Destoner lead time (s)', '5', '0 … 15 s'),
          ('Trần gas (%)', 'Maximum gas limit (%)', '100', '10 … 100 %')]
    for i, (nv, ne, gt, dai) in enumerate(TS):
        the_day(v, i, nv if vi else ne, gt, dai, ng)
    return v


def man_25(ng, dang_me=False):
    vi = ng == 'vi'
    v = V.Ve('A2_cai-dat-25_%s%s' % (ng.upper(), '_dang-co-me' if dang_me else ''),
             'Màn 25 — bộ điều khiển, Modbus, đầu đốt (%s%s)' % (ng, ', đang có mẻ: 5 ô khoá B2' if dang_me else ''))
    t = CHU[ng]
    khung_man(v, ng, 'Cài đặt · Điều khiển, Modbus, đầu đốt' if vi else 'Settings · Controller, Modbus, burner',
              [(L['trang-truoc'], 'trang-truoc', t['truoc'], 'trang-truoc'), (L['trang-sau'], 'trang-sau', t['sau'], 'trang-sau')], dang_me)
    TS = [('Thanh ghi đọc BT / ET', 'BT / ET read register', '4096', '0 … 65534', 'so', None, True),
          ('Giá trị đặt đồng hồ BT (°C)', 'BT controller setpoint (°C)', '250', '180 … 300 °C', 'so', None, False),
          ('Thanh ghi giá trị đặt BT', 'BT setpoint register', '4097', '0 … 65535', 'so', None, True),
          ('Địa chỉ Modbus của PC', 'PC Modbus slave ID', '1', '1 … 99', 'so', None, True),
          ('Tốc độ Modbus của PC (baud)', 'PC Modbus baud rate', '38400', '9600 … 57600', 'so', None, True),
          None,
          ('Tự tắt gas khi xả / dừng', 'Auto gas off at drop / stop', None, 'Tắt gas lúc xả và\nlúc dừng chương trình' if vi else 'Gas off at drop\nand at program stop',
           'cong-tac', True, True),
          ('Đầu đốt premix', 'Premix burner', None, 'Không chờ tín hiệu lửa;\ntrần gas tối đa 50 %' if vi else 'No flame signal wait;\ngas limit max. 50 %',
           'cong-tac', False, True),
          ('Điều áp hút (PID gió)', 'Vacuum pressure control', None, 'Gió chạy theo áp hút\nđặt (Pa)' if vi else 'Air follows the\nvacuum setpoint (Pa)', 'cong-tac', False, False)]
    for i, ts in enumerate(TS):
        if ts:
            nv, ne, gt, dai, kieu, bat, km = ts
            the_day(v, i, nv if vi else ne, gt, dai, ng, kieu, bat, km, dang_me)
    return v


def man_9(ng):
    vi = ng == 'vi'
    v = V.Ve('A3_he-thong-9_%s' % ng.upper(), 'Màn 9 — hệ thống: chức năng panel, xả khay, cảm biến áp, dò PID gió (%s)' % ng)
    khung_man(v, ng, 'Cài đặt · Hệ thống' if vi else 'Settings · System',
              [(L['lam-moi'], 'cai-dat', 'Thông số' if vi else 'Settings', 'thong-so'), (L['trang-truoc'], 'can', 'Cân' if vi else 'Scale', 'can'),
               (L['trang-sau'], 'khoa', 'Khoá' if vi else 'Lock', 'khoa-man')])
    MO = [('Tài khoản', 'Accounts', ('Quản lý tài khoản' if vi else 'Manage accounts', 'nguoi-dung')),
          ('Độ sáng màn hình', 'Screen brightness', ('Chỉnh độ sáng' if vi else 'Adjust', 'thong-tin')),
          ('Báo cáo panel', 'Panel report', ('Xem báo cáo' if vi else 'Open report', 'thong-tin')),
          ('Ngày và giờ', 'Date and time', ('Đặt ngày giờ' if vi else 'Set date and time', 'dong-ho')),
          ('Nhật ký rang', 'Roast log', ('Xem đồ thị mẻ cũ' if vi else 'View past batches', 'do-thi'))]
    for i, (nv, ne, mo) in enumerate(MO):
        the_day(v, i, nv if vi else ne, None, None, ng, 'nut', mo=mo)
    the_day(v, 5, 'Chế độ xả khay' if vi else 'Tray discharge mode', None,
            'Tự động xả khay\nsau làm nguội' if vi else 'Auto tray discharge\nafter cooling', ng, 'cong-tac', True)
    the_day(v, 6, 'Giới hạn dưới cảm biến áp (Pa)' if vi else 'Pressure sensor lower limit (Pa)', '-200', '-2000 … 2000 Pa', ng, khoa_me=True)
    the_day(v, 7, 'Giới hạn trên cảm biến áp (Pa)' if vi else 'Pressure sensor upper limit (Pa)', '200', '-2000 … 2000 Pa', ng, khoa_me=True)
    the_day(v, 8, 'Tự dò PID gió' if vi else 'Air PID auto-tuning', None, None, ng, 'nut', mo=('Bắt đầu dò' if vi else 'Start tuning', 'gio'))
    return v


def man_30(ng):
    vi = ng == 'vi'
    v = V.Ve('A4_can-30_%s' % ng.upper(), 'Màn 30 — cân và hút liệu (%s); 6 ô đầu firmware 3.13 KHÔNG đọc (PH-84)' % ng)
    t = CHU[ng]
    khung_man(v, ng, 'Cài đặt · Cân và hút liệu' if vi else 'Settings · Scale and loader',
              [((634, 8, 718, 78), 'cai-dat', 'Hệ thống' if vi else 'System', 'he-thong')])
    TS = [('Ngưỡng cân cao', 'Scale threshold high', '0'), ('Ngưỡng cân vừa', 'Scale threshold medium', '0'),
          ('Ngưỡng cân thấp', 'Scale threshold low', '0'), ('Dung sai cân cao', 'Scale tolerance high', '0'),
          ('Dung sai cân vừa', 'Scale tolerance medium', '0'), ('Dung sai cân thấp', 'Scale tolerance low', '0'),
          ('Còn lại tối thiểu để hút (kg)', 'Min. weight left to load (kg)', '2.0')]
    for i, (nv, ne, gt) in enumerate(TS):
        the_day(v, i, nv if vi else ne, gt, '0.0 … 99.9 kg' if i == 6 else '0 … 999', ng)
    return v


def main():
    ok = True
    for ng in ('vi', 'en'):
        for v in (man_24(ng), man_25(ng), man_9(ng), man_30(ng)):
            ok = v.luu() and ok
    ok = man_25('en', dang_me=True).luu() and ok
    sys.path.insert(0, os.path.dirname(HERE))
    import glob
    import kiem_mockup as KM
    # ĐỀ NGHỊ (chờ duyệt, chưa ghi vào kiem_mockup đóng băng): ô nhập / nút của màn cài đặt dày 116 × 56 — STYLEGUIDE §2 cho phép
    # ≥ 56 / 10 px ở màn cài đặt dày ô nhập, "mỗi chỗ một ABW"
    KM.ABW['ABW-04'] = 'man cai dat day 3x3 (24, 25, 9, 30): o nhap / nut 116 x 56 px (>= 56 px, STYLEGUIDE muc 2)'
    loi = 0
    for f in sorted(glob.glob(os.path.join(V.RA, '*.json'))):
        r = KM.kiem(f)
        loi += len(r['loi'])
        print('%-34s %s%s' % (os.path.basename(f), 'OK ' if not r['loi'] else 'LOI', ' ngoai le %s' % r['ngoai_le'] if r['ngoai_le'] else ''))
        for e in r['loi'][:8]:
            print('     ', e)
    print('KET QUA ve_ap4:', 'OK' if ok and not loi else 'CON LOI (%d)' % loi)


if __name__ == '__main__':
    main()
