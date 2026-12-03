"""Biên dịch 1 file .dpa bằng DIAScreen rồi BÁO có sập khi đóng không (hộp thoại ProcessException).
    python g_compile.py <dpa>        -> in 'OK' hoặc 'SAP: <nội dung hộp thoại>' ; luôn dọn hết DIAScreen đã mở.
Chỉ gửi thông điệp cửa sổ (BM_CLICK / WM_CLOSE) tới đúng tiến trình DIAScreen do lệnh này mở."""
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import time

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa/emu")
os.chdir(r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import t_exact  # noqa: E402
import dia_compile  # noqa: E402

u = ctypes.windll.user32
EP = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
BM_CLICK, WM_CLOSE = 0x00F5, 0x0010


def _dialogs(pids):
    out = []

    def cb(h, _l):
        c = ctypes.create_unicode_buffer(60)
        u.GetClassNameW(h, c, 60)
        pid = wt.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if c.value == "#32770" and u.IsWindowVisible(h) and pid.value in pids:
            kids = []

            def cb2(k, _l2):
                b = ctypes.create_unicode_buffer(400)
                u.GetWindowTextW(k, b, 400)
                kc = ctypes.create_unicode_buffer(40)
                u.GetClassNameW(k, kc, 40)
                kids.append((k, kc.value, b.value))
                return True
            u.EnumChildWindows(h, EP(cb2), 0)
            out.append(kids)
        return True
    u.EnumWindows(EP(cb), 0)
    return out


def cleanup():
    """Đóng mọi hộp thoại + cửa sổ DIAScreen còn lại; trả về danh sách chữ hộp thoại đã gặp."""
    seen = []
    for _ in range(12):
        pids = dia_compile.dia_pids()
        if not pids:
            break
        acted = False
        for kids in _dialogs(pids):
            txt = " ".join(t for _, c, t in kids if c == "Static").replace("\n", " ")
            seen.append(txt[:160])
            btn = [k for k, c, t in kids if c == "Button" and t.replace("&", "") in ("OK", "No")]
            if btn:
                u.PostMessageW(btn[0], BM_CLICK, 0, 0)
                acted = True
        time.sleep(3)
        if not acted:
            def cb3(h, _l):
                pid = wt.DWORD()
                u.GetWindowThreadProcessId(h, ctypes.byref(pid))
                c = ctypes.create_unicode_buffer(80)
                u.GetClassNameW(h, c, 80)
                if pid.value in pids and u.IsWindowVisible(h) and c.value.startswith("Afx:"):
                    u.PostMessageW(h, WM_CLOSE, 0, 0)
                return True
            u.EnumWindows(EP(cb3), 0)
            time.sleep(4)
    return seen


def compile_check(P):
    logs = []
    d = t_exact.build_dir_for(P)
    dia_compile.compile_dpa(P, d, log=logs.append)
    json.dump({"dpa": P, "sha1": t_exact._sha(P)}, open(os.path.join(d, "stamp.json"), "w"))
    time.sleep(2)
    seen = cleanup()
    crash = [s for s in seen if "ProcessException" in s]
    return ("SAP: " + " | ".join(seen)) if crash else "OK", logs


if __name__ == "__main__":
    res, logs = compile_check(sys.argv[1])
    print(res, "| canh bao kho anh:", sum("Picture Banks" in x for x in logs), "| sap trong log:",
          sum("ProcessException" in x for x in logs))
    if "-v" in sys.argv:
        for line in logs:
            print("   ", line[:200])
