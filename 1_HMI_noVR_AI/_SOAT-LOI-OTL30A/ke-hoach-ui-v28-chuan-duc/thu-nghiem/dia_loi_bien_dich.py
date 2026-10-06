# -*- coding: utf-8 -*-
"""AP0 - bien dich 1 ban thu (du kien LOI) roi DOC bang Output cua DIAScreen de biet dong loi.
   python dia_loi_bien_dich.py <file.dpa> [giay cho=45]
   Chi gui thong diep DOC (LVM_GETITEMTEXT) toi o danh sach cua DIAScreen do lenh nay mo; khong bam, khong go.
   Xong thi dong DIAScreen bang ham cleanup cua bo cong cu (WM_CLOSE + 'No')."""
import ctypes, ctypes.wintypes as wt, struct, sys, time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import dia_compile as D
import dia_compile_check as C

u = ctypes.windll.user32
k = ctypes.windll.kernel32
EP = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
u.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, ctypes.c_void_p]
u.SendMessageW.restype = ctypes.c_long
k.OpenProcess.restype = wt.HANDLE
k.VirtualAllocEx.restype = ctypes.c_void_p
k.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
k.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]
k.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]
k.VirtualFreeEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]
LVM_GETITEMCOUNT, LVM_GETITEMTEXTW, LVM_GETHEADER, HDM_GETITEMCOUNT = 0x1004, 0x1073, 0x101F, 0x1200


def con(h):
    out = []

    def cb(c, _l):
        b = ctypes.create_unicode_buffer(80)
        u.GetClassNameW(c, b, 80)
        out.append((c, b.value))
        return True
    u.EnumChildWindows(h, EP(cb), 0)
    return out


def doc_listview(pid, hlv, toi_da=400):
    n = u.SendMessageW(hlv, LVM_GETITEMCOUNT, 0, None)
    hh = u.SendMessageW(hlv, LVM_GETHEADER, 0, None)
    cot = u.SendMessageW(hh, HDM_GETITEMCOUNT, 0, None) if hh else 1
    cot = max(1, min(cot, 6))
    if n <= 0:
        return n, cot, []
    hp = k.OpenProcess(0x0008 | 0x0010 | 0x0020 | 0x0400, False, pid)
    rem = k.VirtualAllocEx(hp, None, 4096, 0x1000, 0x04)
    rows = []
    try:
        for i in range(min(n, toi_da)):
            r = []
            for s in range(cot):
                # LVITEMW 32-bit: mask, iItem, iSubItem, state, stateMask, pszText(4), cchTextMax, iImage, lParam(4)...
                item = struct.pack('<IiiIIIiiI', 1, i, s, 0, 0, (rem + 512) & 0xFFFFFFFF, 700, 0, 0) + b'\0' * 24
                k.WriteProcessMemory(hp, rem, item, len(item), None)
                u.SendMessageW(hlv, LVM_GETITEMTEXTW, i, ctypes.c_void_p(rem))
                buf = ctypes.create_string_buffer(1500)
                k.ReadProcessMemory(hp, rem + 512, buf, 1500, None)
                r.append(buf.raw.decode('utf-16le', 'ignore').split('\x00')[0])
            rows.append(r)
    finally:
        k.VirtualFreeEx(hp, rem, 0, 0x8000)
        k.CloseHandle(hp)
    return n, cot, rows


dpa = sys.argv[1]
cho = int(sys.argv[2]) if len(sys.argv) > 2 else 45
logs = []
try:
    D.compile_dpa(dpa, None, log=logs.append, wait_build=cho, close=False)
    print('BIEN DICH RA KET QUA (khong loi)')
except RuntimeError as e:
    print('khong ra ket qua:', e)
for l in logs:
    if 'hộp thoại' in l:
        print('  ', l[:200])
try:
    for pid in D.dia_pids():
        for h, c, t in D.top_windows(pid):
            for hc, cls in con(h):
                if cls == 'SysListView32':
                    n, cot, rows = doc_listview(pid, hc, toi_da=4000)
                    if n > 200:          # bang Output: in dong KHONG phai canh bao + 12 dong cuoi + thong ke dau dong
                        from collections import Counter
                        dau = Counter(' '.join(r)[:28] for r in rows)
                        print('ListView %d: %d dong (bang Output). Kieu dong hay gap: %s' % (hc, n, dau.most_common(4)))
                        khac = [r for r in rows if not any('arning' in x for x in r)]
                        print('  dong KHONG co chu Warning: %d' % len(khac))
                        for r in khac[:40]:
                            print('     ', ' | '.join(x[:230] for x in r))
                        print('  12 dong cuoi:')
                        for r in rows[-12:]:
                            print('     ', ' | '.join(x[:230] for x in r))
                        if len(sys.argv) > 3:          # tham so 3 = regex: in dong khop + 3 dong sau
                            import re as _re
                            rx = _re.compile(sys.argv[3])
                            print('  dong khop %r (+3 dong sau):' % sys.argv[3])
                            for i, r in enumerate(rows):
                                if rx.search(' '.join(r)):
                                    for q in rows[i:i + 4]:
                                        print('     >', ' | '.join(x[:230] for x in q))
                    elif n > 0:
                        print('ListView %d: %d dong, %d cot | %s' % (hc, n, cot, ' ; '.join(' | '.join(x[:40] for x in r) for r in rows[:2])))
finally:
    print('don dep:', C.cleanup(), '| con DIAScreen:', D.dia_pids())
