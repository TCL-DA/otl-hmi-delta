# -*- coding: utf-8 -*-
"""L44 (06/10/2026, chủ máy: "nạp màn hình qua dây mạng đi" — panel dự phòng ở xưởng 169.254.116.153, board trên bàn không tải).
Điều khiển DIAScreen 1.8 KHÔNG bằng phím / chuột hệ thống (feedback_khong_tu_bam_chuot_phim): chỉ WM_COMMAND vào cửa sổ chính +
BM_CLICK / WM_SETTEXT vào đúng điều khiển của hộp thoại Win32. Từng bước, mỗi bước chụp PrintWindow mọi cửa sổ của DIAScreen.

    python nap_panel.py mang <file.dpa> [ip] [--thu]   # ⭐ MỘT LỆNH nạp qua dây mạng (~1-2 phút) — mcp-dpa/emu/dia_download.py
                                                       #   (--thu: dò thấy panel rồi Close, không nạp). Dùng lệnh này trước.
    python nap_panel.py mo <file.dpa>       # mở project, chờ nạp xong
    python nap_panel.py tai                 # gửi ID_DOWNLOAD (50068) vào DIAScreen đang mở
    python nap_panel.py xem [nhan]          # liệt kê cửa sổ / hộp thoại + điều khiển, chụp ảnh -> nap/<nhan>_*.png
    python nap_panel.py bam <hwnd>          # BM_CLICK vào đúng nút (hwnd lấy từ 'xem')
    python nap_panel.py go <hwnd> <chuoi>   # WM_SETTEXT vào đúng ô Edit
"""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import dia_compile as DC  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
RA = HERE + '/nap'
ID_DOWNLOAD = 50068
WM_SETTEXT = 0x000C
u32, g32 = ctypes.windll.user32, ctypes.windll.gdi32


def chup(h, ten):
    """PrintWindow(hwnd, 2) -> png (không đưa cửa sổ lên trước, không bấm)."""
    from PIL import Image
    r = wt.RECT()
    u32.GetWindowRect(h, ctypes.byref(r))
    w, hh = r.right - r.left, r.bottom - r.top
    if w <= 0 or hh <= 0:
        return None
    dc = u32.GetWindowDC(h)
    mdc = g32.CreateCompatibleDC(dc)
    bmp = g32.CreateCompatibleBitmap(dc, w, hh)
    g32.SelectObject(mdc, bmp)
    u32.PrintWindow(h, mdc, 2)

    class BMI(ctypes.Structure):
        _fields_ = [('biSize', wt.DWORD), ('biWidth', ctypes.c_long), ('biHeight', ctypes.c_long), ('biPlanes', wt.WORD),
                    ('biBitCount', wt.WORD), ('biCompression', wt.DWORD), ('biSizeImage', wt.DWORD), ('a', ctypes.c_long),
                    ('b', ctypes.c_long), ('c', wt.DWORD), ('d', wt.DWORD)]
    bi = BMI(ctypes.sizeof(BMI), w, -hh, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * hh * 4)
    g32.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    g32.DeleteObject(bmp)
    g32.DeleteDC(mdc)
    u32.ReleaseDC(h, dc)
    os.makedirs(RA, exist_ok=True)
    p = '%s/%s.png' % (RA, ten)
    Image.frombuffer('RGBA', (w, hh), buf, 'raw', 'BGRA', 0, 1).convert('RGB').save(p)
    return p


def pid1():
    p = DC.dia_pids()
    if len(p) != 1:
        raise SystemExit('cần đúng 1 DIAScreen, thấy %d' % len(p))
    return p[0]


def xem(nhan='xem'):
    pid = pid1()
    for n, (h, c, t) in enumerate(DC.top_windows(pid)):
        print('CỬA SỔ %d hwnd=%d lớp=%s tiêu đề=%r' % (n, h, c, t))
        if c == '#32770' or n < 6:
            for ch, cc, ct in DC.children(h):
                if cc in ('Button', 'Edit', 'Static', 'ComboBox', 'SysIPAddress32', 'msctls_progress32') and (ct or cc != 'Static'):
                    print('    %-18s hwnd=%-9d %r' % (cc, ch, ct))
        p = chup(h, '%s_%d' % (nhan, n))
        print('    ảnh:', p)


def mo(dpa):
    if DC.dia_pids():
        raise SystemExit('đang có DIAScreen chạy — luật: chỉ 1 DIAScreen')
    proc = subprocess.Popen([DC.DIA_EXE, os.path.abspath(dpa)])
    t0 = time.time()
    while time.time() - t0 < 600:
        for h, t, texts, buttons in DC.dialogs(proc.pid):
            print('  hộp thoại khi nạp: %r %r %r' % (t, texts, [b[1] for b in buttons]))
            if DC.click_button(buttons, 'No', 'Không', 'Cancel'):
                print('  -> bấm No/Cancel')
        if DC.loaded_window(proc.pid):
            print('đã mở project sau %.0f s' % (time.time() - t0))
            return
        time.sleep(1)
    raise SystemExit('chưa mở xong sau 600 s')


if __name__ == '__main__':
    lenh = sys.argv[1]
    if lenh == 'mo':
        mo(sys.argv[2])
    elif lenh == 'mang':
        import dia_download
        a = [x for x in sys.argv[2:] if not x.startswith('--')]
        ip = a[1] if len(a) > 1 else dia_download.IP_MAC_DINH
        kq = dia_download.nap_mang(os.path.abspath(a[0]), ip, thu='--thu' in sys.argv)
        print(kq)
        # 14/10: nạp xong panel ở MÀN KHOÁ — chủ máy phải nhắc "sao không đăng nhập vô đi kìa". Tự đăng nhập + về màn rang
        # (chỉ được khi bảng Modbus TCP của bản vừa nạp cho ghi; bản giao khách đóng ghi -> báo để người đăng nhập tay).
        if kq.get('nap'):
            sys.path.insert(0, 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools')
            try:
                from hong_qua_panel import Panel
                print('dang nhap -> man', Panel(ip).dang_nhap())
            except Exception as e:  # noqa: BLE001 — báo rõ, không im lặng
                print('KHONG tu dang nhap duoc (%s) — dang nhap tay tren panel' % e)
    elif lenh == 'tai':
        main = DC.loaded_window(pid1())
        if not main:
            raise SystemExit('project chưa mở')
        u32.PostMessageW(main, DC.WM_COMMAND, ID_DOWNLOAD, 0)
        print('đã gửi ID_DOWNLOAD')
    elif lenh == 'xem':
        xem(sys.argv[2] if len(sys.argv) > 2 else 'xem')
    elif lenh == 'bam':
        u32.PostMessageW(int(sys.argv[2]), DC.BM_CLICK, 0, 0)
        print('đã BM_CLICK', sys.argv[2])
    elif lenh == 'go':
        u32.SendMessageW(int(sys.argv[2]), WM_SETTEXT, 0, ctypes.c_wchar_p(sys.argv[3]))
        print('đã WM_SETTEXT', sys.argv[2], repr(sys.argv[3]))
