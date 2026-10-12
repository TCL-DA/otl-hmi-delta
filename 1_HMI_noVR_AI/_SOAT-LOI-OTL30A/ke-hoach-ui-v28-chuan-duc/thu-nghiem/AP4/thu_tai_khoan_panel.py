# -*- coding: utf-8 -*-
"""10/10/2026 — kiểm TOÀN BỘ tài khoản PIN trên PANEL THẬT (bàn thử, board không tải), chủ máy: "test 100% tính năng account đi
xem thử có lỗi gì ko". Bản thử LO (bảng TCP rộng: đọc $0..$1023; $650 = W40002 relay gas, $651 = W40001 START).
Khác bài mô phỏng thu_tai_khoan_emu.py: MỌI thao tác là chạm thật qua VNC (gõ PIN trên bàn phím số, ô Đổi PIN + Lưu, ô Mã OTL + OK,
bảng người dùng, Đăng xuất) — không ghi thẳng ô $; cờ đọc qua Modbus TCP. Khoá 5 lần sai chờ đủ 300 s THẬT. Không tắt / bật nguồn
(bài mất điện chạy trên máy mô phỏng). Cuối bài TRẢ LẠI bảng mặc định (2026 / 1111 / 2222) và để sẵn chủ xưởng đăng nhập.
    python thu_tai_khoan_panel.py <thư mục ảnh>                              # bài đầy đủ (~20 phút, có chờ khoá 5 phút)
    python thu_tai_khoan_panel.py <thư mục ảnh> khoi-phuc <PIN người 1>      # bài dừng giữa chừng: trả bảng về mặc định"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/112_Quanly/tai-khoan-hmi')
import warnings  # noqa: E402
warnings.filterwarnings('ignore')
from panel_mk import MK  # noqa: E402
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402
from vncdotool import api  # noqa: E402
import ma_mo_otl as MM  # noqa: E402

IP = os.environ.get('OTL_PANEL_IP', '169.254.116.153')
MAY = 'BAN-THU-0910'
RA = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'panel-tk')
os.makedirs(RA, exist_ok=True)
KQ, NK = [], []
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), 'ENT': (662, 460), 'CLR': (662, 390)}
O_PIN = (684, 383)
O_OTL1, O_OTL2, NUT_OK, NUT_OTL = (595, 310), (791, 310), (693, 376), (941, 562)
O_CU, O_MOI, O_LAI, NUT_LUU = (419, 158), (555, 158), (760, 158), (936, 158)
NUT_HIEN_PIN, NUT_DANG_XUAT = (780, 476), (640, 43)
THE = [(8, 228), (349, 228), (690, 228), (8, 370), (349, 370)]
VNC = None
MB = None
PIN = {1: 2026, 2: 1111, 3: 2222}                 # bảng đang biết — in ra nếu bài dừng giữa chừng để trả lại tay


def o_vai(n):
    x0, y0 = THE[(n - 1) // 2]
    return x0 + 106, y0 + 8 + ((n - 1) % 2) * 62 + 28


def o_pin(n):
    x0, y0 = THE[(n - 1) // 2]
    return x0 + 235, y0 + 8 + ((n - 1) % 2) * 62 + 28


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a, n=1):
    global MB
    for _ in range(3):
        try:
            v = MB.doc(3, MB.o(a), n)                 # Z40: ô gốc 600..699 -> $820.. trên bản HMI mới
        except (ConnectionError, OSError):            # 10/10: panel đóng kết nối TCP sau phiên dài -> nối lại
            time.sleep(1.0)
            MB = Mb(IP)
            continue
        if isinstance(v, list):
            return v[0] if n == 1 else v
        time.sleep(0.5)
    raise SystemExit('không đọc được $%d qua TCP: %r' % (a, v))


def cham(x, y, cho=1.0):
    VNC.mouseMove(x, y)
    VNC.mousePress(1)
    time.sleep(cho)


def chup(ten):
    p = os.path.join(RA, '%s.png' % ten)
    VNC.captureScreen(p)
    return p


def go(o, so, cho=1.8):
    """Gõ THẬT: chạm ô, chờ bàn phím, CLR, từng chữ số, ENT."""
    cham(o[0], o[1], cho=1.8)
    cham(*PHIM['CLR'], cho=0.4)
    for ch in str(so):
        cham(*PHIM[ch], cho=0.4)
    cham(*PHIM['ENT'], cho=cho)


def nhap(pin, cho=3.5):
    """Gõ PIN ở màn đăng nhập. 10/10 LO32: ô PIN ẩn khi ô Mã OTL còn mở -> chạm mù trúng nút OK của Mã OTL. Kiểm trước khi gõ."""
    if rd(950) == 1:
        raise SystemExit('nhap(%d): đang đăng nhập, không ở màn đăng nhập' % pin)
    if rd(643) == 1:
        cham(*NUT_OTL, cho=2.5)                   # Quay lại
    if rd(643) == 1:
        raise SystemExit('nhap(%d): ô Mã OTL không đóng được' % pin)
    go(O_PIN, pin, cho=cho)


def o_man_van_hanh(ten):
    """Đang ở màn vận hành 2? Điểm (150, 15) là thẻ trắng đầu màn 2; màn Tài khoản / Cài đặt là nền xám, đăng nhập là bảng đen."""
    from PIL import Image
    p = chup(ten)
    r, g, b = Image.open(p).convert('RGB').getpixel((150, 15))
    return min(r, g, b) >= 245, (r, g, b)


def co():
    v = rd(950, 10)
    return {'dn': v[0], 'chu': v[1], 'nguoi': v[2], 'vai': v[6], 'sai': v[7], 'tb': v[9], 'cn': rd(926), 'khoa_cd': rd(927)}


def sk():
    return rd(641), rd(642)


def nk(ten, ma_mong):
    ma, n = sk()
    NK.append((ten, ma_mong, ma, n))
    kiem('nhật ký: %s -> mã %d' % (ten, ma_mong), ma == ma_mong, 'đọc %d, tổng %d' % (ma, n))


def mo_accounts():
    cham(51, 557, cho=2.5)
    cham(475, 43, cho=2.5)


def ve():
    cham(51, 43, cho=2.5)


def dang_xuat():
    mo_accounts()
    cham(*NUT_DANG_XUAT, cho=3.5)


def doi_pin(cu, moi, lai):
    go(O_CU, cu, cho=1.0)
    go(O_MOI, moi, cho=1.0)
    go(O_LAI, lai, cho=1.0)
    cham(*NUT_LUU, cho=3.5)
    return rd(634)


def p0_bat_dau():
    c = co()
    if c['dn'] == 1:
        dang_xuat()
    c = co()
    chup('p0_man-dang-nhap')
    kiem('P0 bắt đầu: chưa đăng nhập, màn đăng nhập hiện', c['dn'] == 0 and c['nguoi'] == 0, c)


def p1_cham_xuyen():
    gas0, start0 = rd(650), rd(651)
    cham(330, 557, cho=2.5)                       # dưới bảng thương hiệu là ô 'Lệnh gas' của dock màn vận hành
    if rd(650) != gas0:
        cham(330, 557, cho=2.5)                   # lọt xuống thật -> chạm lại cho relay gas về như cũ ngay
    cham(960, 440, cho=2.0)                       # bên phải thẻ PIN là nút 'Bắt đầu mẻ' (chạm thường, không giữ)
    chup('p1_cham-xuyen')
    kiem('P1 đang khoá: chạm ô Lệnh gas + giữ Bắt đầu mẻ của màn dưới -> không ăn',
         (rd(650), rd(651), co()['dn']) == (gas0, start0, 0), (gas0, start0, rd(650), rd(651)))


def p2_sai_pin():
    nhap(9999)
    c = co()
    chup('p2_sai-pin')
    kiem('P2 PIN sai 9999: không vào, báo sai, đếm 1 lần', c['dn'] == 0 and c['tb'] & 1 == 1 and c['sai'] == 1, c)
    nk('sai PIN', 9000 + 3 * 16)


def p3_cong_nhan():
    nhap(1111, cho=4.5)
    c = co()
    chup('p3_cong-nhan-man-rang')
    kiem('P3 PIN 1111: người 2, công nhân, khoá đổi chế độ', (c['dn'], c['chu'], c['nguoi'], c['cn'], c['khoa_cd']) == (1, 0, 2, 1, 1), c)
    kiem('P3b đếm sai về 0', c['sai'] == 0 and c['tb'] == 0, c)
    kiem('P3c web đọc được người đang đăng nhập ($619 = 2)', rd(619) == 2, rd(619))
    nk('đăng nhập người 2', 9000 + 1 * 16 + 2)


def p4_cong_nhan_cham_khoa():
    g0, a0, d0 = rd(607), rd(605), rd(606)
    for x, y in ((766, 190), (980, 190), (766, 272), (980, 272), (766, 356), (980, 356)):   # chỗ nút ± gas / gió / trống dưới thanh mức
        cham(x, y, cho=0.8)
    cham(788, 440, cho=1.5)                       # nút đổi chế độ
    time.sleep(1.5)
    chup('p4_cong-nhan-cham-khoa')
    kiem('P4 công nhân chạm chỗ ± gas / gió / trống: không đổi', (rd(607), rd(605), rd(606)) == (g0, a0, d0),
         ((g0, a0, d0), (rd(607), rd(605), rd(606))))


def p5_cong_nhan_cai_dat():
    from PIL import Image
    cham(51, 557, cho=3.0)
    p = chup('p5_cai-dat-cong-nhan')
    mau = Image.open(p).convert('RGB').getpixel((56, 262))     # viền ô kính màn thợ từng vẽ đè đúng chỗ này (LO34)
    kiem('P5a công nhân mở Cài đặt: màn thợ KHÔNG vẽ đè (điểm thẻ "Cân" trắng, Z33)', min(mau) >= 225, mau)
    cham(475, 43, cho=2.5)
    chup('p5_tai-khoan-cong-nhan')
    cham(*o_pin(1), cho=2.0)                      # ô PIN người 1 (bảng ẩn với công nhân) -> không được bật bàn phím
    chup('p5_cham-bang-an')
    cham(*NUT_HIEN_PIN, cho=1.5)                  # nút Hiện PIN ẩn với công nhân
    kiem('P5 công nhân: chạm bảng ẩn + chỗ Hiện PIN -> không hiện PIN ($653 = 0)', rd(653) == 0, rd(653))
    ve()


def p6_doi_pin_cong_nhan():
    mo_accounts()
    r = doi_pin(1111, 3333, 3333)
    chup('p6_doi-pin-ok')
    kiem('P6 công nhân tự đổi PIN 1111 -> 3333 (gõ thật): báo OK', r == 1, r)
    PIN[2] = 3333
    nk('người 2 tự đổi PIN', 9000 + 5 * 16 + 2)
    cham(*NUT_DANG_XUAT, cho=3.5)
    c = co()
    chup('p6_sau-dang-xuat')
    kiem('P6b đăng xuất -> về màn đăng nhập', c['dn'] == 0 and c['nguoi'] == 0, c)
    nk('đăng xuất người 2', 9000 + 2 * 16 + 2)
    nhap(1111)
    kiem('P6c PIN cũ 1111 hết hiệu lực', co()['dn'] == 0, co())
    nhap(3333, cho=4.5)
    c = co()
    kiem('P6d PIN mới 3333 vào được, vẫn người 2', (c['dn'], c['nguoi']) == (1, 2), c)
    ok, mau = o_man_van_hanh('p6_vao-lai-sau-dang-xuat')
    kiem('P6e đăng xuất từ màn Tài khoản rồi vào lại -> về màn vận hành (không kẹt màn Tài khoản cũ, Z30)', ok, mau)


def p7_doi_pin_hong():
    mo_accounts()
    kiem('P7a PIN hiện tại sai -> mã 2', doi_pin(1234, 4444, 4444) == 2, rd(634))
    chup('p7_sai-pin-cu')
    kiem('P7b PIN mới không khớp -> mã 4', doi_pin(3333, 4444, 4445) == 4, rd(634))
    kiem('P7c PIN mới ngắn 999 -> mã 4', doi_pin(3333, 999, 999) == 4, rd(634))
    kiem('P7d PIN mới trùng người khác (2026) -> mã 8', doi_pin(3333, 2026, 2026) == 8, rd(634))
    chup('p7_trung-pin')
    cham(*NUT_DANG_XUAT, cho=3.5)
    nhap(3333, cho=4.5)
    kiem('P7e sau 4 lần đổi hỏng PIN vẫn 3333', co()['nguoi'] == 2, co())
    dang_xuat()


def p8_chu_xuong():
    nhap(2026, cho=4.5)
    c = co()
    chup('p8_chu-xuong-man-rang')
    kiem('P8 PIN 2026: người 1, chủ xưởng, không che', (c['dn'], c['chu'], c['nguoi'], c['cn']) == (1, 1, 1, 0), c)
    kiem('P8b thông báo đổi PIN của người trước đã xoá ($634 = 0)', rd(634) == 0, rd(634))
    kiem('P8c web: $619 = 1', rd(619) == 1, rd(619))
    mo_accounts()
    chup('p8_tai-khoan-chu-xuong')
    cham(*NUT_HIEN_PIN, cho=2.0)
    chup('p8_hien-pin')
    kiem('P8d Hiện PIN: bật ($653 = 1)', rd(653) == 1, rd(653))
    time.sleep(10.5)
    chup('p8_tu-che-lai')
    kiem('P8e Hiện PIN tự tắt sau 10 s', rd(653) == 0, rd(653))
    ve()


def p9_bang_nguoi_dung():
    mo_accounts()
    go(o_pin(3), 500)
    time.sleep(1.0)
    chup('p9_pin-ngan')
    kiem('P9a đặt PIN người 3 = 500 -> từ chối (bit 0)', rd(635) == 1, rd(635))
    nk('bảng bị từ chối (người 3)', 9000 + 11 * 16 + 3)
    time.sleep(6.5)
    kiem('P9b dòng báo tự tắt sau 6 s', rd(635) == 0, rd(635))
    go(o_pin(3), 3333)
    time.sleep(1.0)
    chup('p9_pin-trung')
    kiem('P9c PIN người 3 = 3333 (trùng người 2) -> từ chối (bit 1)', rd(635) == 2, rd(635))
    time.sleep(6.5)
    go(o_vai(1), 1)
    time.sleep(1.0)
    chup('p9_ha-chu-xuong-cuoi')
    c = co()
    kiem('P9d hạ vai chủ xưởng CUỐI CÙNG -> từ chối (bit 2), vẫn chủ xưởng', rd(635) == 4 and c['chu'] == 1, (rd(635), c))
    time.sleep(6.5)
    go(o_pin(3), 4444)
    time.sleep(1.0)
    kiem('P9e PIN người 3 = 4444 hợp lệ -> nhận', rd(635) == 0, rd(635))
    PIN[3] = 4444
    nk('chủ xưởng đổi PIN người 3', 9000 + 8 * 16 + 3)
    go(o_pin(4), 5555)
    go(o_vai(4), 2)
    time.sleep(1.0)
    PIN[4] = 5555
    nk('chủ xưởng đổi vai người 4', 9000 + 9 * 16 + 4)
    chup('p9_them-nguoi-4')
    cham(*NUT_DANG_XUAT, cho=3.5)
    nhap(2222)
    kiem('P9f PIN cũ 2222 của người 3 hết hiệu lực', co()['dn'] == 0, co())
    nhap(4444, cho=4.5)
    c = co()
    kiem('P9g PIN mới 4444 -> người 3, công nhân', (c['nguoi'], c['cn']) == (3, 1), c)
    dang_xuat()
    nhap(5555, cho=4.5)
    c = co()
    kiem('P9h người 4 mới thêm: PIN 5555, chủ xưởng', (c['nguoi'], c['chu']) == (4, 1), c)
    mo_accounts()
    go(o_vai(1), 1)
    time.sleep(1.0)
    kiem('P9i có 2 chủ xưởng -> hạ người 1 xuống công nhân ĐƯỢC', rd(635) == 0, rd(635))
    go(o_vai(3), 0)
    time.sleep(1.0)
    chup('p9_sau-sua')
    go(o_vai(1), 2)
    time.sleep(1.0)
    cham(*NUT_DANG_XUAT, cho=3.5)
    nhap(4444)
    kiem('P9j người 3 bị tắt (vai 0): PIN đúng cũng không vào', co()['dn'] == 0, co())
    nhap(2026, cho=4.5)
    c = co()
    kiem('P9k người 1 trả lại chủ xưởng: vào bình thường', (c['nguoi'], c['chu']) == (1, 1), c)
    dang_xuat()


def p10_ma_otl():
    cham(*NUT_OTL, cho=3.0)
    hi, lo = rd(644), rd(645)
    chup('p10_ma-thu')
    kiem('P10 Mã OTL: hiện mã thử 6 số', rd(643) == 1 and 100 <= hi <= 999, (hi, lo))
    mo = MM.ma_mo(MM.bi_mat(MAY), hi * 1000 + lo)
    go(O_OTL1, (mo // 1000 + 1) % 1000, cho=1.0)
    go(O_OTL2, mo % 1000, cho=1.0)
    cham(*NUT_OK, cho=3.0)
    chup('p10_ma-sai')
    kiem('P10b mã mở SAI -> báo "Sai mã."', rd(649) == 2, rd(649))
    nk('sai mã OTL', 9000 + 7 * 16)
    cham(*NUT_OTL, cho=3.0)                       # Quay lại
    chup('p10_quay-lai')
    kiem('P10c Quay lại: dòng "Sai mã." tự xoá ($649 = 0, Z29)', (rd(643), rd(649)) == (0, 0), (rd(643), rd(649)))
    cham(*NUT_OTL, cho=3.0)
    hi2, lo2 = rd(644), rd(645)
    mo = MM.ma_mo(MM.bi_mat(MAY), hi2 * 1000 + lo2)
    go(O_OTL1, mo // 1000, cho=1.0)
    go(O_OTL2, mo % 1000, cho=1.0)
    cham(*NUT_OK, cho=4.0)
    tam = rd(638)
    chup('p10_ma-dung')
    kiem('P10d mã mở ĐÚNG (ma_mo_otl tính) -> PIN tạm 4 số', rd(649) == 4 and 1000 <= tam <= 9999, (rd(649), tam))
    kiem('P10e mã đúng: ô Mã OTL tự đóng, ô PIN hiện lại (Z31)', rd(643) == 0, rd(643))
    nk('khôi phục bằng mã OTL', 9000 + 6 * 16 + 1)
    PIN[1] = tam
    return tam


def p11_pin_tam(tam):
    nhap(tam, cho=6.0)
    c = co()
    chup('p11_vao-bang-pin-tam')
    kiem('P11 đăng nhập bằng PIN tạm: người 1, chủ xưởng', (c['dn'], c['chu'], c['nguoi']) == (1, 1, 1), c)
    kiem('P11b phải đổi PIN ($929 = 1), màn Tài khoản tự mở ($636 = 1)', rd(929) == 1 and rd(636) == 1, (rd(929), rd(636)))
    ve()
    cham(51, 557, cho=2.5)
    chup('p11_bam-roi-di')
    kiem('P11c bấm Vận hành / Cài đặt: không rời được ($10 = 0)', rd(10) == 0, rd(10))
    r = doi_pin(tam, 6666, 6666)
    time.sleep(1.5)
    chup('p11_sau-doi')
    kiem('P11d đổi PIN tạm -> 6666: OK, hết bắt đổi', r == 1 and rd(929) == 0, (r, rd(929)))
    PIN[1] = 6666
    ve()
    cham(51, 557, cho=2.5)
    kiem('P11e sau khi đổi: mở Cài đặt bình thường', rd(10) == 1, rd(10))
    ve()
    dang_xuat()
    nhap(2026)
    kiem('P11f PIN cũ 2026 hết hiệu lực', co()['dn'] == 0, co())
    nhap(tam)
    kiem('P11g PIN tạm hết hiệu lực sau khi đổi', co()['dn'] == 0, co())


def p12_khoa_5_lan():
    for _ in range(8):                            # có giới hạn — 10/10 LO32 vòng không giới hạn chạm mù 14 phút
        if co()['sai'] >= 5:
            break
        nhap(7777, cho=2.5)
    c = co()
    chup('p12_khoa')
    kiem('P12 sai 5 lần -> khoá (thông báo bit 1)', c['sai'] >= 5 and c['tb'] & 2 == 2, c)
    nk('bị khoá 5 phút', 9000 + 4 * 16)
    nhap(6666)
    kiem('P12b đang khoá: PIN đúng cũng không vào', co()['dn'] == 0, co())
    con = rd(639)
    kiem('P12c đếm giây khoá ($639 trong 1..30, Z34)', 0 < con <= 30, con)
    t0 = time.time()
    while rd(639) > 0 and time.time() - t0 < 330:
        time.sleep(5)
    time.sleep(3)
    c = co()
    chup('p12_het-khoa')
    kiem('P12d chờ THẬT hết khoá (30 s từ Z34) -> mở khoá',c['sai'] == 0 and c['tb'] & 2 == 0, (round(time.time() - t0), c))
    nhap(6666, cho=4.5)
    kiem('P12e sau khi hết khoá: PIN 6666 vào được', co()['nguoi'] == 1, co())


def p13_tra_lai_mac_dinh():
    """Trả bảng về 2026 / 1111 / 2222, người 4 tắt — chủ xưởng (đang đăng nhập 6666) sửa trên bảng."""
    mo_accounts()
    go(o_pin(2), 1111)
    go(o_pin(3), 2222)
    go(o_vai(3), 1)
    go(o_vai(4), 0)
    go(o_pin(4), 0)
    go(o_pin(1), 2026)
    time.sleep(1.0)
    PIN.update({1: 2026, 2: 1111, 3: 2222})
    PIN.pop(4, None)
    cham(*NUT_HIEN_PIN, cho=2.0)
    chup('p13_bang-mac-dinh')
    ve()
    dang_xuat()
    for pin, nguoi, chu in ((1111, 2, 0), (2222, 3, 0), (2026, 1, 1)):
        nhap(pin, cho=4.5)
        c = co()
        kiem('P13 trả lại mặc định: PIN %d -> người %d' % (pin, nguoi), (c['nguoi'], c['chu']) == (nguoi, chu), c)
        if pin != 2026:
            dang_xuat()
    chup('p13_de-san-chu-xuong')


def khoi_phuc(u1):
    """Bài dừng giữa chừng: người 1 vào bằng PIN hiện tại u1 (có thể là PIN tạm đang bị bắt đổi), đổi về 2026, trả người 2 = 1111,
    người 3 = 2222 công nhân, người 4 tắt; rồi thử lại 3 PIN mặc định và để sẵn chủ xưởng."""
    if rd(950) == 1:
        dang_xuat()
    nhap(u1, cho=5.0)
    c = co()
    if (c['dn'], c['nguoi']) != (1, 1):
        raise SystemExit('khôi phục: PIN %d không vào được người 1: %s' % (u1, c))
    if rd(929) != 1:
        mo_accounts()
    time.sleep(2.0)
    r = doi_pin(u1, 2026, 2026) if u1 != 2026 else 1
    kiem('khôi phục: người 1 -> PIN 2026, hết bắt đổi', r == 1 and rd(929) == 0, (r, rd(929)))
    for o, so in ((o_pin(2), 1111), (o_pin(3), 2222), (o_vai(3), 1), (o_vai(4), 0), (o_pin(4), 0)):
        go(o, so)
        time.sleep(0.8)
        if rd(635):
            kiem('khôi phục: bảng nhận %d' % so, False, rd(635))
    cham(*NUT_HIEN_PIN, cho=2.0)
    chup('k_bang-mac-dinh')
    cham(*NUT_DANG_XUAT, cho=3.5)
    for pin, nguoi, chu in ((1111, 2, 0), (2222, 3, 0), (2026, 1, 1)):
        nhap(pin, cho=4.5)
        c = co()
        kiem('khôi phục: PIN %d -> người %d' % (pin, nguoi), (c['nguoi'], c['chu']) == (nguoi, chu), c)
        if pin != 2026:
            dang_xuat()
    ok, mau = o_man_van_hanh('k_de-san-chu-xuong')
    kiem('khôi phục: chủ xưởng đang ở màn vận hành', ok, mau)
    PIN.clear()
    PIN.update({1: 2026, 2: 1111, 3: 2222})


def main():
    global VNC, MB
    MB = Mb(IP)
    VNC = api.connect('%s::5900' % IP, password=MK)
    try:
        if len(sys.argv) > 3 and sys.argv[2] == 'khoi-phuc':
            khoi_phuc(int(sys.argv[3]))
            return
        p0_bat_dau(); p1_cham_xuyen(); p2_sai_pin(); p3_cong_nhan(); p4_cong_nhan_cham_khoa(); p5_cong_nhan_cai_dat()
        p6_doi_pin_cong_nhan(); p7_doi_pin_hong(); p8_chu_xuong(); p9_bang_nguoi_dung()
        tam = p10_ma_otl()
        p11_pin_tam(tam)
        p12_khoa_5_lan()
        p13_tra_lai_mac_dinh()
    finally:
        try:
            VNC.disconnect()
        except Exception:  # noqa: BLE001
            pass
        json.dump({'kq': KQ, 'nhat_ky': NK, 'pin_cuoi': PIN}, open(os.path.join(RA, 'ket-qua.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('BANG NGUOI DUNG LUC DUNG: %s' % PIN, flush=True)
        print('KET QUA tai khoan panel that: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
