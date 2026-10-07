# -*- coding: utf-8 -*-
"""Phiếu thử xưởng AP4I (soạn 08/10/2026 đêm): CHỈ ĐỌC panel thật qua Modbus TCP 502 — không chạm, không ghi.

    python kiem_panel_i.py lua          # bước 2: Lua có chạy không ($515: 1 có pcall / 2 không; $509 trạng thái thẻ nhớ)
    python kiem_panel_i.py theo [giây]  # bước 4: theo dõi trong lúc rang — cờ đồ thị, cấp giãn, mốc, RoR max (mặc định 1200 s)
    python kiem_panel_i.py chup         # đọc một lần mọi ô, in bảng

Panel: biến môi trường OTL_PANEL_IP (mặc định 169.254.116.153). Ghi nhật ký vào panel-I/<giờ>.csv để soi lại.
"""
import csv
import os
import socket
import struct
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
IP = os.environ.get('OTL_PANEL_IP', '169.254.116.153')
HERE = os.path.dirname(os.path.abspath(__file__))
RA = os.path.join(HERE, 'panel-I')
O = {'lua_pcall': 515, 'the_nho': 509, 'co_do_thi': 942, 'zoom_bit': 944, 'xoa_do_thi': 945, 'cap_ap': 946,
     'nhip_giu': 947, 'dem_nhip': 948, 'cap_dich': 949, 'BT': 601, 'ET': 602, 'max_ror': 610, 'max_ror_s': 611,
     'moc_BT': 612, 'ma_moc': 614, 'giay_moc': 616, 'stt': 626}
TEN_THE_NHO = {0: 'chưa xong', 1: 'được', 2: 'lỗi'}


class Doc:
    def __init__(self):
        self.s, self.tid = None, 0

    def mot(self, dc):
        for _ in range(2):
            try:
                if self.s is None:
                    self.s = socket.create_connection((IP, 502), 3)
                self.tid = (self.tid + 1) & 0xFFFF
                self.s.sendall(struct.pack('>HHHBBHH', self.tid, 0, 6, 1, 3, dc, 1))
                r = self.s.recv(64)
                return struct.unpack('>H', r[9:11])[0]
            except OSError:
                self.s = None
        return None

    def tat_ca(self):
        return {k: self.mot(v) for k, v in O.items()}


def s16(v):
    return v - 65536 if v is not None and v >= 32768 else v


def lua(d):
    v = d.tat_ca()
    if v['lua_pcall'] is None:
        print('LOI không đọc được panel %s:502 — kiểm cáp / IP' % IP)
        return False
    print('$515 = %s  (1 = có pcall, 2 = không có pcall; 0 = Lua CHƯA chạy qua phần đầu)' % v['lua_pcall'])
    print('$509 = %s  (thẻ nhớ: %s)' % (v['the_nho'], TEN_THE_NHO.get(v['the_nho'], '?')))
    dat = v['lua_pcall'] in (1, 2)
    print('DAT Lua đang chạy' if dat else 'LOI Lua chưa chạy — chụp màn tìm hộp "Lua run error", KHÔNG phát hành AP4I')
    return dat


def theo(d, giay):
    os.makedirs(RA, exist_ok=True)
    f = os.path.join(RA, time.strftime('%y%m%d_%H%M%S') + '.csv')
    cu, moc, cap = {}, [], []
    with open(f, 'w', newline='', encoding='utf-8-sig') as fo:
        w = csv.writer(fo)
        w.writerow(['gio'] + list(O))
        t0 = time.time()
        while time.time() - t0 < giay:
            v = d.tat_ca()
            w.writerow([time.strftime('%H:%M:%S')] + [v[k] for k in O])
            fo.flush()
            if v['ma_moc'] and v['ma_moc'] != cu.get('ma_moc'):
                moc.append((time.strftime('%H:%M:%S'), v['ma_moc'], s16(v['moc_BT']) / 10 if v['moc_BT'] else None, v['giay_moc']))
                print('MỐC %s: mã %s, BT %s, giây %s' % moc[-1])
            if v['cap_ap'] != cu.get('cap_ap'):
                cap.append((time.strftime('%H:%M:%S'), v['cap_ap']))
                print('CẤP ĐỒ THỊ -> %s (1 = 11,7 / 2 = 17,5 / 3 = 35 phút; 0 = gốc)' % v['cap_ap'])
            if v['co_do_thi'] != cu.get('co_do_thi'):
                print('CỜ ĐỒ THỊ $942 -> %s lúc %s' % (v['co_do_thi'], time.strftime('%H:%M:%S')))
            cu = v
            time.sleep(0.5)
    print('\nMốc thấy được: %d %s' % (len(moc), [m[1] for m in moc]))
    print('Đạt khi: đủ 5 mốc 1..5, giây mốc tăng dần, Drop có giây > 0 (lỗi Lua 07/10: Drop = 0 ở thẻ nhớ).')
    print('Nhật ký: %s' % f)


def chup(d):
    for k, v in d.tat_ca().items():
        print('%-11s $%-4s = %s' % (k, O[k], v))


if __name__ == '__main__':
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'chup'
    d = Doc()
    if lenh == 'lua':
        sys.exit(0 if lua(d) else 1)
    elif lenh == 'theo':
        theo(d, int(sys.argv[2]) if len(sys.argv) > 2 else 1200)
    else:
        chup(d)
