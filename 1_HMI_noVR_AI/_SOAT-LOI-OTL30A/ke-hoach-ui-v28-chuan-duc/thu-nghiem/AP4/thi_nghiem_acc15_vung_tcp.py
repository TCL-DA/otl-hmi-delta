# -*- coding: utf-8 -*-
"""08/10/2026 — gói R0, T-ACC-15: thu hẹp bảng Modbus TCP 502 của panel còn đúng vùng web 6081 cần, trên BẢN SAO AP4I.
Bảng nối tiếp cho board (Modbus_COM_Server) KHÔNG đụng. CHỈ ĐO trên HMIApp.

Vùng web 6081 dùng (kê từ 112_Quanly/noVNC: panel_web.py, su_kien.py — 08/10):
    đọc  $300..$399  (Lua chép đoạn EM0 ra đây, ≤ 100 word)          FC3
    đọc/ghi $500..$515 (ô yêu cầu đọc thẻ nhớ $500..$503 + trạng thái Lua $504..$515)  FC3 / FC16
    đọc  $600..$626  (macro đồng hồ chép số liệu board; $626 mã sự kiện)              FC3
    đọc  $M32        (kg nạp đặt, báo cáo mẫu)                                       FC3 thanh ghi 2032
  T-ACC15a: 4 dòng, cả 4 kiểu word (DataMode 4) — chắc chắn chạy.
  T-ACC15b: dòng chỉ đọc thử DataMode 3 — xem Delta có kiểu "thanh ghi chỉ đọc" không (FC4 đọc được, ghi bị từ chối).
    python thi_nghiem_acc15_vung_tcp.py dung | do a | do b"""
import json
import os
import socket
import struct
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
BAN = {'a': HERE + '/nap/T-ACC15a.dpa', 'b': HERE + '/nap/T-ACC15b.dpa'}
RA = HERE + '/kiem-H/acc15'
#        kiểu (a, b)  StartAddr  Length  MemAddr
DONG = [((4, 3), 301, 100, '$300'),
        ((4, 4), 501, 16, '$500'),
        ((4, 3), 601, 27, '$600'),
        ((4, 3), 2033, 1, '$M32')]


def dung():
    for ki, ra in BAN.items():
        kit = K.Kit28(src=SRC, kiem_nguon=False)
        kit.flush()
        a, b = W._sec(kit.ini, 'Modbus_TCP_Server')
        sec = kit.ini[a:b]
        for i, (kieu, st, n, mem) in enumerate(DONG, 1):
            k = '%03d' % i
            if W.getk(sec, 'DataMode' + k) == '':
                raise SystemExit('không có dòng %s' % k)
            for khoa, v in (('DataMode', kieu[0 if ki == 'a' else 1]), ('StartAddr', st), ('Length', n), ('MemAddr', mem)):
                sec = W.setk(sec, khoa + k, v)
        kit.ini = kit.ini[:a] + sec + kit.ini[b:]
        o, h = kit.save(ra)
        print('T-ACC15%s ->' % ki, os.path.basename(o), h)


class Mb:
    """Modbus TCP thô: trả (danh sách giá trị | True) khi được, ('ngoai_le', mã) khi panel từ chối, None khi mất kết nối."""
    def __init__(self, ip='127.0.0.1'):
        self.s = socket.create_connection((ip, 502), 3)
        self.tid = 0

    def _hoi(self, pdu):
        self.tid += 1
        self.s.sendall(struct.pack('>HHHB', self.tid, 0, len(pdu) + 1, 1) + pdu)
        r = b''
        t = time.time()
        while len(r) < 9 and time.time() - t < 3:
            r += self.s.recv(512)
        if len(r) < 9:
            return None
        fc = r[7]
        if fc & 0x80:
            return ('ngoai_le', r[8])
        return r

    def doc(self, fc, dau, so):
        r = self._hoi(struct.pack('>BHH', fc, dau, so))
        if r is None or isinstance(r, tuple):
            return r
        while len(r) < 9 + 2 * so:
            r += self.s.recv(512)
        return list(struct.unpack('>%dH' % so, r[9:9 + 2 * so]))

    def ghi(self, dau, vals):
        n = len(vals)
        r = self._hoi(struct.pack('>BHHB', 16, dau, n, 2 * n) + struct.pack('>%dH' % n, *vals))
        return r if r is None or isinstance(r, tuple) else True

    def goc(self):
        """Z40 (10/10/2026): địa chỉ đầu KHỐI số liệu nội bộ của bản HMI đang chạy. Bản từ ZOOM51 dời khối $600..$699 sang
        $820..$919 (board ghi đè $600..$809) và ghi ô đánh dấu $819 = 820; bản cũ: $819 = 0 hoặc ngoại lệ Modbus -> 600."""
        if getattr(self, '_goc', None) is None:
            r = self.doc(3, 819, 1)
            self._goc = 820 if (isinstance(r, list) and r[0] == 820) else 600
        return self._goc

    def o(self, n):
        """Địa chỉ THẬT của ô gốc n (viết theo khối cũ 600..699) trên bản HMI đang chạy; ô ngoài khối trả nguyên."""
        return n + self.goc() - 600 if 600 <= n <= 699 else n

    def ghi_coil(self, dau, on):
        r = self._hoi(struct.pack('>BHH', 5, dau, 0xFF00 if on else 0))
        return r if r is None or isinstance(r, tuple) else True


def do(ki):
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    ra = RA + ki
    os.makedirs(ra, exist_ok=True)
    b = KB.t_exact.dpa_build(BAN[ki])
    kq = {'ban': os.path.basename(BAN[ki])}
    if not b.get('build'):
        kq['dich'] = str(b)[:400]
        json.dump(kq, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        raise SystemExit('dịch lỗi %s' % str(b)[:400])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        time.sleep(3.0)
        m = Mb()
        fc_doc = 3 if ki == 'a' else 4
        kq['web_can'] = {
            'doc $600x17': m.doc(fc_doc, 600, 17),
            'doc $626': m.doc(fc_doc, 626, 1),
            'doc $300x10': m.doc(fc_doc, 300, 10),
            'doc $M32': m.doc(fc_doc, 2032, 1),
            'doc $506x9 (FC3)': m.doc(3, 506, 9),
            'ghi $501..$503': m.ghi(501, [0, 0, 1]),
            'doc lai $501..$503': m.doc(3, 501, 3),
        }
        kq['phai_bi_chan'] = {
            'ghi $M28 (max gas)': m.ghi(2028, [100]),
            'ghi $M22 (lam nguoi)': m.ghi(2022, [1]),
            'doc $M0x40 (quay_man_hinh)': m.doc(3, 2000, 40),
            'doc $0x10': m.doc(3, 0, 10),
            'ghi coil 1 ($2000.0)': m.ghi_coil(0, True),
            'ghi coil 1025 ($M200.0)': m.ghi_coil(1024, True),
            'ghi $600 (so lieu)': m.ghi(600, [1234]),
            'doc $600 bang FC3' if ki == 'b' else 'doc $600 bang FC4': m.doc(3 if ki == 'b' else 4, 600, 1),
        }
        C.chup(ra, '0_khoi_dong')
    finally:
        C.tat()
    json.dump(kq, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(kq, ensure_ascii=False, default=str))


if __name__ == '__main__':
    if sys.argv[1] == 'dung':
        dung()
    else:
        do(sys.argv[2])
