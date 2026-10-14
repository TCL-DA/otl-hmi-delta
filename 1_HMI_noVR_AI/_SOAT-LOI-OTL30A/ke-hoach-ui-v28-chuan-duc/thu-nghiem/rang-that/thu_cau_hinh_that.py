# -*- coding: utf-8 -*-
"""Z55 trên PANEL + BOARD THẬT (bàn thử, không tải) — 13/10/2026. HMI LO85 + firmware có MachineOpt.h ($M62 / $M63).
Chạm bằng VNC (không chuột thật), đọc / ghi ô qua Modbus TCP của panel (bản thử có bảng TCP rộng).
Bàn thử KHÔNG có biến tần gió / module relay / cân -> cấu hình để lại cuối bài = 30 kg + đốt khói + tách đá (không hỏi RS485 lạ).
  R1 chưa cấu hình: gương $461 = 0, bấm gas -> board trả $1 về 0 + mã 422
  R2 Chuyên gia: màn 9 -> ô Cấu hình -> màn 36
  R3 gạt Đốt khói + Tách đá -> Lưu + Yes -> $M62 = 34496, board nhận (bấm gas giữ được)
  R4 Tay đảo riêng không relay -> Lưu -> từ chối ($462.2), $M62 giữ
  R5 bảng Phụ trợ: Hút liệu khoá (không lắp), Tách đá bật được
  R6 núm gas + gió: nút + gas khoá; $M63 = 1 -> nút + ăn
  R7 công nhân: ô Cấu hình màn 9 ẩn
    python thu_cau_hinh_that.py <thư mục ảnh>"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402
from panel_mk import MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP = '169.254.116.153'
RA = sys.argv[1]
os.makedirs(RA, exist_ok=True)
KQ = []
YES = (448, 368)
O_MO = (410, 43)
CT = {'tron': (760, 308), 'khoi': (78, 450), 'da': (419, 450)}
NHOM_PT, THE_HUT, THE_DA = (964, 557), (604, 469), (936, 469)
GAS_CONG = (981, 189)
BAN_THU = 0x8000 | (3 << 6) | 0x0200 | 0x0400        # 34496: 30 kg + đốt khói + tách đá
_mb = {'m': None}


def kiem(ten, dat, ct=''):
    KQ.append(dat)
    print(('DAT ' if dat else 'LOI ') + ten + (' — %s' % (ct,) if ct != '' else ''), flush=True)


def mb():
    if _mb['m'] is None:
        _mb['m'] = Mb(IP)
    return _mb['m']


def doc(n):
    for _ in range(3):
        try:
            v = mb().doc(3, n, 1)
            if isinstance(v, list):
                return v[0] & 0xFFFF
        except Exception:  # noqa: BLE001
            pass
        _mb['m'] = None
        time.sleep(0.3)
    return None


def ghi(n, v):
    for _ in range(3):
        try:
            return mb().ghi(n, [int(v) & 0xFFFF])
        except Exception:  # noqa: BLE001
            _mb['m'] = None
            time.sleep(0.3)


def M(n):
    return doc(2000 + n)


def ghi_M(n, v):
    return ghi(2000 + n, v)


def cham(xy, cho=1.5):
    """Mỗi lần một kết nối VNC mới (E1: kết nối cũ trả khung cũ)."""
    c = api.connect('%s::5900' % IP, password=MK)
    try:
        c.mouseMove(int(xy[0]), int(xy[1]))
        c.mousePress(1)
    finally:
        c.disconnect()
    time.sleep(cho)


def chup(ten):
    c = api.connect('%s::5900' % IP, password=MK)
    try:
        c.captureScreen('%s/%s_%s.png' % (RA, time.strftime('%H%M%S'), ten))
    finally:
        c.disconnect()


def man(n, cho=2.5):
    """Đổi màn bằng W40050 (= $49). Trang Cài đặt (màn phụ 1, 5, 9, 24, 25, 30, 36) mở ĐÈ LÊN màn nền 26 như luồng thật —
    mở thẳng trên màn 2 thì panel vẽ phần tử màn 2 đè lên trang (P4: ảnh 13:26 có ô ± lạc trên 'Trống + quạt hút')."""
    if n in (1, 5, 9, 24, 25, 30, 36):
        ghi(49, 26)
        time.sleep(cho)
    ghi(49, n)                                         # W40050 = ô điều khiển đổi màn
    time.sleep(cho)


def cho_dk(dk, giay):
    t = time.time()
    while time.time() - t < giay:
        if dk():
            return True
        time.sleep(0.3)
    return False


def main():
    print('Trước bài: $M62 =', M(62), '| $461 =', doc(461), '| W40041 =', doc(40), '| START =', doc(0), '| gas =', doc(1))
    if doc(0) != 0 or doc(1) != 0:
        raise SystemExit('máy KHÔNG rảnh (START / gas đang bật) — dừng, không thử')
    m36_goc = M(36)
    try:
        # R1
        ghi_M(62, 0)
        time.sleep(3)
        kiem('R1 chưa cấu hình: gương $461 = 0', doc(461) == 0, doc(461))
        ghi(1, 1)
        kiem('R1 bấm gas khi chưa cấu hình -> board trả $1 về 0', cho_dk(lambda: doc(1) == 0, 8), doc(1))
        kiem('R1 mã 422 hiện (W40041)', cho_dk(lambda: doc(40) == 422, 8), doc(40))
        man(2)
        chup('r1_man2_chua_cau_hinh')
        # R2
        ghi(955, 2026)
        time.sleep(5)
        man(9)
        cham(O_MO, 3)
        kiem('R2 màn 9 -> ô Cấu hình -> màn 36', doc(21) == 36, doc(21))
        chup('r2_man36')
        # R3
        cham(CT['khoi'], 1.5)
        cham(CT['da'], 1.5)
        kiem('R3 nháp: đốt khói $456 = 1, tách đá $457 = 1', doc(456) == 1 and doc(457) == 1, (doc(456), doc(457)))
        cham(O_MO, 2)
        cham(YES, 3)
        kiem('R3 Lưu: $M62 = %d' % BAN_THU, M(62) == BAN_THU, M(62))
        kiem('R3 dòng "Đã lưu" ($462 = 2)', doc(462) == 2, doc(462))
        chup('r3_da_luu')
        time.sleep(2)
        ghi(1, 1)
        time.sleep(3)
        kiem('R3 board nhận cấu hình: bấm gas giữ được', doc(1) == 1, (doc(1), doc(40)))
        ghi(1, 0)
        time.sleep(2)
        # R4
        cham(CT['tron'], 1.5)
        cham(O_MO, 2)
        cham(YES, 3)
        kiem('R4 tay đảo riêng không relay -> từ chối ($462.2), $M62 giữ', (doc(462) >> 2) & 1 == 1 and M(62) == BAN_THU,
             (doc(462), M(62)))
        chup('r4_tu_choi')
        cham(CT['tron'], 1.5)                          # trả nháp về như $M62
        # R5
        man(2)
        cham(NHOM_PT, 2)
        cham(THE_HUT, 2)
        kiem('R5 Hút liệu không lắp -> thẻ ẨN, chạm không ăn ($5 = W40006 giữ 0, $463.0 = 0)', doc(5) == 0 and doc(463) % 2 == 0,
             (doc(5), doc(463)))
        cham(THE_DA, 2)
        kiem('R5 Tách đá có lắp -> bật được ($9 = W40010 = 1)', cho_dk(lambda: doc(9) == 1, 4), doc(9))
        chup('r5_phu_tro')
        cham(THE_DA, 2)
        cham(NHOM_PT, 2)
        # R6
        ghi_M(62, BAN_THU | 1)
        time.sleep(3)
        kiem('R6 có núm gas + gió: khoá gộp $464 = 1', doc(464) == 1, doc(464))
        g0 = M(36)
        cham(GAS_CONG, 2)
        kiem('R6 nút + gas khoá khi theo núm ($M36 không đổi)', M(36) == g0, (g0, M(36)))
        ghi_M(63, 1)
        time.sleep(4)
        kiem('R6 $M63 = 1 -> khoá gộp về 0', doc(464) == 0, doc(464))
        cham(GAS_CONG, 2)
        if M(36) == g0:
            cham(GAS_CONG, 2)
        kiem('R6 nút + gas ăn khi điều khiển trên HMI', M(36) != g0, (g0, M(36)))
        ghi_M(63, 0)
        ghi_M(62, BAN_THU)
        # R7
        ghi(955, 1111)
        time.sleep(5)
        man(9)
        cham(O_MO, 3)
        kiem('R7 công nhân: ô Cấu hình màn 9 ẩn (không sang 36)', doc(21) != 36, doc(21))
        chup('r7_cong_nhan_man9')
    finally:
        ghi(1, 0)
        ghi_M(63, 0)
        ghi_M(62, BAN_THU)
        if m36_goc is not None:
            ghi_M(36, m36_goc)
        man(2)
        print('Sau bài: $M62 =', M(62), '| $461 =', doc(461), '| W40041 =', doc(40), '| gas =', doc(1))
    n = sum(KQ)
    print('KET QUA: DAT %d / %d' % (n, len(KQ)))
    sys.exit(0 if n == len(KQ) else 1)


if __name__ == '__main__':
    main()
