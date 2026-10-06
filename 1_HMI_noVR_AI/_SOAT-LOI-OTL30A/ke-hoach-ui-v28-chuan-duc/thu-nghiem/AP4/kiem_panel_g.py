# -*- coding: utf-8 -*-
"""L47: thử bản AP4G (đợt F + G) trên PANEL THẬT (DOP-110WS 169.254.116.153) + board thật không tải — chủ máy có mặt, cho chạm nút.
Chạm qua VNC (vncdotool), đọc ô nội bộ $n qua Modbus TCP 502 (4x n+1). Ô board (W4xxxx, B) không đọc được -> đo GIÁN TIẾP qua ô
gương $9xx (đây chính là điều HMIApp KHÔNG chứng minh được, bài học L46: macro trên panel thật có đọc đúng W40023 / W40022 không).
Mỗi bước: đọc ô trước / sau, chụp ảnh, so vùng ảnh. Bước nào ra LOI thì DỪNG xem ảnh, đừng nạp cho khách.
  B0  đọc $920…$941, chụp màn 2
  B1  đổi chế độ (chạm nút chế độ, OK hộp báo): $925 (B5) và $928 (B8) phải đổi theo W40023 trong ≤ 3 s; đổi lại như cũ
  B2  ở RANG TỰ ĐỘNG chưa nạp hồ sơ: $923 (B3) = 1, nút START hiện ổ khoá; chạm START -> vùng nút không đổi (không bắt đầu mẻ)
  B3  chạm mục Cài đặt -> $940 = 1 trong ≤ 3 s, mục Cài đặt tối; chạm Vận hành -> $940 = 0, mục sáng lại
  B4  màn 23: $991 = 0 thì ô xác nhận là thẻ "Không có cảnh báo…", không có chữ đỏ
  B5  chụp các màn đợt G (10, 5, 14, 21) để soi bằng mắt
    $env:OTL_PANEL_MK = '<mật khẩu VNC>'   (nếu đã đổi)
    python kiem_panel_g.py   -> thu-nghiem/AP4/panel-G/*.png + ket-qua.json"""
import json, os, socket, struct, sys, time, warnings
from panel_mk import MK  # noqa: E402
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402

IP = '169.254.116.153'
L = K.L
RA = HERE + '/panel-G'
KQ = []
OK_HOP = (280, 336, 440, 406)                                     # nút OK hộp báo đổi chế độ (hộp 17 / 18 ở L['hop'], ui_g4d.O_GIUA)
THE_CB = (735, 59, 1013, 247)
ICON_START = (925, 428, 949, 452)


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def doc(n, so=1):
    """$n..$n+so-1 qua Modbus TCP FC3 (thanh ghi 0-based n)."""
    s = socket.create_connection((IP, 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 3, n, so))
    r = s.recv(512)
    s.close()
    return list(struct.unpack('>%dH' % so, r[9:9 + 2 * so]))


def guong():
    v = doc(920, 22)
    return {'$%d' % (920 + i): x for i, x in enumerate(v)}


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


class Panel:
    def __init__(self):
        self.c = api.connect('%s::5900' % IP, password=MK)

    def cham(self, h, cho=1.5):
        x, y = tam(h)
        self.c.mouseMove(int(x), int(y))
        self.c.mousePress(1)
        time.sleep(cho)

    def chup(self, ten):
        os.makedirs(RA, exist_ok=True)
        p = '%s/%s.png' % (RA, ten)
        self.c.captureScreen(p)
        return Image.open(p).convert('RGB')

    def tat(self):
        try:
            self.c.disconnect()
        except Exception:
            pass


def khac(a, b, hop, nguong=40):
    pa, pb = a.crop(hop).load(), b.crop(hop).load()
    w, h = hop[2] - hop[0], hop[3] - hop[1]
    return sum(1 for y in range(h) for x in range(w) if sum(abs(p - q) for p, q in zip(pa[x, y], pb[x, y])) > nguong)


def sang(im, hop):
    px = list(im.crop(hop).getdata())
    return sum(0.3 * r + 0.59 * g + 0.11 * b for r, g, b in px) / len(px)


def cho_doi(o, cu, giay=4.0):
    t = time.time()
    while time.time() - t < giay:
        v = doc(int(o[1:]))[0]
        if v != cu:
            return v, round(time.time() - t, 1)
        time.sleep(0.25)
    return doc(int(o[1:]))[0], None


def doi_che_do(P, ten):
    g0 = guong()
    P.cham(L['che-do'], cho=0.5)
    b5, t5 = cho_doi('$925', g0['$925'])
    b8, t8 = cho_doi('$928', g0['$928'])
    P.chup('%s_hop-bao' % ten)
    P.cham(OK_HOP, cho=1.5)
    kiem('%s: $925 (B5) %s -> %s sau %s s · $928 (B8) %s -> %s sau %s s' % (ten, g0['$925'], b5, t5, g0['$928'], b8, t8),
         b5 != g0['$925'] and b8 != g0['$928'] and b5 == b8)
    return b5


def main():
    P = Panel()
    try:
        P.cham(L['ve'], cho=2.0)                                   # về màn 2 (nếu đang ở màn phụ)
        g = guong()
        kiem('B0 đọc ô gương $920…$941: %s' % {k: v for k, v in g.items() if v}, True, g)
        P.chup('B0_man2')
        tu_dong = doi_che_do(P, 'B1a đổi chế độ')
        if tu_dong == 1:                                            # đang RANG TỰ ĐỘNG -> thử khoá START
            time.sleep(1.5)
            g = guong()
            a = P.chup('B2_truoc')
            kiem('B2 tự động chưa nạp: $923 (B3) = %s, $935 (B15 chưa nạp hồ sơ) = %s' % (g['$923'], g['$935']), g['$923'] == 1)
            P.cham(L['start'], cho=2.5)
            b = P.chup('B2_sau-cham-start')
            n = khac(a, b, L['start'])
            kiem('B2 chạm START khi khoá: vùng nút đổi %d điểm (0 = không bắt đầu mẻ)' % n, n < 30, n)
            if n >= 30:
                P.cham(L['start'], cho=2.5)                         # lỡ bắt đầu thì dừng ngay (board không tải)
                P.chup('B2_dung-lai')
        doi_che_do(P, 'B1b đổi lại chế độ')
        a = P.chup('B3_man2')
        P.cham(L['nav'][0], cho=0.5)
        v, t = cho_doi('$940', 0)
        b = P.chup('B3_man-cai-dat')
        kiem('B3 mở Cài đặt: $940 = %s sau %s s; mục Cài đặt sáng %.0f -> %.0f' % (v, t, sang(a, L['nav'][0]), sang(b, L['nav'][0])),
             v == 1 and sang(b, L['nav'][0]) < sang(a, L['nav'][0]) - 60)
        P.cham(L['ve'], cho=0.5)
        v, t = cho_doi('$940', 1)
        c = P.chup('B3_ve-man2')
        kiem('B3 về Vận hành: $940 = %s sau %s s; mục sáng lại %.0f' % (v, t, sang(c, L['nav'][0])), v == 0 and abs(sang(c, L['nav'][0]) - sang(a, L['nav'][0])) < 15)
        P.cham(L['nav'][2], cho=2.5)
        im = P.chup('B4_man23')
        co = doc(991)[0]
        do = sum(1 for r, gg, bb in im.crop(THE_CB).getdata() if r > 150 and gg < 90 and bb < 90)
        kiem('B4 màn 23: $991 = %s; ô xác nhận %s (điểm đỏ %d)' % (co, 'phủ' if do == 0 else 'lộ', do), (co == 0) == (do == 0), do)
        P.cham(L['cb.tab'][1], cho=2.5)
        P.chup('B5_man10')
        P.cham(L['ve'], cho=2.0)
        P.cham(L['nav'][0], cho=2.5)
        P.chup('B5_man1')
    finally:
        P.tat()
    json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA panel G: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)))


if __name__ == '__main__':
    main()
