"""Trình gỡ lỗi tối giản (Win32 Debug API) cho HMIApp.exe 32-bit chạy dưới WOW64.

Bật tiến trình ở chế độ debug, ghi lại: DLL nạp, OutputDebugString, mọi ngoại lệ
(first-chance), và khi có lỗi truy cập bộ nhớ thì in thanh ghi + các địa chỉ trả
về trên ngăn xếp quy theo module+offset. Chỉ đọc, không sửa tiến trình.

Dùng:
    python emu_debug.py [giây] [--online]
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import otl_emu as E  # noqa: E402

k32 = ctypes.WinDLL("kernel32", use_last_error=True)

DEBUG_ONLY_THIS_PROCESS = 0x00000002
CREATE_UNICODE_ENVIRONMENT = 0x00000400
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
EXCEPTION_DEBUG_EVENT, CREATE_THREAD_DEBUG_EVENT, CREATE_PROCESS_DEBUG_EVENT = 1, 2, 3
EXIT_THREAD_DEBUG_EVENT, EXIT_PROCESS_DEBUG_EVENT, LOAD_DLL_DEBUG_EVENT = 4, 5, 6
UNLOAD_DLL_DEBUG_EVENT, OUTPUT_DEBUG_STRING_EVENT = 7, 8


class STARTUPINFO(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("lpReserved", wt.LPWSTR), ("lpDesktop", wt.LPWSTR),
                ("lpTitle", wt.LPWSTR), ("dwX", wt.DWORD), ("dwY", wt.DWORD),
                ("dwXSize", wt.DWORD), ("dwYSize", wt.DWORD), ("dwXCountChars", wt.DWORD),
                ("dwYCountChars", wt.DWORD), ("dwFillAttribute", wt.DWORD), ("dwFlags", wt.DWORD),
                ("wShowWindow", wt.WORD), ("cbReserved2", wt.WORD), ("lpReserved2", ctypes.c_void_p),
                ("hStdInput", wt.HANDLE), ("hStdOutput", wt.HANDLE), ("hStdError", wt.HANDLE)]


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [("hProcess", wt.HANDLE), ("hThread", wt.HANDLE), ("dwProcessId", wt.DWORD),
                ("dwThreadId", wt.DWORD)]


class DEBUG_EVENT(ctypes.Structure):
    # x64: 3 DWORD + đệm 4 byte, union 160 byte căn 8
    _fields_ = [("code", wt.DWORD), ("pid", wt.DWORD), ("tid", wt.DWORD), ("_pad", wt.DWORD),
                ("u", ctypes.c_ubyte * 160)]


class WOW64_FLOATING_SAVE_AREA(ctypes.Structure):
    _fields_ = [("ControlWord", wt.DWORD), ("StatusWord", wt.DWORD), ("TagWord", wt.DWORD),
                ("ErrorOffset", wt.DWORD), ("ErrorSelector", wt.DWORD), ("DataOffset", wt.DWORD),
                ("DataSelector", wt.DWORD), ("RegisterArea", ctypes.c_ubyte * 80),
                ("Cr0NpxState", wt.DWORD)]


class WOW64_CONTEXT(ctypes.Structure):
    _fields_ = [("ContextFlags", wt.DWORD), ("Dr0", wt.DWORD), ("Dr1", wt.DWORD), ("Dr2", wt.DWORD),
                ("Dr3", wt.DWORD), ("Dr6", wt.DWORD), ("Dr7", wt.DWORD),
                ("FloatSave", WOW64_FLOATING_SAVE_AREA), ("SegGs", wt.DWORD), ("SegFs", wt.DWORD),
                ("SegEs", wt.DWORD), ("SegDs", wt.DWORD), ("Edi", wt.DWORD), ("Esi", wt.DWORD),
                ("Ebx", wt.DWORD), ("Edx", wt.DWORD), ("Ecx", wt.DWORD), ("Eax", wt.DWORD),
                ("Ebp", wt.DWORD), ("Eip", wt.DWORD), ("SegCs", wt.DWORD), ("EFlags", wt.DWORD),
                ("Esp", wt.DWORD), ("SegSs", wt.DWORD), ("ExtendedRegisters", ctypes.c_ubyte * 512)]


k32.WaitForDebugEvent.argtypes = [ctypes.POINTER(DEBUG_EVENT), wt.DWORD]
k32.ContinueDebugEvent.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_size_t)]
k32.OpenThread.restype = wt.HANDLE
k32.Wow64GetThreadContext.argtypes = [wt.HANDLE, ctypes.POINTER(WOW64_CONTEXT)]
k32.GetFinalPathNameByHandleW.argtypes = [wt.HANDLE, wt.LPWSTR, wt.DWORD, wt.DWORD]


class Debugger:
    def __init__(self, exe, args, cwd, env):
        self.exe, self.args, self.cwd, self.env = exe, args, cwd, env
        self.mods = {}  # base -> (name, size)
        self.hproc = None
        self.pid = None
        self.events = []
        self.dbg_strings = []
        self.thread_names = {}
        self.thread_start = {}

    def start(self):
        si = STARTUPINFO()
        si.cb = ctypes.sizeof(si)
        pi = PROCESS_INFORMATION()
        cmd = '"%s" %s' % (self.exe, " ".join('"%s"' % a for a in self.args))
        envblock = "".join("%s=%s\0" % kv for kv in self.env.items()) + "\0"
        ok = k32.CreateProcessW(None, ctypes.create_unicode_buffer(cmd), None, None, False,
                                DEBUG_ONLY_THIS_PROCESS | CREATE_UNICODE_ENVIRONMENT,
                                ctypes.create_unicode_buffer(envblock), self.cwd,
                                ctypes.byref(si), ctypes.byref(pi))
        if not ok:
            raise OSError("CreateProcess lỗi %d" % ctypes.get_last_error())
        self.hproc, self.pid = pi.hProcess, pi.dwProcessId
        return pi

    def read(self, addr, n):
        buf = ctypes.create_string_buffer(n)
        got = ctypes.c_size_t()
        if not k32.ReadProcessMemory(self.hproc, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)):
            return b""
        return buf.raw[:got.value]

    def modname(self, addr):
        for base, (name, size) in self.mods.items():
            if base <= addr < base + size:
                return "%s+0x%x" % (os.path.basename(name), addr - base)
        return None

    def _path_of(self, hfile):
        buf = ctypes.create_unicode_buffer(600)
        n = k32.GetFinalPathNameByHandleW(hfile, buf, 600, 0)
        return buf.value[4:] if n else "?"

    def _size_of(self, base):
        hdr = self.read(base, 0x400)
        if len(hdr) < 0x200 or hdr[:2] != b"MZ":
            return 0x100000
        pe = struct.unpack_from("<I", hdr, 0x3C)[0]
        if hdr[pe:pe + 4] != b"PE\0\0":
            return 0x100000
        return struct.unpack_from("<I", hdr, pe + 24 + 56)[0]  # SizeOfImage (PE32)

    def _u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if len(b) == 4 else None

    def rtti(self, obj):
        """Tên lớp của đối tượng tại obj (nếu là đối tượng C++ có vtable MSVC)."""
        if not obj or obj < 0x10000:
            return "-"
        vptr = self._u32(obj)
        if vptr is None:
            return "không đọc được"
        col = self._u32(vptr - 4) if vptr > 4 else None
        if col is None:
            return "vptr=%08x (%s)" % (vptr, self.modname(vptr) or "?")
        td = self._u32(col + 12)
        if td is None:
            return "vptr=%08x" % vptr
        name = self.read(td + 8, 80).split(b"\0")[0].decode("latin1", "replace")
        if name.startswith(".?A"):
            return "%s (vptr %s)" % (name, self.modname(vptr) or hex(vptr))
        raw = self.read(obj, 16)
        return "dữ liệu %s" % raw.hex(" ")

    def context(self, tid):
        h = k32.OpenThread(0x001FFFFF, False, tid)
        ctx = WOW64_CONTEXT()
        ctx.ContextFlags = 0x10007
        k32.Wow64GetThreadContext(h, ctypes.byref(ctx))
        k32.CloseHandle(h)
        return ctx

    def report_crash(self, tid, code, addr, info):
        ctx = self.context(tid)
        out = ["!!! NGOẠI LỆ 0x%08X tại %08x (%s) %s" % (code, addr, self.modname(addr), info),
               "    EAX=%08x EBX=%08x ECX=%08x EDX=%08x ESI=%08x EDI=%08x EBP=%08x ESP=%08x" % (
                   ctx.Eax, ctx.Ebx, ctx.Ecx, ctx.Edx, ctx.Esi, ctx.Edi, ctx.Ebp, ctx.Esp)]
        # lớp C++ của đối tượng mà các thanh ghi trỏ tới (RTTI MSVC: vptr[-1] -> COL -> TypeDescriptor)
        for rn in ("Esi", "Ecx", "Edi", "Ebx", "Ebp", "Eax", "Edx"):
            v = getattr(ctx, rn)
            out.append("    %s=%08x -> %s" % (rn.upper(), v, self.rtti(v)))
        stack = b""
        for off in range(0, 0x100000, 0x100):  # đọc từng đoạn tới đáy stack (đọc vượt là hỏng cả cục)
            chunk = self.read(ctx.Esp + off, 0x100)
            if len(chunk) < 0x100:
                stack += chunk
                break
            stack += chunk
        # khung ngoài cùng (gần đáy stack) cho biết luồng nào: in 12 địa chỉ trả về cuối cùng
        outer = []
        for i in range(0, len(stack) - 3, 4):
            v = struct.unpack_from("<I", stack, i)[0]
            m = self.modname(v)
            if m and "ntdll" not in m and "kernel" not in m.lower():
                outer.append("    [đáy-%05x] %08x %s" % (len(stack) - i, v, m))
        out.append("    -- khung ngoài cùng (gần đáy stack):")
        out += outer[-12:]
        frames = []
        for i in range(0, len(stack) - 3, 4):
            v = struct.unpack_from("<I", stack, i)[0]
            m = self.modname(v)
            if m and (".dll" in m.lower() or ".exe" in m.lower() or ".o+" in m.lower()):
                frames.append("    [esp+%03x] %08x %s" % (i, v, m))
        out += frames[:40]
        # chuỗi UTF-16 mà các con trỏ trên ngăn xếp trỏ tới (vd. tên font đang duyệt)
        texts = []
        for i in range(0, min(len(stack), 0x800) - 3, 4):
            v = struct.unpack_from("<I", stack, i)[0]
            if v < 0x10000:
                continue
            raw = self.read(v, 128)
            if len(raw) < 8:
                continue
            s = raw.decode("utf-16le", "ignore").split("\0")[0]
            if len(s) >= 4 and all(32 <= ord(c) < 0x3000 for c in s) and sum(c.isalpha() for c in s) >= 3:
                texts.append("[esp+%03x]->%s" % (i, s[:60]))
        if texts:
            out.append("    chuỗi trên ngăn xếp: " + " | ".join(dict.fromkeys(texts[:25])))
        return "\n".join(out)

    def run(self, seconds=20.0, on_tick=None):
        ev = DEBUG_EVENT()
        t0 = time.time()
        crash_reports = []
        while True:
            if on_tick:
                on_tick(self)
            if not k32.WaitForDebugEvent(ctypes.byref(ev), 100):
                if time.time() - t0 > seconds:
                    break
                continue
            cont = DBG_CONTINUE
            u = bytes(ev.u)
            if ev.code == CREATE_PROCESS_DEBUG_EVENT:
                hfile, hproc, hthr, base = struct.unpack_from("<QQQQ", u, 0)
                self.mods[base] = (self._path_of(hfile), self._size_of(base))
                if hfile:
                    k32.CloseHandle(wt.HANDLE(hfile))
            elif ev.code == CREATE_THREAD_DEBUG_EVENT:
                # CREATE_THREAD_DEBUG_INFO {HANDLE hThread; LPVOID lpThreadLocalBase; LPTHREAD_START_ROUTINE lpStartAddress}
                self.thread_start[ev.tid] = struct.unpack_from("<Q", u, 16)[0]
            elif ev.code == LOAD_DLL_DEBUG_EVENT:
                hfile, base = struct.unpack_from("<QQ", u, 0)
                self.mods[base] = (self._path_of(hfile), self._size_of(base))
                if hfile:
                    k32.CloseHandle(wt.HANDLE(hfile))
            elif ev.code == OUTPUT_DEBUG_STRING_EVENT:
                ptr, unicode_flag, length = struct.unpack_from("<QHH", u, 0)
                raw = self.read(ptr, min(length, 2048) * (2 if unicode_flag else 1))
                s = raw.decode("utf-16le" if unicode_flag else "latin1", "replace").rstrip("\0").rstrip()
                self.dbg_strings.append(s)
            elif ev.code == EXCEPTION_DEBUG_EVENT:
                code, flags = struct.unpack_from("<II", u, 0)
                addr = struct.unpack_from("<Q", u, 16)[0]
                nparams = struct.unpack_from("<I", u, 24)[0]
                params = struct.unpack_from("<15Q", u, 32)
                first = struct.unpack_from("<I", u, 32 + 15 * 8)[0]
                if code == 0x406D1388 and nparams >= 3:
                    # MS_VC_EXCEPTION đặt tên luồng: THREADNAME_INFO{0x1000, szName, dwThreadID, flags}
                    name = self.read(params[1], 64).split(b"\0")[0].decode("latin1", "replace")
                    tid = params[2] if params[2] not in (0, 0xFFFFFFFF) else ev.tid
                    self.thread_names[tid] = name
                    cont = DBG_EXCEPTION_NOT_HANDLED if not first else DBG_CONTINUE
                elif code in (0x80000003, 0x4000001F, 0x40010006, 0x4001000A):
                    cont = DBG_CONTINUE  # breakpoint khởi động / OutputDebugString
                else:
                    info = ""
                    if code == 0xC0000005 and nparams >= 2:
                        info = "(%s địa chỉ %08x)" % ("ghi" if params[0] else "đọc", params[1])
                    rep = self.report_crash(ev.tid, code, addr, info + (" first" if first else " SECOND"))
                    rep += "\n    luồng %d tên '%s', bắt đầu tại %s" % (
                        ev.tid, self.thread_names.get(ev.tid, "?"),
                        self.modname(self.thread_start.get(ev.tid, 0)) or hex(self.thread_start.get(ev.tid, 0)))
                    crash_reports.append(rep)
                    print(rep, flush=True)
                    cont = DBG_EXCEPTION_NOT_HANDLED
            elif ev.code == EXIT_PROCESS_DEBUG_EVENT:
                k32.ContinueDebugEvent(ev.pid, ev.tid, DBG_CONTINUE)
                print("== tiến trình thoát mã 0x%08X" % struct.unpack_from("<I", u, 0)[0])
                return crash_reports
            k32.ContinueDebugEvent(ev.pid, ev.tid, cont)
            if time.time() - t0 > seconds:
                break
        return crash_reports


def main():
    secs = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].replace(".", "").isdigit() else 15
    env = E.emu_env()
    w = E.WORK.replace("\\", "/") + "/"
    d = Debugger(E.EMU_EXE, ["-w", w], E.WORK, env)
    d.start()
    reps = d.run(secs)
    print("== %d module, %d dòng debug, %d ngoại lệ" % (len(d.mods), len(d.dbg_strings), len(reps)))
    for s in d.dbg_strings[-int(os.environ.get("EMU_TAIL", "15")):]:
        print("   dbg:", s[:200])
    k32.TerminateProcess(d.hproc, 1)


if __name__ == "__main__":
    main()


