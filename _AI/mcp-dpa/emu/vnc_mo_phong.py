# -*- coding: utf-8 -*-
"""Máy chủ VNC (RFB 3.3 / 3.7 / 3.8) tối giản cho BỘ MÔ PHỎNG HMIApp.

Để làm gì: web 6081 (và bản web thử 6092) hiện màn panel ở khung giữa bằng noVNC nối VNC của panel thật. Bộ mô phỏng không
có VNC nên khung đó báo "Mất kết nối màn panel". Chạy file này cạnh bộ mô phỏng thì web xem và BẤM được máy ảo y như panel
thật — rang thử qua web ở nhà, không cần panel.

    python vnc_mo_phong.py [cổng, mặc định 5900]

  · hình   = PrintWindow vào cửa sổ "Delta … Emulator" (otl_emu._capture), 1024 × 600, gửi phần ĐỔI so với lần gửi trước
             (mã hoá Raw — noVNC nào cũng nhận)
  · chuột  = PostMessage WM_LBUTTONDOWN / MOUSEMOVE / LBUTTONUP vào đúng cửa sổ đó: nhấn giữ bao lâu thì máy ảo thấy bấy lâu
             (nút giữ 1 giây dùng được); không chiếm chuột thật của máy tính
  · không mật khẩu (kiểu xác thực None) và chỉ nghe 127.0.0.1 — đây là công cụ thử trên chính máy này, không mở ra mạng
Bật / tắt bộ mô phỏng lúc nào cũng được: máy chủ tự tìm lại cửa sổ; chưa có cửa sổ thì gửi màn đen."""
import ctypes
import os
import socket
import struct
import sys
import threading
import time
from ctypes import wintypes as wt

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import otl_emu as OE  # noqa: E402

user32 = OE.user32
RONG, CAO = 1024, 600
CHU_KY_CHUP = 0.12                    # giây giữa hai lần chụp cửa sổ (~8 hình / giây)
WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON = 0x0200, 0x0201, 0x0202, 0x0001
TEN = b'OTL HMIApp (mo phong)'


def tim_cua_so():
    """Cửa sổ chính của bộ mô phỏng: tiêu đề có 'Delta' + 'Emulator', vùng client đủ lớn."""
    ra = []

    def cb(h, _):
        if user32.IsWindowVisible(h):
            n = user32.GetWindowTextLengthW(h)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(h, buf, n + 1)
            if 'Emulator' in buf.value and 'Delta' in buf.value:
                cr = wt.RECT()
                user32.GetClientRect(h, ctypes.byref(cr))
                if cr.right >= 320 and cr.bottom >= 200:
                    ra.append(h)
        return True

    user32.EnumWindows(OE._EnumProc(cb), 0)
    return ra[0] if ra else None


class ManHinh:
    """Luồng chụp cửa sổ bộ mô phỏng; self.anh = mảng RGB CAO × RONG × 3 mới nhất, self.so tăng mỗi lần hình đổi."""
    def __init__(self):
        self.khoa = threading.Lock()
        self.anh = np.zeros((CAO, RONG, 3), np.uint8)
        self.so = 0
        self.hwnd = None

    def chay(self):
        while True:
            try:
                if not self.hwnd or not user32.IsWindow(self.hwnd):
                    self.hwnd = tim_cua_so()
                if self.hwnd:
                    im = OE._capture(self.hwnd)
                    if im.size != (RONG, CAO):
                        im = im.resize((RONG, CAO))
                    a = np.asarray(im, dtype=np.uint8)
                else:
                    a = np.zeros((CAO, RONG, 3), np.uint8)
                with self.khoa:
                    if not np.array_equal(a, self.anh):
                        self.anh = a
                        self.so += 1
            except Exception:  # noqa: BLE001 — cửa sổ vừa đóng giữa lúc chụp: thử lại ở nhịp sau
                self.hwnd = None
            time.sleep(CHU_KY_CHUP)


def doc(c, n):
    b = b''
    while len(b) < n:
        k = c.recv(n - len(b))
        if not k:
            raise ConnectionError('đóng kết nối')
        b += k
    return b


def diem_anh(a, pf):
    """Mảng RGB (h × w × 3) -> byte điểm ảnh theo định dạng client yêu cầu (SetPixelFormat, màu thật 8 / 16 / 32 bit)."""
    bpp, be, rmax, gmax, bmax, rs, gs, bs = pf
    r, g, b = (a[..., i].astype(np.uint32) for i in range(3))
    if (rmax, gmax, bmax) != (255, 255, 255):
        r, g, b = r * rmax // 255, g * gmax // 255, b * bmax // 255
    v = (r << rs) | (g << gs) | (b << bs)
    kieu = {8: 'u1', 16: 'u2', 32: 'u4'}[bpp]
    return v.astype(('>' if be else '<') + kieu).tobytes()


def chuot(mh, st, mat_na, x, y):
    """Chỉ chuyển nút TRÁI: nhấn -> DOWN, kéo khi đang nhấn -> MOVE, nhả -> UP (rê chuột không nhấn thì bỏ)."""
    h = mh.hwnd
    if not h:
        return
    lp = (min(y, CAO - 1) & 0xFFFF) << 16 | (min(x, RONG - 1) & 0xFFFF)
    trai = bool(mat_na & 1)
    if trai and not st['nhan']:
        user32.PostMessageW(h, WM_MOUSEMOVE, 0, lp)
        user32.PostMessageW(h, WM_LBUTTONDOWN, MK_LBUTTON, lp)
    elif trai:
        user32.PostMessageW(h, WM_MOUSEMOVE, MK_LBUTTON, lp)
    elif st['nhan']:
        user32.PostMessageW(h, WM_LBUTTONUP, 0, lp)
    st['nhan'], st['lp'] = trai, lp


def doc_lenh(c, st, mh):
    """Luồng đọc gói của client (RFB 7.5)."""
    try:
        while True:
            loai = doc(c, 1)[0]
            if loai == 0:                                             # SetPixelFormat
                bpp, _depth, be, mau_that, rmax, gmax, bmax, rs, gs, bs = struct.unpack('>BBBBHHHBBB', doc(c, 19)[3:16])
                if mau_that and bpp in (8, 16, 32):
                    st['pf'] = (bpp, be, rmax, gmax, bmax, rs, gs, bs)
            elif loai == 2:                                           # SetEncodings — luôn gửi Raw
                doc(c, 4 * struct.unpack('>xH', doc(c, 3))[0])
            elif loai == 3:                                           # FramebufferUpdateRequest
                st['yc'] = struct.unpack('>BHHHH', doc(c, 9))
            elif loai == 4:                                           # KeyEvent — màn cảm ứng không có phím
                doc(c, 7)
            elif loai == 5:                                           # PointerEvent
                mat_na, x, y = struct.unpack('>BHH', doc(c, 5))
                chuot(mh, st, mat_na, x, y)
            elif loai == 6:                                           # ClientCutText
                doc(c, struct.unpack('>3xI', doc(c, 7))[0])
            else:
                break
    except (OSError, ConnectionError, struct.error):
        pass
    st['dong'] = True


def phuc_vu(c, dia_chi, mh):
    st = {'pf': (32, 0, 255, 255, 255, 16, 8, 0), 'yc': None, 'dong': False, 'nhan': False, 'lp': 0}
    try:
        c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        c.sendall(b'RFB 003.008\n')
        phu = int(doc(c, 12)[8:11])
        if phu >= 7:
            c.sendall(b'\x01\x01')                                    # một kiểu xác thực: None
            doc(c, 1)
            if phu >= 8:
                c.sendall(struct.pack('>I', 0))                       # SecurityResult = OK
        else:
            c.sendall(struct.pack('>I', 1))
        doc(c, 1)                                                     # ClientInit
        c.sendall(struct.pack('>HHBBBBHHHBBB3xI', RONG, CAO, 32, 24, 0, 1, 255, 255, 255, 16, 8, 0, len(TEN)) + TEN)
        threading.Thread(target=doc_lenh, args=(c, st, mh), daemon=True).start()
        da_gui, so_gui = None, -1
        while not st['dong']:
            yc = st['yc']
            if yc is None or (yc[0] and da_gui is not None and mh.so == so_gui):
                time.sleep(0.02)                                      # chưa ai xin hình, hoặc hình chưa đổi
                continue
            with mh.khoa:
                a, so = mh.anh, mh.so
            x0, y0, x1, y1 = 0, 0, RONG, CAO
            if yc[0] and da_gui is not None:                          # xin phần đổi: gửi hộp bao vùng khác nhau
                khac = np.any(a != da_gui, axis=2)
                hang, cot = np.where(khac.any(axis=1))[0], np.where(khac.any(axis=0))[0]
                if not len(hang):
                    so_gui = so
                    continue
                x0, y0, x1, y1 = int(cot[0]), int(hang[0]), int(cot[-1]) + 1, int(hang[-1]) + 1
            st['yc'] = None
            c.sendall(struct.pack('>BxH', 0, 1) + struct.pack('>HHHHi', x0, y0, x1 - x0, y1 - y0, 0)
                      + diem_anh(a[y0:y1, x0:x1], st['pf']))
            da_gui, so_gui = a, so
    except (OSError, ConnectionError, ValueError):
        pass
    finally:
        if st['nhan'] and mh.hwnd:                                    # rớt giữa lúc đang nhấn: nhả nút, không để máy ảo kẹt nút
            user32.PostMessageW(mh.hwnd, WM_LBUTTONUP, 0, st['lp'])
        try:
            c.close()
        except OSError:
            pass
        print(time.strftime('%H:%M:%S'), 'ngắt', dia_chi, flush=True)


def main():
    cong = int(sys.argv[1]) if len(sys.argv) > 1 else 5900
    mh = ManHinh()
    threading.Thread(target=mh.chay, daemon=True).start()
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', cong))
    s.listen(8)
    print(time.strftime('%H:%M:%S'), 'VNC mô phỏng nghe 127.0.0.1:%d' % cong, flush=True)
    while True:
        c, dia_chi = s.accept()
        print(time.strftime('%H:%M:%S'), 'nối', dia_chi, flush=True)
        threading.Thread(target=phuc_vu, args=(c, dia_chi, mh), daemon=True).start()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
