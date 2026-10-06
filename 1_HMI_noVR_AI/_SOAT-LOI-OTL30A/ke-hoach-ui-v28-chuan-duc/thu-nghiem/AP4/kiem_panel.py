# -*- coding: utf-8 -*-
"""L44 (06/10/2026): kiểm bản AP4E trên PANEL THẬT (DOP-110WS 169.254.116.153, board thật trên bàn, không tải — chủ máy cho chạm mọi
nút). Chạm bằng giao thức VNC (vncdotool -> x11vnc của panel), KHÔNG dùng chuột / phím của máy tính. Đọc ô nhớ $ / $M qua Modbus TCP
502 của panel (4x 1..1024 -> $0.., 4x 2001.. -> $M0..). Ô của board (W4xxxx, B) không có trong bảng Modbus TCP -> đọc bằng ảnh.
    python kiem_panel.py      -> thu-nghiem/AP4/panel/*.png + ket-qua.json"""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import json, os, socket, struct, sys, time, warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4d as G4D  # noqa: E402
import ui_g4e as G4E  # noqa: E402

IP = '169.254.116.153'
L = K.L
RA = HERE + '/panel'
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def mb_doc(dk, n=1):
    """Modbus TCP FC3: dk = số thanh ghi (1-based) của bảng [Modbus_TCP_Server]."""
    s = socket.create_connection((IP, 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 3, dk - 1, n))
    r = s.recv(256)
    s.close()
    return list(struct.unpack('>%dH' % n, r[9:9 + 2 * n]))


def o(ten):
    """$n -> thanh ghi n+1 ; $Mn -> 2001+n."""
    return mb_doc(2001 + int(ten[2:])) if ten.startswith('$M') else mb_doc(1 + int(ten[1:]))


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


class Panel:
    def __init__(self):
        self.c = api.connect('%s::5900' % IP, password=MK)

    def cham(self, x, y, cho=1.5):
        self.c.mouseMove(int(x), int(y))
        self.c.mousePress(1)
        time.sleep(cho)

    def chup(self, ten):
        os.makedirs(RA, exist_ok=True)
        p = '%s/%s.png' % (RA, ten)
        self.c.captureScreen(p)
        return p

    def tat(self):
        try:
            self.c.disconnect()
        except Exception:
            pass


def main():
    P = Panel()
    try:
        P.chup('00_dau')
        # ---- thanh dưới màn 2: Cài đặt (màn 1), Hồ sơ (6), Cảnh báo (23)
        nav = L['nav']
        P.cham(*tam(nav[0]), cho=2.5)
        P.chup('01_man1')
        P.cham(*tam((G4E.COT[0] + 12, G4E.HANG[0] + 44, G4E.COT[0] + 314, G4E.HANG[0] + 100)), cho=2.5)
        P.chup('02_man14')
        P.cham(*tam(L['trang-sau']), cho=2.5)            # Trước -> 1
        P.chup('03_man1_lai')
        P.cham(*tam(nav[1]), cho=2.5)                     # Hồ sơ (đóng màn phụ 1)
        P.chup('04_man6')
        P.cham(*tam(L['trang-sau']), cho=2.5)
        P.chup('05_man12')
        P.cham(*tam(L['hs.nut'][0]), cho=2.5)            # So sánh -> 19
        P.chup('06_man19')
        P.cham(*tam(L['ve']), cho=2.5)
        P.cham(*tam(nav[2]), cho=2.5)                     # Cảnh báo -> 23
        P.chup('07_man23')
        P.cham(*tam(L['cb.tab'][2]), cho=2.5)            # Thao tác -> 22
        P.chup('08_man22')
        P.cham(*tam(L['cb.tab'][1]), cho=2.5)            # Số liệu mẻ -> 10
        P.chup('09_man10')
        P.cham(*tam(G4C.TAB_NK[1]), cho=2.5)             # Đồ thị -> 21
        P.chup('10_man21')
        P.cham(*tam(L['trang-sau']), cho=2.5)            # Trước -> 9
        P.chup('11_man9')
        P.cham(*tam(L['ve']), cho=2.5)                    # Vận hành -> 2
        P.chup('12_man2')
        # ---- ô nhớ đọc được qua Modbus TCP
        kiem('đọc $990 / $991 qua Modbus TCP: %s / %s' % (o('$990'), o('$991')), True)
        kiem('đọc $M32 / $M14 / $M22: %s / %s / %s' % (o('$M32'), o('$M14'), o('$M22')), True)
    finally:
        P.tat()
    json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
