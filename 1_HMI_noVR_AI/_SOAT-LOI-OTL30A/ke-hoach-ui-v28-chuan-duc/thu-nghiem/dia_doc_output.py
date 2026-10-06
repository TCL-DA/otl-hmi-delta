# -*- coding: utf-8 -*-
"""AP0 - doc chu trong cac o con cua DIAScreen dang mo (khung Output sau khi bien dich) - CHI DOC bang thong diep
   LB_GETTEXT / WM_GETTEXT, khong bam gi.   python dia_doc_output.py [--dong]
   --dong : sau khi doc, dong DIAScreen bang WM_CLOSE + bam 'No' o hop hoi luu (ham cleanup cua bo cong cu)."""
import ctypes, ctypes.wintypes as wt, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import dia_compile as D

u = ctypes.windll.user32
EP = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
LB_GETCOUNT, LB_GETTEXT, LB_GETTEXTLEN, WM_GETTEXT, WM_GETTEXTLENGTH = 0x018B, 0x0189, 0x018A, 0x000D, 0x000E
u.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, ctypes.c_void_p]
u.SendMessageW.restype = ctypes.c_long


def con(h):
    out = []

    def cb(k, _l):
        c = ctypes.create_unicode_buffer(80)
        u.GetClassNameW(k, c, 80)
        out.append((k, c.value))
        return True
    u.EnumChildWindows(h, EP(cb), 0)
    return out


pids = D.dia_pids()
print('DIAScreen pids:', pids)
for pid in pids:
    for h, c, t in D.top_windows(pid):
        ks = con(h)
        dem = {}
        for k, cls in ks:
            dem[cls] = dem.get(cls, 0) + 1
        print('cua so', h, c[:30], '| lop con:', {a: b for a, b in sorted(dem.items(), key=lambda kv: -kv[1])[:14]})
        for k, cls in ks:
            if cls.lower().startswith('listbox'):
                n = u.SendMessageW(k, LB_GETCOUNT, 0, None)
                if 0 < n < 2000:
                    print('  ListBox %d: %d dong' % (k, n))
                    for i in range(max(0, n - 25), n):
                        ln = u.SendMessageW(k, LB_GETTEXTLEN, i, None)
                        if 0 < ln < 600:
                            b = ctypes.create_unicode_buffer(ln + 2)
                            u.SendMessageW(k, LB_GETTEXT, i, ctypes.cast(b, ctypes.c_void_p))
                            print('     ', b.value[:200])
            elif cls in ('Edit', 'RichEdit20A', 'RichEdit20W', 'RICHEDIT50W'):
                ln = u.SendMessageW(k, WM_GETTEXTLENGTH, 0, None)
                if 3 < ln < 20000:
                    b = ctypes.create_unicode_buffer(ln + 2)
                    u.SendMessageW(k, WM_GETTEXT, ln + 1, ctypes.cast(b, ctypes.c_void_p))
                    print('  %s %d: %s' % (cls, k, b.value[-900:].replace('\r', ' ')))
if '--dong' in sys.argv:
    import dia_compile_check as C
    print('don dep:', C.cleanup())
    print('con DIAScreen:', D.dia_pids())
