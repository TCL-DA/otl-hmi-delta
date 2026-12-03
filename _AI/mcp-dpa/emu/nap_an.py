"""NẠP HMI NGẦM — chạy dia_download.py (và DIAScreen nó mở) trên một MÀN HÌNH ẢO ẨN (22/11/2026).

Chủ máy 22/11/2026: "tìm cách nạp mà ko cần mở dia screen" — cửa sổ DIAScreen không được bật lên màn hình đang dùng.
Cách làm: CreateDesktopW tạo desktop riêng trong WinSta0 (không bao giờ SwitchDesktop sang), rồi CreateProcessW tiến trình
python với STARTUPINFO.lpDesktop = "WinSta0\\<tên>". DIAScreen do nó Popen thừa hưởng desktop đó; UI Automation,
EnumWindows, PostMessage của dia_download cũng chỉ thấy desktop đó ⇒ không thể đụng cửa sổ nào trên màn hình chủ máy.

Dùng:  python nap_an.py <file.dpa> [ip] [--thu] [--nang_fw]
       Nhật ký từng bước: emu/work/nap/nap_an_<giờ>.log (in ra luôn khi xong). Mã thoát = mã của dia_download.
LUẬT: chỉ nạp khi chủ máy BẢO nạp; --nang_fw chỉ khi chủ máy cho nâng firmware panel.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import sys
import time

DAY = os.path.dirname(os.path.abspath(__file__))
TEN_DESKTOP = "OTL-NAP-AN"
GENERIC_ALL = 0x10000000
CREATE_NO_WINDOW = 0x08000000
CREATE_UNICODE_ENVIRONMENT = 0x00000400
INFINITE = 0xFFFFFFFF

u32 = ctypes.WinDLL("user32", use_last_error=True)
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32.CreateDesktopW.restype = wt.HANDLE
u32.CreateDesktopW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p, wt.DWORD, wt.DWORD, ctypes.c_void_p]
u32.CloseDesktop.argtypes = [wt.HANDLE]


class STARTUPINFOW(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("lpReserved", wt.LPWSTR), ("lpDesktop", wt.LPWSTR), ("lpTitle", wt.LPWSTR),
                ("dwX", wt.DWORD), ("dwY", wt.DWORD), ("dwXSize", wt.DWORD), ("dwYSize", wt.DWORD),
                ("dwXCountChars", wt.DWORD), ("dwYCountChars", wt.DWORD), ("dwFillAttribute", wt.DWORD),
                ("dwFlags", wt.DWORD), ("wShowWindow", wt.WORD), ("cbReserved2", wt.WORD),
                ("lpReserved2", ctypes.c_void_p), ("hStdInput", wt.HANDLE), ("hStdOutput", wt.HANDLE),
                ("hStdError", wt.HANDLE)]


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [("hProcess", wt.HANDLE), ("hThread", wt.HANDLE), ("dwProcessId", wt.DWORD), ("dwThreadId", wt.DWORD)]


k32.CreateProcessW.argtypes = [wt.LPCWSTR, wt.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wt.BOOL, wt.DWORD,
                               ctypes.c_void_p, wt.LPCWSTR, ctypes.POINTER(STARTUPINFOW),
                               ctypes.POINTER(PROCESS_INFORMATION)]
k32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
k32.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
k32.CloseHandle.argtypes = [wt.HANDLE]


def _q(s):
    return '"%s"' % s


def _moi_truong():
    """Khối biến môi trường Unicode (k=v\\0…\\0\\0) — thêm PYTHONUNBUFFERED để nhật ký ghi ngay từng dòng."""
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    khoi = "".join("%s=%s\0" % (k, v) for k, v in sorted(env.items(), key=lambda kv: kv[0].upper())) + "\0"
    return ctypes.create_unicode_buffer(khoi, len(khoi))


def chay_an(tham_so, log_path, gioi_han_s=3600):
    """Chạy `python dia_download.py <tham_so>` trên desktop ẩn, nhật ký ra log_path. Trả mã thoát."""
    hd = u32.CreateDesktopW(TEN_DESKTOP, None, None, 0, GENERIC_ALL, None)
    if not hd:
        raise OSError("CreateDesktopW lỗi %d" % ctypes.get_last_error())
    try:
        lenh = "cmd.exe /d /s /c \"%s %s %s > %s 2>&1\"" % (
            _q(sys.executable), _q(os.path.join(DAY, "dia_download.py")), " ".join(_q(x) for x in tham_so),
            _q(log_path))
        si = STARTUPINFOW()
        si.cb = ctypes.sizeof(si)
        si.lpDesktop = "WinSta0\\" + TEN_DESKTOP
        pi = PROCESS_INFORMATION()
        buf = ctypes.create_unicode_buffer(lenh)
        env = _moi_truong()
        if not k32.CreateProcessW(None, buf, None, None, False, CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT,
                                  ctypes.cast(env, ctypes.c_void_p), DAY, ctypes.byref(si), ctypes.byref(pi)):
            raise OSError("CreateProcessW lỗi %d" % ctypes.get_last_error())
        k32.CloseHandle(pi.hThread)
        da_in = 0
        t0 = time.time()
        while k32.WaitForSingleObject(pi.hProcess, 2000) != 0:          # 0 = WAIT_OBJECT_0 (đã thoát)
            da_in = _in_moi(log_path, da_in)
            if time.time() - t0 > gioi_han_s:
                print("QUÁ %d s — để nguyên tiến trình (không giết giữa lúc nạp), kiểm tay" % gioi_han_s, flush=True)
                return 3
        _in_moi(log_path, da_in)
        ma = wt.DWORD()
        k32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ma))
        k32.CloseHandle(pi.hProcess)
        return ma.value
    finally:
        u32.CloseDesktop(hd)   # desktop tự huỷ khi tiến trình cuối trên nó thoát


def _in_moi(path, da_in):
    """In phần nhật ký mới ghi thêm (cho người chạy thấy tiến độ)."""
    try:
        with open(path, "rb") as f:
            f.seek(da_in)
            b = f.read()
    except OSError:
        return da_in
    if b:
        sys.stdout.write(b.decode("utf-8", "replace"))
        sys.stdout.flush()
    return da_in + len(b)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    os.makedirs(os.path.join(DAY, "work", "nap"), exist_ok=True)
    nk = os.path.join(DAY, "work", "nap", time.strftime("nap_an_%y%m%d_%H%M%S.log"))
    print("desktop ẩn %s · nhật ký %s" % (TEN_DESKTOP, nk), flush=True)
    sys.exit(chay_an(sys.argv[1:], nk))
