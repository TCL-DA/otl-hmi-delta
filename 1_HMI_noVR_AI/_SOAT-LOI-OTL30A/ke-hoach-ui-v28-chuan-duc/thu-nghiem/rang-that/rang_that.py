# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy ở xưởng: "test giống tối hqua, mà trên HMI và board thực tế" (kịch bản rang_mau2.py của 08/10 tối).
Bàn thử: board thật (firmware thật) + panel DOP-110WS thật nạp bản THỬ T-R0-1009-ZOOM-TCP (= bản phát hành R0-1009-ZOOM, chỉ bảng
Modbus TCP rộng để kịch bản đọc lại $M) + lò ảo lo_nhiet.py (BT qua bộ giả lập COM3). Chủ máy xác nhận board trên bàn, không tải.
THỢ = chạm panel qua VNC (vncdotool), mọi chỗ nhập đều ĐỌC LẠI qua Modbus TCP; không bấm bàn phím / chuột máy tính.
Quy trình: máy nguội -> Cài đặt -> Làm nóng lồng 210 °C 15 phút -> hồ sơ ô 4 'mau1406', nạp 200, DE 155, FCs 194, gió 43
-> Start batch -> thợ: lịch gas lập trước + kiểm 10 s, chỉnh 5 % khi lệch > 3 °C (≥ 60 s/lần), sau FCs chỉ giảm -> xả ~24–25 % phát triển.
    python rang_that.py <phiên> [lam_nong|ho_so|start|rang|het]      (mặc định het = cả chuỗi)"""
import ast
import json
import os
import sys
import time

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = '169.254.116.153'
PHIEN = sys.argv[1]
O, TEN, NAP, DE, FCS, GIO = 4, 'mau1406', 200, 155, 194, 43
PH_DICH, PH_PHUT = 210, 15
LICH = [(0, 50), (60, 60), (120, 70), (180, 80), (300, 70), (360, 60), (420, 50)]
MAU = r'F:/Artisan/Thanh/0 14_06 Roaster Scope 2024-12-07.alog'
XA = 216                                           # BT xả khi phát triển >= 24 %
# 09/10 kịch bản chủ xưởng: OTL_KB = JSON {"O","TEN","NAP","DE","FCS","GIO","MAU","XA"} đè mặc định (ô 1..30, ô > 10 bấm Next)
_kb = json.loads(os.environ.get('OTL_KB', '{}'))
O, TEN, NAP, DE, FCS, GIO = (_kb.get(k, v) for k, v in zip(('O', 'TEN', 'NAP', 'DE', 'FCS', 'GIO'), (O, TEN, NAP, DE, FCS, GIO)))
MAU, XA = _kb.get('MAU', MAU), _kb.get('XA', XA)
HS_NEXT = (650, 8, 716, 78)
# bố cục bản Noto (ui_kit_v28.dung_font('Noto Sans'))
NAV = [(8, 522, 94, 592), (108, 522, 194, 592), (208, 522, 294, 592)]
VE, START, HOP_DONG_Y = (8, 8, 94, 78), (858, 406, 1016, 476), (382, 336, 542, 406)
HS_COT, HS_DONG = [8, 370], [92, 176, 260, 344, 428]
HS_NAP, DE_GIENG, FCS_GIENG = (900, 330, 1016, 400), (314, 8, 384, 78), (469, 8, 539, 78)   # LO48: bỏ ô DEV, cột dàn đều
DOCK_XA = (512, 522, 600, 592)
GAS_TRU, GAS_CONG = (733, 155, 801, 223), (947, 155, 1015, 223)
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), '.': (512, 460), 'ENT': (662, 460), 'CLR': (662, 390)}
PHIM_KP = {'1': (166, 243), '2': (265, 243), '3': (364, 243), '4': (166, 314), '5': (265, 314), '6': (364, 314), '7': (166, 385),
           '8': (265, 385), '9': (364, 385), '0': (265, 456), '.': (364, 456), 'CLR': (514, 385), 'ENT': (514, 456)}
COT_X = [64 + round(68.8 * i) for i in range(12)]
HANG_Y = {'so': 246, 'q': 321, 'a': 396, 'z': 470}
HANG = {'so': '1234567890-=', 'q': 'QWERTYUIOP[]', 'a': "ASDFGHJKL;'`", 'z': 'ZXCVBNM,./\\'}
PHIM_CHU = {ch: (COT_X[i], HANG_Y[h]) for h, s in HANG.items() for i, ch in enumerate(s)}
ALT, ENT, CLR = (925, 171), (925, 470), (925, 396)
KQ, SK = [], []
_v = {'c': None}
_mb = {'m': None}


def tam(h):
    return (h[0] + h[2]) // 2, (h[1] + h[3]) // 2


def su_kien(s):
    d = '%s  %s' % (time.strftime('%H:%M:%S'), s)
    SK.append(d)
    print('   ·', d, flush=True)
    open(PHIEN + '/su-kien.txt', 'a', encoding='utf-8').write(d + '\n')


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def vnc():
    if _v['c'] is None:
        _v['c'] = api.connect('%s::5900' % IP, password=MK)
    return _v['c']


def cham(x, y, cho=0.25, giu=None):
    for lan in range(2):
        try:
            c = vnc()
            c.mouseMove(int(x), int(y))
            if giu:
                c.mouseDown(1)
                time.sleep(giu)
                c.mouseUp(1)
            else:
                c.mousePress(1)
            break
        except Exception as ex:  # noqa: BLE001
            _v['c'] = None
            if lan:
                su_kien('VNC lỗi khi chạm (%d, %d): %s' % (x, y, ex))
    time.sleep(cho)


def chup(ten):
    p = '%s/%s_%s.png' % (PHIEN, time.strftime('%H%M%S'), ten)
    for lan in range(2):
        try:
            vnc().captureScreen(p)
            return p
        except Exception:  # noqa: BLE001
            _v['c'] = None
    return None


def mb():
    if _mb['m'] is None:
        _mb['m'] = Mb(IP)
    return _mb['m']


def doc_tu(dia_chi, n=1):
    for _ in range(3):
        try:
            v = mb().doc(3, mb().o(dia_chi), n)       # Z40: ô gốc 600..699 -> $820.. trên bản HMI mới (ô $819 = 820)
            if isinstance(v, list):
                return v
        except Exception:  # noqa: BLE001
            pass
        _mb['m'] = None
        time.sleep(0.3)
    return [None] * n


def M(n, k=1):
    v = doc_tu(2000 + n, k)
    return v[0] if k == 1 else v


def ghi_M(n, gia_tri):
    return mb().ghi(2000 + n, [int(gia_tri)])


def khoi600():
    return doc_tu(600, 28)


def lo():
    try:
        return json.load(open(PHIEN + '/lo.json', encoding='utf-8'))
    except Exception:  # noqa: BLE001
        return {}


def chuoi_M(n, k=4):
    v = M(n, k)
    if None in v:
        return ''
    lo_ = ''.join(chr(x & 0xFF) + chr(x >> 8) for x in v).rstrip('\x00 ')
    hi = ''.join(chr(x >> 8) + chr(x & 0xFF) for x in v).rstrip('\x00 ')
    return lo_ if lo_.isprintable() and lo_ else hi


def go_so(chuoi, phim):
    cham(*phim['CLR'], cho=0.15)
    for ch in chuoi:
        cham(*phim[ch], cho=0.15)
    cham(*phim['ENT'], cho=0.6)


def o_so(hop, gia_tri, n_M, ten, bo_phim=(PHIM, PHIM_KP)):
    for phim in bo_phim:
        for lan in range(2):
            cham(*tam(hop), cho=0.7)
            go_so(str(gia_tri), phim)
            v = M(n_M)
            if v in (gia_tri, gia_tri * 10):
                kiem('%s $M%d = %s' % (ten, n_M, gia_tri), True, v)
                return True
        chup('ban-phim_M%d' % n_M)
    kiem('%s $M%d = %s' % (ten, n_M, gia_tri), False, M(n_M))
    # 09/10 panel thật: ô số màn Làm nóng không mở bàn phím khi chạm -> ghi thẳng qua TCP để mẻ chạy tiếp (lỗi đã ghi ở trên)
    ghi_M(n_M, gia_tri)
    su_kien('chạm không nhập được -> GHI THẲNG $M%d = %s qua TCP (đọc lại %s)' % (n_M, gia_tri, M(n_M)))
    return False


def go_chu(chuoi):
    cham(*CLR, cho=0.15)
    alt = False
    for ch in chuoi:
        can = ch.isalpha() and ch.islower()
        if can != alt:
            cham(*ALT, cho=0.25)
            alt = can
        cham(*PHIM_CHU[ch.upper()], cho=0.15)
    cham(*ENT, cho=0.8)


def cho(dk, giay, ten, nhip=2.0, anh_moi=0):
    t = time.time()
    ma, t_anh = None, time.time()
    while time.time() - t < giay:
        v = khoi600()
        r = lo()
        stt = v[26] if v and v[0] is not None else None
        khoa = (stt, r.get('w_gas'), r.get('w_start'), r.get('w_lam_nong'), r.get('lua'), r.get('co_hat'))
        if khoa != ma:
            ma = khoa
            su_kien('mã %s · relay gas %s · START %s · làm nóng %s · lửa %s · hạt %s (BT %s, ET %s, gas lệnh %s, gió %s)' % (
                stt, r.get('w_gas'), r.get('w_start'), r.get('w_lam_nong'), r.get('lua'), r.get('co_hat'), r.get('bt'),
                r.get('et_mo_hinh'), r.get('gas_lenh'), r.get('gio')))
        if anh_moi and time.time() - t_anh >= anh_moi:
            t_anh = time.time()
            chup(ten.replace(' ', '-')[:20])
        if dk(v, r):
            return v, r
        time.sleep(nhip)
    su_kien('HẾT GIỜ chờ: %s' % ten)
    return None


def lam_nong():
    """Cài đặt -> Làm nóng lồng: đích $M52, thời gian $M51, Start."""
    cham(*tam(NAV[0]), cho=2.5)
    cham(171, 158, cho=2.0)
    chup('p1_man-lam-nong')
    o_so((451, 130, 521, 200), PH_DICH, 52, 'nhiệt làm nóng')
    o_so((451, 338, 521, 408), PH_PHUT, 51, 'thời gian làm nóng (phút)')
    cham(853, 165, cho=3.0)
    chup('p2_bam-start-lam-nong')
    r = cho(lambda v, r: r.get('w_lam_nong') == 1, 15, 'board vào làm nóng')
    kiem('bấm Start làm nóng -> W40040 = 1', r is not None, r and r[1].get('w_lam_nong'))
    t0 = time.time()
    r = cho(lambda v, r: r.get('w_lam_nong') == 0, (PH_PHUT + 6) * 60, 'làm nóng xong', nhip=3.0, anh_moi=120)
    l = lo()
    su_kien('làm nóng KẾT THÚC sau %.1f phút (mã %s): BT %s, ET mô hình %s, thành trống %s' % (
        (time.time() - t0) / 60, r and r[0][26], l.get('bt'), l.get('et_mo_hinh'), l.get('vach')))
    kiem('làm nóng chạy đủ %d phút (± 1)' % PH_PHUT, r is not None and abs((time.time() - t0) / 60 - PH_PHUT) <= 1.0,
         '%.1f phút' % ((time.time() - t0) / 60))
    chup('p3_lam-nong-xong')


HOP_GHI_DE = 16                                   # màn hộp 'Ghi đè' hồ sơ khi bắt đầu mẻ thường (đo panel 14/10)


def man_hien():
    """$21 = màn panel đang hiện (đo 14/10: màn Hồ sơ = 6, màn rang = 2)."""
    return (doc_tu(21) or [None])[0]


def ve_man2():
    """Về màn rang bằng ô điều khiển đổi màn W40050 = $49 (KHÔNG chạm: góc trái trên màn rang là ô Hồ sơ, không phải nút Vận hành)."""
    mb().ghi(49, [2])
    time.sleep(2.5)


def can_man(ma, viec):
    """⛔ 14/10/2026 SỰ CỐ: start() chạm toạ độ nút Bắt đầu mẻ khi panel còn ở màn Hồ sơ (6) -> trúng 'Xoá toàn bộ', bước sau bấm
    'Đồng ý' -> board xoá cả 30 hồ sơ trên thẻ SD bàn thử (mã 110). Từ nay MỌI cú chạm có hậu quả phải đúng màn, sai là DỪNG HẲN."""
    m = man_hien()
    if m != ma:
        chup('CHAN_%s_man%s' % (viec, m))
        su_kien('⛔ CHẶN: định %s nhưng panel đang ở màn %s (cần màn %s) — DỪNG, không chạm' % (viec, m, ma))
        raise SystemExit('CHAN %s: man %s != %s' % (viec, m, ma))


def ve_rang_thuong():
    """Mẻ thường cần chế độ RANG THƯỜNG. 14/10: mẻ AUTO trước để máy ở Tự động ($925.0 = 1) -> chọn ô / nhập số không ăn, phím gõ lọt
    vào ô tên số 10. Nút chế độ là nút ĐẢO: đang Tự động thì bấm một lần + hộp xác nhận."""
    ve_man2()
    can_man(2, 'doi_che_do')
    if (doc_tu(925) or [0])[0] % 2 == 1:
        cham(*tam(MODE), cho=1.5)
        cham(*tam(HOP_OK), cho=1.5)
    if (doc_tu(925) or [1])[0] % 2 != 0:
        chup('CHAN_van_tu_dong')
        raise SystemExit('CHAN: khong ve duoc RANG THUONG ($925 = %s)' % doc_tu(925))


def ho_so():
    ve_rang_thuong()
    cham(*tam(VE), cho=2.0)
    cham(*tam(NAV[1]), cho=2.5)
    for _ in range((O - 1) // 10):
        cham(*tam(HS_NEXT), cho=2.5)
    X, Y = HS_COT[((O - 1) % 10) // 5], HS_DONG[(O - 1) % 5]
    cham(X + 35, Y + 35, cho=0.2)
    # 09/10 18:50: cả chiều nút chọn ô bị khoá (B2) mà kịch bản không biết -> mẻ lưu vào ô 0. Chọn được thì board thử tải ngay.
    r = cho(lambda v, r: v and v[26] in (101, 102, 103, 120, 381, 382, 383, 384, 385), 8, 'board nhận chọn ô', nhip=0.3)
    kiem('chọn được ô %d (board thử tải hồ sơ, mã %s)' % (O, r and r[0][26]), r is not None)
    chup('h1_chon-o-%d' % O)
    n_ten = 100 + 30 * (O - 1)
    for lan in range(2):
        cham(X + 84 + 132, Y + 22, cho=0.8)
        go_chu(TEN)
        if chuoi_M(n_ten) == TEN:
            break
    kiem('tên hồ sơ ô %d = %r' % (O, TEN), chuoi_M(n_ten) == TEN, chuoi_M(n_ten))
    o_so(HS_NAP, NAP, 23, 'nhiệt nạp')
    chup('h2_ho-so-sau-cai')
    cham(*tam(VE), cho=2.0)
    o_so(DE_GIENG, DE, 20, 'ngưỡng DE', (PHIM_KP, PHIM))
    o_so(FCS_GIENG, FCS, 21, 'ngưỡng FCs', (PHIM_KP, PHIM))
    ghi_M(35, GIO)
    kiem('gió $M35 = %d %%' % GIO, M(35) == GIO, M(35))
    chup('h3_man2-truoc-start')


def start():
    ve_man2()                                    # 14/10: luôn về màn rang trước — xem can_man (sự cố xoá toàn bộ hồ sơ)
    can_man(2, 'Start')
    cham(*tam(START), cho=3.0, giu=1.2)          # 09/10 panel thật: giữ 0,5 s hụt 2 lần, giữ 1,2 s thì ăn (nút giữ-xác-nhận)
    da_chay = lambda: lo().get('w_start') == 1 or (doc_tu(0) or [0])[0] == 1  # noqa: E731
    if not da_chay() and man_hien() != HOP_GHI_DE:
        can_man(2, 'Start_lan2')
        cham(*tam(START), cho=3.0, giu=2.0)      # 12/10 17:0x: giữ 1,2 s hụt 2 lần liền, giữ 2,0 s thì ăn ngay
    if not da_chay():
        chup('s1_hop-ghi-de')
        # 14/10 đo panel: hộp 'Ghi đè' (mẻ thường ghi vào hồ sơ đang chọn) = MÀN 16. CHỈ bấm 'Ghi đè' khi đúng màn 16 — màn khác
        # (Hồ sơ 6 · Xoá hồ sơ 8 · Xoá toàn bộ 11 …) là DỪNG (sự cố xoá toàn bộ hồ sơ).
        can_man(HOP_GHI_DE, 'Ghi_de')
        cham(*tam(HOP_DONG_Y), cho=3.0)
    r = cho(lambda v, r: r.get('w_start') == 1, 15, 'START')
    kiem('Start batch -> W40001 = 1', r is not None, r and r[1].get('w_start'))
    chup('s2_sau-start')


def mau():
    p = ast.literal_eval(open(MAU, encoding='utf-8', errors='replace').read())
    tx, bt, ti = p['timex'], p['temp2'], p['timeindex']
    t = np.array(tx[ti[0]:ti[6] + 1]) - tx[ti[0]]
    g = np.arange(0, int(t[-1]) + 1)
    return np.interp(g, t, bt[ti[0]:ti[6] + 1])


BT_M = mau()


def bt_mau(t):
    return float(BT_M[min(max(0, int(t)), len(BT_M) - 1)])


def dat_gas(muc):
    """Nút ± như thợ: từng nhịp, tối đa 3 lần bấm rồi đọc lại $M36 (bấm dồn -> HMI cộng dồn, lỗi 08/10 23:41)."""
    muc = max(0, min(100, int(round(muc))))
    for _ in range(60):
        g = M(36)
        if g is None or g == muc:
            break
        for _ in range(min(3, abs(muc - g))):
            cham(*tam(GAS_CONG if g < muc else GAS_TRU), cho=0.3)
        time.sleep(0.2)
    return M(36)


def rang():
    r = cho(lambda v, r: r.get('co_hat') == 1, 1500, 'máy tự gia nhiệt + nạp', nhip=1.0, anh_moi=90)
    kiem('máy tự nạp (BT lúc nạp %s)' % (r and r[1].get('bt')), r is not None)
    if r is None:
        return
    t_nap = time.time()
    chup('5_sau-nap')
    bu, t_chinh, t_ke, i_lich, lich_bt, t_fc, dat, cap = 0, -999.0, 0.0, 0, [], None, None, None
    while True:
        t = time.time() - t_nap
        l = lo()
        bt = l.get('bt') or 0
        lich_bt.append((t, bt))
        if t_fc is None and bt >= FCS and t > 120:
            t_fc = t
            su_kien('FCs (BT %d) ở %d:%02d — mẫu 10:33' % (FCS, int(t) // 60, int(t) % 60))
            chup('6_fcs')
        c = doc_tu(700, 4)                       # ô theo dõi Lua $700..$703 (vùng $, KHÔNG phải $M)
        if c[0] is not None and c[0] != cap:
            cap = c[0]
            su_kien('đồ thị: khung cấp %s (%s điểm, đang ghi lại %s, lần ghi lại %s)' % (c[0], c[1], c[2], c[3]))
            time.sleep(4.0)
            chup('do-thi_cap%s_%03ds' % (cap, int(t)))
        if t >= t_ke:
            t_ke = t + 10.0
            ly_do = ''
            while i_lich < len(LICH) and t >= LICH[i_lich][0]:
                ly_do = 'theo lịch %d %%' % LICH[i_lich][1]
                i_lich += 1
            goc = LICH[max(0, i_lich - 1)][1]
            truoc = [p for p in lich_bt if p[0] <= t - 30]
            ror = (bt - truoc[-1][1]) / max(1.0, t - truoc[-1][0]) * 60 if truoc else 0.0
            ror_m = (bt_mau(t) - bt_mau(t - 30)) * 2
            lech = bt - bt_mau(t)
            if t > 120 and t - t_chinh >= 60 and abs(lech) > 3.0:
                tu_hoi = (lech > 0 and ror < ror_m - 1) or (lech < 0 and ror > ror_m + 1)
                if not tu_hoi:
                    b = -5 if lech > 0 else 5
                    if t_fc is not None and b > 0:
                        b = 0
                    if b:
                        bu, t_chinh = bu + b, t
                        ly_do = 'BT lệch %+.1f, RoR %.1f (mẫu %.1f) -> bù %+d %%' % (lech, ror, ror_m, b)
            moi = max(10, min(100, goc + bu))
            if moi != dat:
                dat = moi
                g = dat_gas(dat)
                if g != dat:
                    su_kien('đặt gas %d nhưng $M36 = %s' % (dat, g))
            print('   %5.0f s  BT %6.1f (mẫu %6.1f)  RoR %5.1f (mẫu %5.1f)  gas %3s  lệnh board %s  %s' % (
                t, bt, bt_mau(t), ror, ror_m, dat, l.get('gas_lenh'), ly_do), flush=True)
            if int(t) // 60 != int(t - 10) // 60:
                chup('r_%02dphut' % (int(t) // 60))
            if t_fc is not None:
                pt = (t - t_fc) / t
                if (pt >= 0.20 and bt >= XA) or pt >= 0.30 or bt >= XA + 6:
                    chup('7_truoc-xa')
                    cham(*tam(DOCK_XA), cho=1.0)
                    su_kien('THỢ BẤM XẢ ở %d:%02d, BT %.1f °C, phát triển %.1f %% (mẫu 14:06, 218,1 °C, 25 %%)' % (
                        int(t) // 60, int(t) % 60, bt, 100 * pt))
                    break
        if t > 1500:
            su_kien('quá 25 phút chưa xả — dừng thợ')
            break
        time.sleep(1.0)
    r = cho(lambda v, r: r.get('co_hat') == 0, 90, 'xả hạt')
    kiem('board xả hạt sau khi bấm Xả', r is not None)
    chup('8_sau-xa')
    cho(lambda v, r: False, 120, 'làm nguội', anh_moi=60)
    chup('9_cuoi')


MODE, HOP_OK = (733, 406, 843, 476), (282, 336, 442, 406)


def auto():
    """Công nhân: chọn ô O (máy tải hồ sơ từ SD) -> đổi AUTO -> Start -> KHÔNG chạm gas, máy tự rang + tự xả."""
    cham(*tam(VE), cho=2.0)
    cham(*tam(NAV[1]), cho=2.5)
    for _ in range((O - 1) // 10):
        cham(*tam(HS_NEXT), cho=2.5)
    X, Y = HS_COT[((O - 1) % 10) // 5], HS_DONG[(O - 1) % 5]
    cham(X + 35, Y + 35, cho=1.0)
    chup('a1_chon-o-%d' % O)
    r = cho(lambda v, r: (doc_tu(118) or [0])[0] == 1, 12, 'tải hồ sơ từ SD', nhip=0.5)
    if r is None:
        # 12/10 đo panel + board thật: sau mẻ bị huỷ (414) / dừng, bấm lại ĐÚNG ô đang chọn thì board KHÔNG tải lại (ô hiện dấu chọn
        # nhưng 'Chưa nạp', W40119 = $118 = 0, nút Bắt đầu mẻ khoá) -> chọn ô bên cạnh rồi quay về ô O: board tải ngay.
        ke = O + 1 if (O - 1) % 5 < 4 else O - 1
        cham(HS_COT[((ke - 1) % 10) // 5] + 35, HS_DONG[(ke - 1) % 5] + 35, cho=6.0)
        cham(X + 35, Y + 35, cho=1.0)
        r = cho(lambda v, r: (doc_tu(118) or [0])[0] == 1, 40, 'tải hồ sơ từ SD (chọn lại)', nhip=0.5)
    # 12/10: sau mẻ bị dừng board đứng ở mã 164 dù đã tải xong -> cờ đã nạp W40119 = $118 mới là căn cứ
    kiem('tải hồ sơ ô %d từ SD ($118 = 1)' % O, (doc_tu(118) or [0])[0] == 1, (r and r[0][26], doc_tu(118)))
    chup('a2_sau-tai')
    cham(*tam(VE), cho=2.0)
    # 12/10: nút chế độ là nút ĐẢO — mẻ AUTO liền nhau mà bấm lại là về rang thường. $925.0 = gương coil B5 (1 = AUTO).
    if (doc_tu(925) or [0])[0] % 2 != 1:
        cham(*tam(MODE), cho=1.5)
        chup('a3_doi-auto')
        cham(*tam(HOP_OK), cho=1.5)
    kiem('đang ở RANG TỰ ĐỘNG ($925.0 = 1)', (doc_tu(925) or [0])[0] % 2 == 1, doc_tu(925))
    chup('a4_man-auto')
    start()
    r = cho(lambda v, r: r.get('co_hat') == 1, 1500, 'máy tự gia nhiệt + nạp (AUTO)', nhip=1.0, anh_moi=90)
    kiem('AUTO: máy tự nạp (BT lúc nạp %s)' % (r and r[1].get('bt')), r is not None)
    if r is None:
        return
    t_nap = time.time()
    r = cho(lambda v, r: r.get('co_hat') == 0, 1500, 'AUTO: máy tự xả', nhip=2.0, anh_moi=60)
    t = time.time() - t_nap
    kiem('AUTO: máy tự xả sau %d:%02d (BT %s)' % (int(t) // 60, int(t) % 60, r and r[1].get('bt')), r is not None)
    chup('a5_sau-xa')
    cho(lambda v, r: False, 120, 'làm nguội', anh_moi=60)
    chup('a6_cuoi')


def main():
    os.makedirs(PHIEN, exist_ok=True)
    buoc = sys.argv[2] if len(sys.argv) > 2 else 'het'
    # 09/10 19:25 chủ máy: "bỏ ô 22" — ô ghi trong bo_o.txt (cạnh file này) thì không chạm panel, thoát ngay
    bo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bo_o.txt')
    if os.path.exists(bo) and str(O) in open(bo, encoding='utf-8').read().split():
        print('BO QUA o %d (bo_o.txt)' % O, flush=True)
        return
    try:
        su_kien('phiên %s, bước %s · $M29 bếp %s · $M1 %s · $M8 %s · $M9 %s · $M10 %s · $M28 %s' % (
            os.path.basename(PHIEN), buoc, M(29), M(1), M(8), M(9), M(10), M(28)))
        if buoc in ('het', 'lam_nong'):
            lam_nong()
        if buoc in ('het', 'ho_so'):
            ho_so()
        if buoc in ('het', 'start'):
            start()
        if buoc in ('het', 'start', 'rang'):
            rang()
        if buoc == 'auto':
            auto()
    finally:
        chup('ket-thuc')
        json.dump({'kq': KQ, 'su_kien': SK}, open(PHIEN + '/ket-qua_%s.json' % buoc, 'w', encoding='utf-8'), ensure_ascii=False,
                  indent=1)
        print('KET QUA rang_that %s: %d/%d dat · %s' % (buoc, sum(1 for x in KQ if x['dat']), len(KQ), PHIEN), flush=True)


if __name__ == '__main__':
    main()
