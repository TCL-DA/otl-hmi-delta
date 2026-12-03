"""NẠP HMI KÍN — DIAScreen chạy nhưng mọi cửa sổ của nó bị đẩy RA NGOÀI vùng màn hình ngay khi hiện (22/11/2026).

Chủ máy 22/11/2026: "tìm cách nạp mà ko cần mở dia screen" — cửa sổ DIAScreen không được bật lên màn hình đang dùng.
- Desktop ẩn (CreateDesktopW, xem nap_an.py) KHÔNG dùng được: DIAScreen 1.9 sập liên tục '0xC0000090' (lỗi số thực)
  vì desktop đó không có màn hiển thị.
- Cách này: móc sự kiện cửa sổ toàn hệ thống (SetWinEventHook, WINEVENT_OUTOFCONTEXT — không tiêm DLL, không phím/chuột):
  cửa sổ gốc nào thuộc tiến trình DIAScreen.exe vừa tạo / hiện / dời về trong màn hình thì SetWindowPos về GÓC DƯỚI-PHẢI,
  chỉ chừa 1 điểm ảnh chạm màn (dưới thanh tác vụ), SWP_NOACTIVATE. ⛔ Đẩy hẳn ra ngoài (-30000) thì DIAScreen sập 0xC0000090
  y như desktop ẩn (đo 22/11). DIAScreen vẫn có màn hiển thị thật nên không sập; UI Automation + PostMessage của dia_download
  vẫn chạy với cửa sổ ngoài màn hình. Tiến trình nền không được giành tiêu điểm (foreground lock) ⇒ không cướp phím.
- Còn lại: có thể loé 1 khung hình lúc cửa sổ vừa hiện; nút trên thanh tác vụ vẫn có trong lúc chạy.

Dùng:  python nap_kin.py <file.dpa> [ip] [--thu] [--nang_fw]      (tham số như dia_download.py)
LUẬT: chỉ nạp khi chủ máy BẢO nạp; --nang_fw chỉ khi chủ máy cho nâng firmware panel.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dia_download as N  # noqa: E402

XA = -30000
EVENT_OBJECT_CREATE, EVENT_OBJECT_SHOW, EVENT_OBJECT_LOCATIONCHANGE = 0x8000, 0x8002, 0x800B
OBJID_WINDOW, WINEVENT_OUTOFCONTEXT, WINEVENT_SKIPOWNPROCESS = 0, 0x0000, 0x0002
SWP_NOSIZE, SWP_NOZORDER, SWP_NOACTIVATE, SWP_NOOWNERZORDER = 0x0001, 0x0004, 0x0010, 0x0200
GA_ROOT, WM_QUIT = 2, 0x0012
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

u32 = ctypes.WinDLL("user32", use_last_error=True)
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
WinEventProc = ctypes.WINFUNCTYPE(None, wt.HANDLE, wt.DWORD, wt.HWND, wt.LONG, wt.LONG, wt.DWORD, wt.DWORD)
u32.SetWinEventHook.restype = wt.HANDLE
u32.SetWinEventHook.argtypes = [wt.DWORD, wt.DWORD, wt.HMODULE, WinEventProc, wt.DWORD, wt.DWORD, wt.DWORD]
u32.UnhookWinEvent.argtypes = [wt.HANDLE]
u32.GetAncestor.restype = wt.HWND
u32.GetAncestor.argtypes = [wt.HWND, wt.UINT]
u32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
u32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
u32.MonitorFromRect.restype = wt.HANDLE
u32.MonitorFromRect.argtypes = [ctypes.POINTER(wt.RECT), wt.DWORD]
u32.PostThreadMessageW.argtypes = [wt.DWORD, wt.UINT, wt.WPARAM, wt.LPARAM]
k32.OpenProcess.restype = wt.HANDLE
k32.QueryFullProcessImageNameW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPWSTR, ctypes.POINTER(wt.DWORD)]

_ten_pid: dict[int, bool] = {}
DA_DOI: list[str] = []          # nhật ký cửa sổ đã đẩy ra ngoài (chẩn đoán)


def _la_dia(pid):
    if pid not in _ten_pid:
        h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        ten = ""
        if h:
            b = ctypes.create_unicode_buffer(520)
            n = wt.DWORD(520)
            if k32.QueryFullProcessImageNameW(h, 0, b, ctypes.byref(n)):
                ten = os.path.basename(b.value).lower()
            k32.CloseHandle(h)
        _ten_pid[pid] = ten == "diascreen.exe"
    return _ten_pid[pid]


def _goc():
    """Góc dưới-phải màn chính, lùi 1 điểm ảnh. ⛔ 22/11: cửa sổ KHÔNG chạm màn nào (x=-30000) thì DIAScreen 1.9 sập
    '0xC0000090' (lỗi số thực — đoán là chia cho DPI của 'màn' rỗng). Chừa 1 điểm ảnh chạm màn (nằm dưới thanh tác vụ)."""
    return u32.GetSystemMetrics(0) - 1, u32.GetSystemMetrics(1) - 1     # SM_CXSCREEN, SM_CYSCREEN


def _trong_man(hwnd):
    """True nếu cửa sổ còn lộ quá 1 điểm ảnh (cần đẩy về góc)."""
    r = wt.RECT()
    if not u32.GetWindowRect(hwnd, ctypes.byref(r)):
        return False
    gx, gy = _goc()
    return r.left < gx or r.top < gy


@WinEventProc
def _khi_co_su_kien(_hook, _ev, hwnd, id_obj, _id_child, _tid, _t):
    if id_obj != OBJID_WINDOW or not hwnd or u32.GetAncestor(hwnd, GA_ROOT) != hwnd:
        return
    pid = wt.DWORD()
    u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not _la_dia(pid.value) or not _trong_man(hwnd):
        return
    gx, gy = _goc()
    u32.SetWindowPos(hwnd, None, gx, gy, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOOWNERZORDER)
    b = ctypes.create_unicode_buffer(128)
    u32.GetClassNameW(hwnd, b, 128)
    DA_DOI.append(b.value)


class GiuKin:
    """Luồng nền giữ móc sự kiện; dùng với `with GiuKin():`."""

    def __enter__(self):
        self._san = threading.Event()
        self._th = threading.Thread(target=self._chay, daemon=True)
        self._th.start()
        self._san.wait(5)
        return self

    def _chay(self):
        self._tid = k32.GetCurrentThreadId()
        hooks = [u32.SetWinEventHook(a, b, None, _khi_co_su_kien, 0, 0, WINEVENT_OUTOFCONTEXT | WINEVENT_SKIPOWNPROCESS)
                 for a, b in ((EVENT_OBJECT_CREATE, EVENT_OBJECT_SHOW),
                              (EVENT_OBJECT_LOCATIONCHANGE, EVENT_OBJECT_LOCATIONCHANGE))]
        self._san.set()
        msg = wt.MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u32.TranslateMessage(ctypes.byref(msg))
            u32.DispatchMessageW(ctypes.byref(msg))
        for h in hooks:
            if h:
                u32.UnhookWinEvent(h)

    def __exit__(self, *_a):
        u32.PostThreadMessageW(self._tid, WM_QUIT, 0, 0)
        self._th.join(5)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__)
        sys.exit(1)
    with GiuKin():
        try:
            kq = N.nap_mang(a[0], a[1] if len(a) > 1 else N.IP_MAC_DINH, thu="--thu" in sys.argv,
                            nang_fw="--nang_fw" in sys.argv, log=lambda s: print(s, flush=True))
            print(kq, flush=True)
            ma = 0
        except N.LoiNap as e:
            print("LOI NAP: %s" % e, flush=True)
            ma = 2
    print("cửa sổ DIAScreen đã đẩy ra ngoài: %d (%s)" % (len(DA_DOI), ", ".join(sorted(set(DA_DOI)))[:300]), flush=True)
    sys.exit(ma)
