"""Biên dịch 1 file .dpa bằng chính DIAScreen 1.8 — không bấm chuột/phím.

Cách làm (đo 02/10/2026):
  * mã lệnh ribbon lấy từ XML trong DIAScreen.exe: ID_COMPILE = 50067,
    ID_ONLINE_EMULATOR = 50070, ID_OFFLINE_EMULATOR = 50071, ID_FILE_OPEN = 57601
  * gửi WM_COMMAND thẳng vào cửa sổ chính của DIAScreen (PostMessage tới đúng hwnd,
    không qua tiêu điểm bàn phím nên không thể "rơi" sang app khác)
  * hộp thoại bật lên: đọc chữ, bấm nút bằng BM_CLICK vào đúng nút
  * kết quả biên dịch: C:\\ProgramData\\...\\DIAScreen 1.8\\ScrEditApp\\out\\outNNNNNNNNNN\\
    (HMI.cin, HMI.IMG, HMI.sci, HMI.mlu, HMI.rcp, EnRecipe.rcp, fonts.pkg, HMI.LOGO)

Dùng:  python dia_compile.py <file.dpa> [thư mục lưu bản biên dịch]
LUẬT: mỗi lúc chỉ MỘT DIAScreen. Đang có DIAScreen chạy thì dừng, không đụng.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import glob
import os
import re
import shutil
import subprocess
import sys
import time

# 06/11/2026 (may moi chi co DIAScreen 1.9): tu do ban DIAScreen dang cai, lay ban CAO NHAT.
_DIA_GOC = r"C:\Program Files (x86)\Delta Industrial Automation\DIAStudio"
_DATA_GOC = r"C:\ProgramData\Delta Industrial Automation\DIAStudio"


def _ban_dia():
    """Ten thu muc 'DIAScreen <ver>' dang cai (cao nhat). Khong co thi bao loi ro rang."""
    ds = []
    for t in os.listdir(_DIA_GOC) if os.path.isdir(_DIA_GOC) else []:
        if t.startswith('DIAScreen ') and os.path.isfile(os.path.join(_DIA_GOC, t, 'DIAScreen.exe')):
            try:
                ds.append((tuple(int(x) for x in t.split(' ', 1)[1].split('.')), t))
            except ValueError:
                pass
    if not ds:
        raise SystemExit('khong thay DIAScreen nao trong %s' % _DIA_GOC)
    return max(ds)[1]


BAN_DIA = _ban_dia()
DIA_EXE = os.path.join(_DIA_GOC, BAN_DIA, 'DIAScreen.exe')
OUT_ROOT = os.path.join(_DATA_GOC, BAN_DIA, 'ScrEditApp', 'out')
ID_COMPILE, ID_OFFLINE_EMULATOR = 50067, 50071
WM_COMMAND, WM_CLOSE, BM_CLICK = 0x0111, 0x0010, 0x00F5

user32 = ctypes.WinDLL("user32", use_last_error=True)
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]


def _text(h):
    n = user32.GetWindowTextLengthW(h)
    b = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(h, b, n + 1)
    return b.value


def _cls(h):
    b = ctypes.create_unicode_buffer(128)
    user32.GetClassNameW(h, b, 128)
    return b.value


def top_windows(pid):
    out = []

    def cb(h, _):
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(h):
            out.append((h, _cls(h), _text(h)))
        return True

    user32.EnumWindows(EnumProc(cb), 0)
    return out


def children(h):
    out = []

    def cb(c, _):
        out.append((c, _cls(c), _text(c)))
        return True

    user32.EnumChildWindows(h, EnumProc(cb), 0)
    return out


def dia_pids():
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq DIAScreen.exe", "/FO", "CSV", "/NH"],
                       capture_output=True, text=True)
    return [int(line.split('","')[1]) for line in r.stdout.splitlines() if "DIAScreen" in line]


def dialogs(pid):
    """Hộp thoại (#32770) đang mở của DIAScreen: [(hwnd, tiêu đề, [chữ trong hộp], [nút])]."""
    res = []
    for h, c, t in top_windows(pid):
        if c == "#32770":
            kids = children(h)
            texts = [x[2] for x in kids if x[1] == "Static" and x[2]]
            buttons = [(x[0], x[2]) for x in kids if x[1] == "Button" and x[2]]
            res.append((h, t, texts, buttons))
    return res


def loaded_window(pid):
    """Cửa sổ chính nếu project ĐÃ nạp xong, ngược lại None.

    BẪY (02/10/2026): GetWindowText của khung chính DIAScreen 1.8 luôn trơ "DIAScreen";
    dòng "DIAScreen - <file> - [2 - PROGRAM MANUAL]" là ribbon tự vẽ. Đã nạp thì có
    cửa sổ con tên dạng "<số> - <TÊN MÀN>" (tab màn hình đang mở).
    """
    import re as _re
    for h, c, t in top_windows(pid):
        for ch, cc, ct in children(h):
            if _re.match(r"^\d+ - \S", ct or ""):
                return h
    return None


def click_button(buttons, *labels):
    for hb, txt in buttons:
        clean = txt.replace("&", "").strip().lower()
        if clean in [lb.lower() for lb in labels]:
            user32.PostMessageW(hb, BM_CLICK, 0, 0)
            return txt
    return None


# ---------------------------------------------------------------- biên dịch hỏng: phát hiện sớm + đọc lỗi
# 07/10/2026: lỗi biên dịch (vd "Data clearing address error (ID:1)") KHÔNG bật hộp thoại — DIAScreen chỉ ghi vào
# ô Output rồi đứng yên. Cách cũ chờ đủ wait_build (420 s) rồi bỏ DIAScreen mở -> lần dịch sau bị chặn "chỉ 1 DIAScreen".
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.OpenProcess.restype = wt.HANDLE
kernel32.VirtualAllocEx.restype = ctypes.c_void_p
kernel32.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
kernel32.VirtualFreeEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]
kernel32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
kernel32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
LVM_GETITEMCOUNT, LVM_GETITEMTEXTW = 0x1004, 0x1073
IDLE_AFTER_S, IDLE_WINDOW_S, IDLE_CPU_S = 20, 12, 0.3     # đo: biên dịch thật ngốn CPU liên tục; hỏng thì CPU ~0


def cpu_seconds(pid):
    """Tổng thời gian CPU (user + kernel, giây) của tiến trình; None nếu không mở được."""
    h = kernel32.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        t = [wt.FILETIME() for _ in range(4)]
        if not kernel32.GetProcessTimes(h, *[ctypes.byref(x) for x in t]):
            return None
        return sum((x.dwHighDateTime << 32 | x.dwLowDateTime) for x in t[2:]) / 1e7
    finally:
        kernel32.CloseHandle(h)


def _list_texts(pid, hwnd, limit=400):
    """Chữ cột 0 của một SysListView32 trong tiến trình KHÁC (DIAScreen 32-bit): cấp LVITEMW 32-bit + bộ đệm
    trong bộ nhớ tiến trình đó, gửi LVM_GETITEMTEXTW, đọc lại. Lỗi gì cũng trả [] (chỉ để chẩn đoán)."""
    n = user32.SendMessageW(hwnd, LVM_GETITEMCOUNT, 0, 0)
    if n <= 0:
        return []
    h = kernel32.OpenProcess(0x0008 | 0x0010 | 0x0020 | 0x0400, False, pid)   # VM_OPERATION|READ|WRITE|QUERY
    if not h:
        return []
    out = []
    mem = kernel32.VirtualAllocEx(h, None, 4096, 0x3000, 0x04)            # MEM_COMMIT|RESERVE, PAGE_READWRITE
    try:
        if not mem:
            return []
        txt = mem + 256
        for i in range(min(n, limit)):
            # LVITEMW 32-bit: mask, iItem, iSubItem, state, stateMask, pszText(u32), cchTextMax
            item = (ctypes.c_uint32 * 13)(0x1, i, 0, 0, 0, txt & 0xFFFFFFFF, 1024)
            kernel32.WriteProcessMemory(h, mem, item, ctypes.sizeof(item), None)
            k = user32.SendMessageW(hwnd, LVM_GETITEMTEXTW, i, mem)
            buf = ctypes.create_unicode_buffer(1025)
            kernel32.ReadProcessMemory(h, txt, buf, 2048, None)
            if k > 0:
                out.append(buf.value)
    except OSError:
        return out
    finally:
        if mem:
            kernel32.VirtualFreeEx(h, mem, 0, 0x8000)                      # MEM_RELEASE
        kernel32.CloseHandle(h)
    return out


def output_messages(pid):
    """Dòng trong ô Output của DIAScreen (danh sách nào có chữ 'Compil' thì lấy).
    14/10/2026: đọc HẾT (trước giới hạn 400) — project OTL-30A có ~2 700 dòng, dòng lỗi thật ('Memory calculation failed
    (file (CIN) access error)') nằm CUỐI nên bản cũ báo lỗi mà không có nội dung."""
    for top, _c, _t in top_windows(pid):
        for ch, cc, _ct in children(top):
            if cc == "SysListView32":
                rows = _list_texts(pid, ch, limit=20000)
                if any("ompil" in r for r in rows):
                    return rows
    return []


def compile_errors(rows):
    """Dòng lỗi thật trong Output (bỏ dòng tiến trình 'Compiling ... OK' và cảnh báo thanh cuộn lặp lại)."""
    keys = ("error", "Error", "fail", "Fail", "invalid", "Invalid")
    return [r for r in rows if any(k in r for k in keys) and "Check all error" not in r]


def snapshot(hwnd, png):
    """Chụp cửa sổ bằng PrintWindow (không kéo lên trước). Trả đường dẫn hoặc None."""
    try:
        import win32gui
        import win32ui
        from PIL import Image
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        w, hh = r - l, b - t
        dc = win32gui.GetWindowDC(hwnd)
        m = win32ui.CreateDCFromHandle(dc)
        s = m.CreateCompatibleDC()
        bm = win32ui.CreateBitmap()
        bm.CreateCompatibleBitmap(m, w, hh)
        s.SelectObject(bm)
        user32.PrintWindow(hwnd, s.GetSafeHdc(), 2)
        i = bm.GetInfo()
        Image.frombuffer("RGB", (i["bmWidth"], i["bmHeight"]), bm.GetBitmapBits(True), "raw", "BGRX", 0, 1).save(png)
        win32gui.DeleteObject(bm.GetHandle())
        s.DeleteDC()
        m.DeleteDC()
        win32gui.ReleaseDC(hwnd, dc)
        return png
    except Exception:  # noqa: BLE001 — chỉ để chẩn đoán
        return None


def close_no_save(pid, main, log, wait=30):
    """WM_CLOSE cửa sổ chính, hộp 'Do you want to save' -> No. Không giết tiến trình."""
    user32.PostMessageW(main, WM_CLOSE, 0, 0)
    t = time.time()
    while time.time() - t < wait:
        time.sleep(1)
        for _h, _t, texts, buttons in dialogs(pid):
            if click_button(buttons, "No", "Không"):
                log("  -> đóng DIAScreen, bấm No (không lưu): %r" % texts[:1])
        if pid not in dia_pids():
            return True
    return False


class CompileError(RuntimeError):
    """Biên dịch hỏng: .errors = dòng lỗi trong Output, .png = ảnh cửa sổ DIAScreen."""

    def __init__(self, msg, errors=None, png=None, rows=None):
        super().__init__(msg)
        self.errors, self.png, self.rows = errors or [], png, rows or []


class _Attached:
    """Bọc 1 DIAScreen đang chạy sẵn (không phải do mình bật)."""

    def __init__(self, pid):
        self.pid = pid

    def poll(self):
        return None if self.pid in dia_pids() else 0


def compile_dpa(dpa: str | None, keep_dir: str | None = None, wait_open=600, wait_build=420,
                log=print, attach=False, close=True):
    """attach=True: dùng DIAScreen đang mở sẵn (project đã nạp), không bật bản mới."""
    before = {d: os.path.getmtime(d) for d in glob.glob(os.path.join(OUT_ROOT, "out*"))}
    t0 = time.time()
    if attach:
        pids = dia_pids()
        if len(pids) != 1:
            raise RuntimeError("cần đúng 1 DIAScreen đang chạy để bám vào, thấy %d" % len(pids))
        proc = _Attached(pids[0])
        stem = "(đang mở)"
    else:
        dpa = os.path.abspath(dpa)
        if not os.path.isfile(dpa):   # 03/10/2026: file không có -> DIAScreen chờ trống 600 s
            raise FileNotFoundError("không có file .dpa: %s" % dpa)
        if dia_pids():
            raise RuntimeError("Đang có DIAScreen chạy — luật: chỉ 1 DIAScreen. Đóng nó trước.")
        proc = subprocess.Popen([DIA_EXE, dpa])
        proc.pid = proc.pid
        stem = os.path.splitext(os.path.basename(dpa))[0]
    main = None
    log("DIAScreen pid %d, chờ nạp %s ..." % (proc.pid, stem))
    while time.time() - t0 < wait_open:
        if proc.poll() is not None:
            raise RuntimeError("DIAScreen đã thoát")
        for h, t, texts, buttons in dialogs(proc.pid):
            log("  hộp thoại khi nạp: %r %r %r" % (t, texts, [b[1] for b in buttons]))
            # hộp hỏi khôi phục/autosave... -> chọn Không
            if click_button(buttons, "No", "Không", "Cancel"):
                log("  -> bấm No/Cancel")
        main = loaded_window(proc.pid)
        if main:
            break
        time.sleep(2)
    if not main:
        raise RuntimeError("DIAScreen không nạp được %s sau %ds" % (stem, wait_open))
    log("đã nạp sau %.0fs" % (time.time() - t0))
    time.sleep(3)
    user32.PostMessageW(main, WM_COMMAND, ID_COMPILE, 0)
    log("đã gửi ID_COMPILE")
    t1 = time.time()
    built = None
    cpu_hist = []                                   # (giờ, giây CPU) — biên dịch hỏng thì DIAScreen đứng yên
    while time.time() - t1 < wait_build:
        time.sleep(2)
        hong = False
        for h, t, texts, buttons in dialogs(proc.pid):
            log("  hộp thoại khi biên dịch: %r %r %r" % (t, texts, [b[1] for b in buttons]))
            m = re.search(r"Find (\d+) error", " ".join(texts))     # "Find 1 error(s)! 5 warning(s); ..."
            hong = hong or bool(m and int(m.group(1)) > 0)
            if click_button(buttons, "OK", "Yes", "Có"):
                log("  -> bấm OK/Yes")
        c = cpu_seconds(proc.pid)
        if c is not None or hong:
            now = time.time()
            cpu_hist = [x for x in cpu_hist if now - x[0] <= IDLE_WINDOW_S + 2] + [(now, c or 0)]
            if hong or (c is not None and now - t1 >= IDLE_AFTER_S and now - cpu_hist[0][0] >= IDLE_WINDOW_S
                    and c - cpu_hist[0][1] < IDLE_CPU_S and not any(
                        os.path.exists(os.path.join(d, "HMI.cin")) and os.path.getmtime(os.path.join(d, "HMI.cin")) > t1
                        for d in glob.glob(os.path.join(OUT_ROOT, "out*")))):
                rows = output_messages(proc.pid)
                errs = compile_errors(rows)
                png = None
                if keep_dir:
                    os.makedirs(keep_dir, exist_ok=True)
                    png = snapshot(main, os.path.join(keep_dir, "_loi_bien_dich.png"))
                log("BIÊN DỊCH HỎNG sau %.0fs (%s): %s" % (now - t1, "hộp báo lỗi" if hong else "DIAScreen đứng yên, không có HMI.cin", errs[:5]))
                if close and not attach:
                    close_no_save(proc.pid, main, log)
                raise CompileError("biên dịch hỏng: %s" % ("; ".join(errs[:5]) or "xem ảnh Output"),
                                   errors=errs, png=png, rows=rows[-40:])
        for d in glob.glob(os.path.join(OUT_ROOT, "out*")):
            cin = os.path.join(d, "HMI.cin")
            if os.path.exists(cin) and os.path.getmtime(cin) > t1 and \
                    (d not in before or os.path.getmtime(cin) > before.get(d, 0)):
                built = d
        if built:
            # chờ ghi xong (kích thước HMI.cin đứng yên)
            s1 = os.path.getsize(os.path.join(built, "HMI.cin"))
            time.sleep(3)
            if os.path.getsize(os.path.join(built, "HMI.cin")) == s1:
                break
    if not built:
        raise RuntimeError("không thấy kết quả biên dịch sau %ds" % wait_build)
    log("biên dịch xong sau %.0fs -> %s" % (time.time() - t1, built))
    if keep_dir:
        os.makedirs(keep_dir, exist_ok=True)
        for f in os.listdir(built):
            if f.split(".")[-1].lower() in ("cin", "img", "sci", "mlu", "rcp", "pkg", "logo", "dpk"):
                shutil.copy2(os.path.join(built, f), os.path.join(keep_dir, f))
        log("đã chép bản biên dịch -> %s" % keep_dir)
    if not close:
        return keep_dir or built
    # đóng DIAScreen
    user32.PostMessageW(main, WM_CLOSE, 0, 0)
    t2 = time.time()
    seen = {}
    LAST.update(sap=False, canh_bao_kho_anh=False)
    while proc.poll() is None and time.time() - t2 < 60:
        time.sleep(1)
        for h, t, texts, buttons in dialogs(proc.pid):
            key = " ".join(texts)[:120]
            seen[key] = seen.get(key, 0) + 1
            if seen[key] == 1:                      # mỗi hộp thoại chỉ ghi MỘT lần (từng in hàng trăm dòng lặp)
                log("  hộp thoại khi đóng: %r %r %r" % (t, texts, [b[1] for b in buttons]))
            if "ProcessException" in key:
                LAST["sap"] = True
            if "Picture Banks have not" in key:
                LAST["canh_bao_kho_anh"] = True
            if click_button(buttons, "No", "Không"):
                if seen[key] == 1:
                    log("  -> bấm No (không lưu)")
            else:
                click_button(buttons, "OK")
        if LAST["sap"] and sum(seen.values()) > 8:
            break
    if LAST["sap"] or LAST["canh_bao_kho_anh"]:
        log("⚠ DIAScreen %s khi đóng. Bản biên dịch đã có, nhưng FILE .dpa CÓ CẤU TRÚC LỖI: chạy dpa_validate "
            "(khoá ảnh sau PictureAlign, PIB Name không tên ảnh, màu '#RRGGBB')."
            % ("SẬP (ProcessException)" if LAST["sap"] else "báo thiếu kho ảnh"))
        _cleanup_after_crash(log)
    elif proc.poll() is None:
        log("DIAScreen chưa tự đóng — để nguyên, KHÔNG giết (có thể đang có hộp thoại)")
    return keep_dir or built


LAST = {"sap": False, "canh_bao_kho_anh": False}     # kết quả lần biên dịch gần nhất (dpa_build đọc)


def _cleanup_after_crash(log):
    """Sau khi sập, DIAScreen tự mở lại và treo ở hộp thoại: bấm OK / No rồi WM_CLOSE cửa sổ chính.
    Chỉ gửi thông điệp tới cửa sổ của DIAScreen; tối đa ~45 s."""
    for _ in range(12):
        pids = dia_pids()
        if not pids:
            return
        acted = False
        for pid in pids:
            for h, t, texts, buttons in dialogs(pid):
                if click_button(buttons, "OK", "No", "Không"):
                    acted = True
        time.sleep(3)
        if not acted:
            for pid in pids:
                for h, c, t in top_windows(pid):
                    if c.startswith("Afx:") and user32.IsWindowVisible(h):
                        user32.PostMessageW(h, WM_CLOSE, 0, 0)
            time.sleep(3)
    if dia_pids():
        log("DIAScreen vẫn còn sau khi dọn — để nguyên, KHÔNG giết")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    attach = "--attach" in sys.argv
    src = args[0]
    keep = args[1] if len(args) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "builds",
        os.path.splitext(os.path.basename(src))[0])
    print(compile_dpa(None if attach else src, keep, attach=attach,
                      close="--keep-open" not in sys.argv))
