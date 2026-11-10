# -*- coding: utf-8 -*-
"""Đọc bảng phím tắt (RT_ACCELERATOR) trong DIAScreen.exe 1.9 -> mã WM_COMMAND của từng phím (chỉ đọc tài nguyên)."""
import ctypes
import ctypes.wintypes as wt
import sys

sys.stdout.reconfigure(encoding="utf-8")
EXE = r"C:\Program Files (x86)\Delta Industrial Automation\DIAStudio\DIAScreen 1.9\DIAScreen.exe"
k32, u32 = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("user32", use_last_error=True)
k32.LoadLibraryExW.restype = wt.HMODULE
k32.LoadLibraryExW.argtypes = [wt.LPCWSTR, wt.HANDLE, wt.DWORD]
LOAD_LIBRARY_AS_DATAFILE, LOAD_LIBRARY_AS_IMAGE_RESOURCE = 0x2, 0x20
h = k32.LoadLibraryExW(EXE, None, LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE)
if not h:
    raise SystemExit("không nạp được tài nguyên: %d" % ctypes.get_last_error())


class ACCEL(ctypes.Structure):
    _fields_ = [("fVirt", wt.BYTE), ("key", wt.WORD), ("cmd", wt.WORD)]


names = []
ENUM = ctypes.WINFUNCTYPE(wt.BOOL, wt.HMODULE, wt.LPVOID, wt.LPVOID, wt.LPARAM)


@ENUM
def cb(hm, typ, name, lp):
    names.append(name)
    return True


k32.EnumResourceNamesW.argtypes = [wt.HMODULE, wt.LPVOID, ENUM, wt.LPARAM]
k32.EnumResourceNamesW(h, ctypes.c_void_p(9), cb, 0)            # 9 = RT_ACCELERATOR
u32.LoadAcceleratorsW.restype = wt.HANDLE
u32.LoadAcceleratorsW.argtypes = [wt.HINSTANCE, wt.LPVOID]
u32.CopyAcceleratorTableW.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_int]
VK = {0x70 + i: "F%d" % (i + 1) for i in range(12)}
for nm in names:
    ha = u32.LoadAcceleratorsW(h, nm)
    n = u32.CopyAcceleratorTableW(ha, None, 0)
    arr = (ACCEL * n)()
    u32.CopyAcceleratorTableW(ha, arr, n)
    print("== bảng", nm if nm and nm > 0xFFFF else nm, "-", n, "phím")
    for a in arr:
        mod = "+".join(x for b, x in ((0x08, "Ctrl"), (0x04, "Shift"), (0x10, "Alt")) if a.fVirt & b)
        key = VK.get(a.key, chr(a.key) if 32 <= a.key < 127 else hex(a.key)) if a.fVirt & 0x01 else repr(chr(a.key))
        print("   %-18s -> WM_COMMAND %d" % ((mod + "+" if mod else "") + key, a.cmd))
