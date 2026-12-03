"""Nghe OutputDebugString (giao thức DBWIN của Windows) trong 1 luồng nền — chỉ đọc.

    from dbwin import DebugListener
    lis = DebugListener(); lis.start()
    ... lis.lines (list[(pid, text)])
"""
import ctypes
import ctypes.wintypes as wt
import threading

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.CreateEventW.restype = wt.HANDLE
k32.CreateFileMappingW.restype = wt.HANDLE
k32.MapViewOfFile.restype = ctypes.c_void_p
k32.MapViewOfFile.argtypes = [wt.HANDLE, wt.DWORD, wt.DWORD, wt.DWORD, ctypes.c_size_t]


class DebugListener(threading.Thread):
    def __init__(self, pid_filter=None):
        super().__init__(daemon=True)
        self.pid_filter = pid_filter  # None = mọi tiến trình; hoặc hàm(pid)->bool
        self.lines = []
        self._stop = threading.Event()
        self.ok = False

    def run(self):
        ready = k32.CreateEventW(None, False, False, "DBWIN_BUFFER_READY")
        data = k32.CreateEventW(None, False, False, "DBWIN_DATA_READY")
        mapping = k32.CreateFileMappingW(wt.HANDLE(-1), None, 4, 0, 4096, "DBWIN_BUFFER")
        view = k32.MapViewOfFile(mapping, 4, 0, 0, 4096)
        if not (ready and data and mapping and view):
            return
        self.ok = True
        k32.SetEvent(ready)
        while not self._stop.is_set():
            if k32.WaitForSingleObject(data, 200) == 0:
                pid = ctypes.c_uint32.from_address(view).value
                msg = ctypes.string_at(view + 4).decode("latin1", "replace").rstrip()
                if self.pid_filter is None or self.pid_filter(pid):
                    self.lines.append((pid, msg))
                k32.SetEvent(ready)

    def stop(self):
        self._stop.set()

    def grep(self, *words):
        return [t for _, t in self.lines if all(w in t for w in words)]
