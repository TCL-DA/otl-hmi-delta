# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): chạy MỘT MẺ như thật trên bàn — lái BT giả lập qua COM3 (thiết bị 48_RS485_RTU_BT_SIMU,
9600 baud, lệnh 1/2/5/9 tăng 0.1/0.2/0.5/1.0 °C, q/w/e/r giảm; đáp 'BT:xxx.xx'), không cần mở app BT Serial Tester.
Panel chạm qua VNC (giữ 0,3 s). Chế độ MANUAL, nhiệt nạp = 0 -> Start batch đi thẳng tới chờ Charge.

    python me_rang_that.py                 # đường dựng tay: preheat 200 -> Start -> Charge -> Drop ở 11:00
    python me_rang_that.py <mẻ.alog>       # BT theo ĐÚNG mẻ Artisan đã ghi (temp2, CHARGE -> DROP), thời gian thực
    python me_rang_that.py <mẻ.alog> tu_nap   # như trên nhưng đặt nhiệt nạp $M23 = BT charge của log: BT leo từ dưới lên,
                                            # firmware tự bật đồ thị sớm (charge − TREND_PRECHARGE_BAND) và TỰ Charge
"""
LOG_BOARD = 'C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/680dfc5b-f25f-4fa5-b4db-a97bb7d03005/tasks/bvhfcs2g1.output'
import ast
import re
import sys
import time

import serial

sys.stdout.reconfigure(encoding='utf-8')
import kiem_panel_g as k  # noqa: E402

COM, BAUD = 'COM3', 9600
NUT = {'start': (858, 406, 1016, 476), 'charge': (410, 522, 498, 592), 'drop': (512, 522, 600, 592)}
# (giây sau Charge, BT °C): TP ~1:15–1:40, Yellow 160 ~6:30, FCs 197 ~9:50, Drop 11:00
DUONG = [(0, 200), (20, 160), (45, 120), (75, 98), (100, 97), (150, 105), (210, 120), (270, 136), (330, 150),
         (390, 163), (450, 175), (510, 186), (560, 194), (590, 198), (630, 203), (660, 207)]
BUOC = [(1.0, b'9', b'r'), (0.5, b'5', b'e'), (0.2, b'2', b'w'), (0.1, b'1', b'q')]
RX = re.compile(rb'BT:(-?\d+\.\d+)')


class BT:
    def __init__(self):
        self.s = serial.Serial(COM, BAUD, timeout=0.05)
        time.sleep(2)
        self.s.reset_input_buffer()
        self.cur = None
        self.gui(b'1')
        self.gui(b'q')

    def gui(self, c):
        self.s.write(c)
        t = time.time()
        buf = b''
        while time.time() - t < 0.6:
            buf += self.s.read(64)
            m = RX.findall(buf)
            if m:
                self.cur = float(m[-1])
                return
        # không đáp: giữ số cũ

    def toi(self, dich, toi_da=12):
        """Đi về phía dich, tối đa toi_da lệnh / lần gọi (~2–4 °C/s)."""
        for _ in range(toi_da):
            d = dich - self.cur
            if abs(d) < 0.05:
                return
            for buoc, len_, xuong in BUOC:
                if abs(d) >= buoc - 1e-6:
                    self.gui(len_ if d > 0 else xuong)
                    break
            else:
                return


def dich_luc(t):
    for (t0, b0), (t1, b1) in zip(DUONG, DUONG[1:]):
        if t <= t1:
            return b0 + (b1 - b0) * (t - t0) / (t1 - t0)
    return DUONG[-1][1]


def nap_alog(f):
    """DUONG = (giây sau Charge, BT) từ log Artisan, lấy mẫu ~2 s, từ CHARGE tới DROP."""
    d = ast.literal_eval(open(f, encoding='utf-8', errors='replace').read())
    tx, bt, ti = d['timex'], d['temp2'], d['timeindex']
    c, dr = ti[0], ti[6]
    ra, t_cu = [], -9
    for i in range(c, dr + 1):
        t = tx[i] - tx[c]
        if t - t_cu >= 2 or i == dr:
            ra.append((round(t, 1), round(bt[i], 1)))
            t_cu = t
    return ra


SU_KIEN = []                                   # (giây sau Charge, $M, %): gas $M36, gió $M35, trống $M34
M_LOAI = {0: 35, 1: 34, 3: 36}                 # etypes Artisan: 0 Air, 1 Drum, 3 Burner


def nap_su_kien(f):
    d = ast.literal_eval(open(f, encoding='utf-8', errors='replace').read())
    tx, c = d['timex'], d['timeindex'][0]
    ra = []
    for i, ty, v, st in zip(d.get('specialevents', []), d.get('specialeventstype', []), d.get('specialeventsvalue', []),
                            d.get('specialeventsStrings', [])):
        if ty not in M_LOAI:
            continue
        m = re.match(r'Q(\d+)', st or '')
        pct = int(m.group(1)) if m else int(round((v - 1) * 10))
        ra.append((round(tx[i] - tx[c], 1), M_LOAI[ty], max(0, min(100, pct))))
    return sorted(ra)


def ghi_m(n, v):
    """Ghi $Mn qua Modbus TCP (FC6, thanh ghi 0-based 2000+n) — giống nút ± trên panel."""
    import socket
    import struct
    s = socket.create_connection((k.IP, 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 6, 2000 + n, v))
    s.recv(64)
    s.close()


def main():
    global DUONG
    if len(sys.argv) > 1:
        DUONG = nap_alog(sys.argv[1])
        SU_KIEN[:] = nap_su_kien(sys.argv[1])
        print('sự kiện gas/gió/trống: %d' % len(SU_KIEN), flush=True)
        print('hồ sơ %s: %d điểm, Charge %.1f °C, Drop %.1f °C ở %ds' % (sys.argv[1], len(DUONG), DUONG[0][1], DUONG[-1][1], DUONG[-1][0]), flush=True)
    bt = BT()
    p = k.Panel()

    def cham(ten):
        x, y = k.tam(NUT[ten])
        p.c.mouseMove(x, y)
        time.sleep(0.2)
        p.c.mouseDown(1)
        time.sleep(0.3)
        p.c.mouseUp(1)
        print(time.strftime('%H:%M:%S'), 'CHẠM', ten, flush=True)

    def g():
        try:
            return k.doc(942, 1)[0]
        except Exception as e:  # noqa: BLE001
            return 'loi %s' % e

    nap = DUONG[0][1]
    tu_nap = len(sys.argv) > 2 and sys.argv[2] == 'tu_nap'
    if tu_nap:
        ghi_m(23, int(round(nap * 10)))
        print(time.strftime('%H:%M:%S'), 'đặt nhiệt nạp $M23 = %.1f °C; BT đầu %.1f -> về 150 rồi leo' % (nap, bt.cur), flush=True)
        while abs(bt.cur - 150) > 0.05:
            bt.toi(150)
    else:
        print(time.strftime('%H:%M:%S'), 'BT đầu = %.1f -> preheat %.1f' % (bt.cur, nap), flush=True)
        while abs(bt.cur - nap) > 0.05:
            bt.toi(nap)
    print(time.strftime('%H:%M:%S'), 'preheat xong BT=%.1f $942=%s' % (bt.cur, g()), flush=True)
    ten = {34: 'trống', 35: 'gió', 36: 'gas'}
    dau = {}
    for t_ev, m, v in SU_KIEN:
        if t_ev <= 0:
            dau[m] = v
    for m, v in dau.items():
        ghi_m(m, v)
        print(time.strftime('%H:%M:%S'), 'đặt %s = %d %% (trước Charge)' % (ten[m], v), flush=True)
    con = [e for e in SU_KIEN if e[0] > 0]
    dh_truoc = tuple(k.doc(608, 2))             # đồng hồ rang trước Start (có thể còn số của mẻ trước)
    cham('start')
    if tu_nap:
        import os
        pos = os.path.getsize(LOG_BOARD)
        time.sleep(3)
        da_bao, t_len = False, time.time()
        while True:                # leo ~0,5 °C/s tới nhiệt nạp, giữ ở đó tới khi firmware tự Charge (STT 86)
            dich = min(nap, 150 + 0.5 * (time.time() - t_len))
            bt.toi(dich)
            g9 = g()
            if g9 == 1 and not da_bao:
                print(time.strftime('%H:%M:%S'), 'ĐỒ THỊ TỰ BẬT SỚM ở BT=%.1f (nạp %.1f)' % (bt.cur, nap), flush=True)
                p.chup('that_0_som')
                da_bao = True
            with open(LOG_BOARD, encoding='utf-8', errors='replace') as f:
                f.seek(pos)
                moi = f.read()
            # L48: board bản giao khách enDebug = 0 -> không còn log 'STT=86'; nhận Charge qua đồng hồ rang $608:$609 (Modbus TCP)
            ph, gy = k.doc(608, 2)
            if 'STT=86' in moi or (0 < ph * 60 + gy < 60 and (ph, gy) != dh_truoc):
                print(time.strftime('%H:%M:%S'), 'FIRMWARE TỰ CHARGE ở BT=%.1f' % bt.cur, flush=True)
                break
            if 'GASFAIL' in moi or 'WAITGAS timeout' in moi or time.time() - t_len > 300:
                print(time.strftime('%H:%M:%S'), 'DỪNG: không tự Charge được', flush=True)
                p.tat()
                return
            time.sleep(0.5)
    else:
        for _ in range(12):            # giữ BT nạp trong lúc chờ
            bt.toi(nap)
            time.sleep(0.5)
        p.chup('that_0_start')
        cham('charge')
    t0 = time.time()
    moc = 0
    while True:
        t = time.time() - t0
        if t >= DUONG[-1][0]:
            break
        bt.toi(dich_luc(t))
        while con and con[0][0] <= t:
            t_ev, m, v = con.pop(0)
            ghi_m(m, v)
            print(time.strftime('%H:%M:%S'), 't=%3ds %s -> %d %%' % (t_ev, ten[m], v), flush=True)
        if t >= moc:
            p.chup('that_%02d' % (moc // 60))
            print(time.strftime('%H:%M:%S'), 't=%3ds BT=%.1f dich=%.1f $942=%s' % (t, bt.cur, dich_luc(t), g()), flush=True)
            moc += 60
        time.sleep(0.3)
    cham('drop')
    for i in range(3):
        time.sleep(1)
        print(time.strftime('%H:%M:%S'), 'sau Drop +%ds $942=%s' % (i + 1, g()), flush=True)
    p.chup('that_drop')
    t1 = time.time()               # sau xả: hạ BT dần như hạt ra khỏi trống
    while time.time() - t1 < 60:
        bt.toi(max(150, DUONG[-1][1] - (time.time() - t1)))
        time.sleep(0.5)
    p.chup('that_drop60')
    print(time.strftime('%H:%M:%S'), 'XONG. BT=%.1f $942=%s' % (bt.cur, g()), flush=True)
    p.tat()
    bt.s.close()


if __name__ == '__main__':
    main()
