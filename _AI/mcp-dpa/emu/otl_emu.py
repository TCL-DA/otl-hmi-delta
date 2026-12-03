"""Bộ mô phỏng HMI Delta chạy THẬT (HMIApp.exe của DIAScreen 1.8) — điều khiển từ Python.

Không qua giao diện DIAScreen, không gửi phím/chuột hệ thống:
  * bật HMIApp.exe với thư mục làm việc riêng (-w)
  * cáp truyền thông = named pipe qua DLL đệm otlKernelWin.dll (xem shim/)
  * chụp màn = PrintWindow vào đúng cửa sổ bộ mô phỏng
  * chạm màn = PostMessage WM_LBUTTONDOWN/UP vào đúng cửa sổ đó

Dùng:
    from otl_emu import Emu
    emu = Emu()                       # thư mục làm việc mặc định emu/work
    emu.prepare(compiled_dir)         # chép bản biên dịch (HMI.cin/IMG/sci/mlu...)
    emu.start()
    emu.shot('man.png'); emu.tap(100, 200)
    emu.stop()
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import shutil
import struct
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
# 06/11/2026 (may moi chi co DIAScreen 1.9): lay ban DIAScreen dang cai tu dia_compile (cao nhat), het pin cung 1.8.
import dia_compile as _DC
DIA = os.path.join(r"C:\Program Files (x86)\Delta Industrial Automation\DIAStudio", _DC.BAN_DIA)
EMU_BIN_DIR = DIA + r"\ScrEditApp\Emulator\100_Series\100"
EMU_EXE = EMU_BIN_DIR + r"\HMIApp.exe"
EMU_TEMPLATE = os.path.join(r"C:\ProgramData\Delta Industrial Automation\DIAStudio", _DC.BAN_DIA, r"ScrEditApp\Emulator")
ONLINE_DRV = DIA + r"\ScrEditApp\Emulator\OnLine\100_Series"
OFFLINE_DRV = DIA + r"\ScrEditApp\Emulator\OffLine\100_Series"
SHIM_DIR = os.path.join(HERE, "shim")
WORK = os.path.join(HERE, "work")
# Bộ nhớ GIỮ ĐIỆN của panel mô phỏng: HMIApp ghi $M NGAY vào work\MM.db (sqlite, bảng HMI_MM(addr, value)) —
# đo 03/10/2026: ghi $M52=215 -> 2 s sau đã có trong file, tắt ngang (kill) vẫn còn. Như panel thật ($M là
# vùng nhớ không mất khi tắt), mỗi "máy" giữ 1 bản ở emu\state\<khoá>\MM.db; khoá = tên bản dịch bỏ đuôi -vNN
# (OTL-30A-AI-1002-v24 và -v25 dùng chung cài đặt, như nạp chương trình mới xuống cùng 1 panel).
STATE_DIR = os.path.join(HERE, "state")
STATE_MARK = "OTL_STATE_KEY.txt"           # trong work: khoá của phiên đang/đã chạy (để cứu khi bị tắt ngang)


def state_key(compiled_dir: str) -> str:
    import re
    stem = os.path.basename(os.path.normpath(compiled_dir))
    return re.sub(r"-v\d+$", "", stem) or stem


def read_mm(db_path: str) -> dict:
    """$M đã lưu: {số: giá trị} (đọc bản sao để không đụng file HMIApp đang mở)."""
    import sqlite3
    import tempfile
    if not os.path.exists(db_path):
        return {}
    tmp = os.path.join(tempfile.gettempdir(), "otl_mm_peek.db")
    shutil.copy2(db_path, tmp)
    con = sqlite3.connect(tmp)
    try:
        return {int(a): int(v) for a, v in con.execute("select * from HMI_MM").fetchall()}
    finally:
        con.close()


def _copy_db(src: str, dst: str):
    """Chép sqlite NHẤT QUÁN kể cả khi HMIApp đang ghi (API backup của sqlite)."""
    import sqlite3
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    a, b = sqlite3.connect(src), sqlite3.connect(dst + ".tmp")
    try:
        a.backup(b)
    finally:
        b.close()
        a.close()
    os.replace(dst + ".tmp", dst)

# Mã model trong conf/hmi.conf (đo từ file .dpa: 268505088 = DOP-110WS, 268505090 = DOP-110CS)
MODEL_CODE = {"DOP-110WS": 0x10011000, "DOP-110CS": 0x10011002}

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32")
_EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
WM_LBUTTONDOWN, WM_LBUTTONUP, WM_MOUSEMOVE, WM_CLOSE = 0x0201, 0x0202, 0x0200, 0x0010
MK_LBUTTON = 0x0001


# ---------------------------------------------------------------- driver vá
def patch_driver(src_dll: str, dst: str) -> str:
    """Chép driver OnLine của Delta, đổi tên DLL nhập hmiKernelWin.dll -> otlKernelWin.dll.

    Hai tên cùng 16 ký tự nên chỉ thay byte tại chỗ, không xê dịch gì trong PE.
    """
    import pefile

    raw = bytearray(open(src_dll, "rb").read())
    pe = pefile.PE(data=bytes(raw))
    done = 0
    for d in pe.DIRECTORY_ENTRY_IMPORT:
        if d.dll.lower() == b"hmikernelwin.dll":
            off = pe.get_offset_from_rva(d.struct.Name)
            assert raw[off:off + 16].lower() == b"hmikernelwin.dll"
            raw[off:off + 16] = b"otlKernelWin.dll"
            done += 1
    if not done:
        raise RuntimeError("driver %s không nhập hmiKernelWin.dll" % src_dll)
    with open(dst, "wb") as f:
        f.write(raw)
    return dst


def emu_env() -> dict:
    """Môi trường chạy HMIApp: DLL đệm đứng đầu PATH + qwindows.dll đã vá lọc font.

    BẪY (02/10/2026): Qt 5.5.1 của bộ mô phỏng sập khi duyệt họ font ISOC* do
    AutoCAD/Inventor cài -> phải dùng qtplugins/platforms/qwindows.dll (nhập OTLGD.dll).
    """
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([SHIM_DIR, EMU_BIN_DIR, DIA + r"\ScrEditApp\Emulator", DIA,
                                   DIA + r"\ScrEditApp"]) + os.pathsep + env.get("PATH", "")
    env["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(HERE, "qtplugins", "platforms")
    env.setdefault("OTL_EMU_FONT_BLOCK", "ISOC")
    env.setdefault("OTL_EMU_FONT_ALLOW", ",".join(FONT_ALLOW))
    return env


# Font cho Qt của bộ mô phỏng thấy. Project OTL-30A dùng: Arial, Arial Black, Arial Narrow,
# Tahoma, Verdana (đếm từ .dpa 02/10/2026). Phần còn lại là font nền của Windows/Delta.
FONT_ALLOW = ["Arial", "Arial Black", "Arial Narrow", "Tahoma", "Verdana", "Segoe UI",
              "MS Shell Dlg", "MS Shell Dlg 2", "Microsoft Sans Serif", "MS Sans Serif",
              "Times New Roman", "Courier New", "Consolas", "Lucida Console", "Calibri",
              "Droid Sans", "Droid Sans Fallback", "SimSun", "NSimSun", "MingLiU", "PMingLiU",
              "Microsoft JhengHei", "Microsoft YaHei", "Segoe UI Symbol", "Symbol",
              "Wingdings", "Webdings", "Marlett"]


# ---------------------------------------------------------------- cửa sổ
def _windows_of(pid: int):
    out = []

    def cb(h, _):
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(h):
            n = user32.GetWindowTextLengthW(h)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(h, buf, n + 1)
            out.append((h, buf.value))
        return True

    user32.EnumWindows(_EnumProc(cb), 0)
    return out


def _capture(hwnd, path=None, client=True):
    from PIL import Image

    r = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    hdc = user32.GetWindowDC(hwnd)
    mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)

    class BIH(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG),
                    ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                    ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
                    ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD)]

    bi = BIH()
    bi.biSize = ctypes.sizeof(bi)
    bi.biWidth, bi.biHeight, bi.biPlanes, bi.biBitCount = w, -h, 1, 32
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, hdc)
    if client:
        # cắt khung: lấy đúng vùng client (bỏ thanh tiêu đề + viền)
        cr = wt.RECT()
        user32.GetClientRect(hwnd, ctypes.byref(cr))
        pt = wt.POINT(0, 0)
        user32.ClientToScreen(hwnd, ctypes.byref(pt))
        ox, oy = pt.x - r.left, pt.y - r.top
        if cr.right > 0 and cr.bottom > 0 and 0 <= ox < w and 0 <= oy < h:
            img = img.crop((ox, oy, min(w, ox + cr.right), min(h, oy + cr.bottom)))
    if path:
        img.save(path)
    return img


# ---------------------------------------------------------------- bộ mô phỏng
class Emu:
    def __init__(self, work: str = WORK):
        self.work = work
        self.proc: subprocess.Popen | None = None
        self.hwnd = None
        self.title = ""
        self.state_key: str | None = None
        self.state_restored = False

    # -- bộ nhớ giữ điện ($M)
    def state_path(self, key: str | None = None) -> str | None:
        key = key or self.state_key
        return os.path.join(STATE_DIR, key, "MM.db") if key else None

    def save_state(self) -> dict:
        """Cất $M hiện tại (work\\MM.db) về kho của máy. Gọi được cả khi đang chạy."""
        src = os.path.join(self.work, "MM.db")
        dst = self.state_path()
        if not dst or not os.path.exists(src):
            return {"luu": False}
        _copy_db(src, dst)
        return {"luu": True, "khoa": self.state_key, "file": dst, "so_o_M": len(read_mm(dst))}

    def _rescue_previous(self):
        """Phiên trước bị tắt ngang (MCP sập, kill_stale…): cất MM.db còn trong work về đúng kho của nó."""
        mark = os.path.join(self.work, STATE_MARK)
        src = os.path.join(self.work, "MM.db")
        if os.path.exists(mark) and os.path.exists(src):
            key = open(mark, encoding="utf-8").read().strip()
            if key:
                _copy_db(src, os.path.join(STATE_DIR, key, "MM.db"))

    def kill_stale(self):
        """Tắt HMIApp/board ảo CÒN SÓT do chính bộ công cụ này bật (nhận theo '-w <emu/work>')."""
        import psutil
        w = self.work.replace("\\", "/").rstrip("/").lower()
        n = 0
        for p in psutil.process_iter(["name", "cmdline"]):
            try:
                name = (p.info["name"] or "").lower()
                cmd = " ".join(p.info["cmdline"] or []).replace("\\", "/").lower()
                if (name == "hmiapp.exe" and w in cmd) or name == "otl_fw_sim.exe":
                    p.kill()
                    n += 1
            except Exception:  # noqa: BLE001
                pass
        if n:
            time.sleep(1.0)
        return n

    # -- chuẩn bị thư mục làm việc
    def prepare(self, compiled_dir: str | None = None, model: str | None = None,
                mode: str = "link", driver: str = "ModbusSlaveRTU.dll",
                link_file: str = "PLCComm2.o", state: str | bool | None = True, fresh_state: bool = False):
        """Dựng emu/work từ mẫu ProgramData của DIAScreen + bản biên dịch.

        compiled_dir: thư mục có HMI.cin, HMI.IMG, HMI.sci, HMI.mlu, (HMI.rcp/EnRecipe.rcp).
        (tự tắt HMIApp/board ảo còn sót của chính bộ công cụ trước khi dựng)
        mode:
          "link"  (mặc định, ỔN ĐỊNH) - driver otl_link.dll bọc bộ nhớ giả lập OffLine của
                  Delta; bên ngoài đọc/ghi W/B qua pipe \\\\.\\pipe\\otl_hmi_link (LinkClient).
          "slave" - driver slave OnLine thật + cáp ảo otlKernelWin (Modbus RTU qua pipe).
                  02/10/2026: HMIApp SẬP sau ~2,5 s ở PollingThd — chỉ để nghiên cứu.
        state: True = nhớ $M theo máy (khoá = tên bản dịch bỏ -vNN) · chuỗi = khoá tự đặt · False = không nhớ.
        fresh_state: bỏ $M đã nhớ của máy này (như panel mới xuất xưởng).
        """
        self.kill_stale()
        self._rescue_previous()
        os.makedirs(self.work, exist_ok=True)
        for name in ("conf", "res", "i18n"):
            src = os.path.join(EMU_TEMPLATE, name)
            dst = os.path.join(self.work, name)
            if os.path.isdir(src) and not os.path.isdir(dst):
                shutil.copytree(src, dst)
        for name in ("DeltaDefaultCht.ttf", "DeltaDefaultEng.ttf", "iconEmu.ico", "diaclouddisabled"):
            src = os.path.join(EMU_TEMPLATE, name)
            if os.path.exists(src) and not os.path.exists(os.path.join(self.work, name)):
                shutil.copy2(src, os.path.join(self.work, name))
        hmi = os.path.join(self.work, "HMI-000")
        if compiled_dir:
            if os.path.isdir(hmi):
                shutil.rmtree(hmi)
            os.makedirs(hmi)
            mapping = {"HMI.cin": "HMI.cin", "HMI.IMG": "HMI.Img", "HMI.Img": "HMI.Img",
                       "HMI.sci": "HMI.sci", "HMI.mlu": "HMI.mlu", "HMI.rcp": "Recipe.rcp",
                       "Recipe.rcp": "Recipe.rcp", "EnRecipe.rcp": "EnRecipe.rcp"}
            for f in os.listdir(compiled_dir):
                if f in mapping:
                    shutil.copy2(os.path.join(compiled_dir, f), os.path.join(hmi, mapping[f]))
            # trạng thái panel cũ (db) phải xoá để panel coi như vừa nạp chương trình mới
            for f in ("system.db", "MM.db", STATE_MARK):
                p = os.path.join(self.work, f)
                if os.path.exists(p):
                    os.remove(p)
            # ... TRỪ $M (giữ điện): khôi phục bản đã nhớ của máy này
            self.state_key = (state if isinstance(state, str) else state_key(compiled_dir)) if state else None
            self.state_restored = False
            if self.state_key:
                saved = self.state_path()
                if fresh_state and os.path.exists(saved):
                    os.remove(saved)
                if os.path.exists(saved):
                    shutil.copy2(saved, os.path.join(self.work, "MM.db"))
                    self.state_restored = True
                with open(os.path.join(self.work, STATE_MARK), "w", encoding="utf-8") as fh:
                    fh.write(self.state_key)
        os.makedirs(hmi, exist_ok=True)
        if mode == "slave":
            patch_driver(os.path.join(ONLINE_DRV, driver), os.path.join(hmi, link_file))
        else:
            shutil.copy2(OFFLINE_DRV + r"\ModbusRTU.dll", os.path.join(hmi, "otl_link_real.dll"))
            shutil.copy2(os.path.join(SHIM_DIR, "otl_link.dll"), os.path.join(hmi, link_file))
        flag = os.path.join(self.work, "LetMeRunOnlineMode")
        if os.path.exists(flag):
            os.remove(flag)
        if model:
            conf = os.path.join(self.work, "conf", "hmi.conf")
            txt = open(conf, encoding="latin1").read().splitlines()
            txt = [("MODEL=0x%08X" % MODEL_CODE[model]) if t.startswith("MODEL=") else t for t in txt]
            open(conf, "w", encoding="latin1", newline="\n").write("\n".join(txt) + "\n")
        return hmi

    # -- chạy / dừng
    def start(self, wait: float = 20.0, trace: bool = False):
        env = emu_env()
        if trace:
            env["OTL_EMU_TRACE"] = "1"
        w = self.work.replace("\\", "/").rstrip("/") + "/"
        self.proc = subprocess.Popen([EMU_EXE, "-w", w], cwd=self.work, env=env)
        t0 = time.time()
        while time.time() - t0 < wait:
            time.sleep(0.5)
            if self.proc.poll() is not None:
                raise RuntimeError("HMIApp thoát mã 0x%08X" % (self.proc.returncode & 0xFFFFFFFF))
            if self._find_window():
                return self
        raise RuntimeError("HMIApp không hiện cửa sổ sau %.0fs" % wait)

    def _find_window(self):
        """Cửa sổ chính có tiêu đề 'Delta ... Emulator' và vùng client đủ lớn."""
        for h, t in _windows_of(self.proc.pid):
            cr = wt.RECT()
            user32.GetClientRect(h, ctypes.byref(cr))
            if "Emulator" in t and cr.right >= 320 and cr.bottom >= 200:
                self.hwnd, self.title = h, t
                return h
        return None

    def windows(self):
        out = []
        for h, t in _windows_of(self.proc.pid):
            r = wt.RECT()
            user32.GetWindowRect(h, ctypes.byref(r))
            out.append((h, t, (r.left, r.top, r.right - r.left, r.bottom - r.top)))
        return out

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self):
        if self.alive():
            self.proc.kill()
            self.proc.wait(5)
        self.proc = None
        try:
            self.save_state()          # $M giữ lại cho lần bật sau
        except Exception:  # noqa: BLE001
            pass

    # -- nhìn + chạm
    def shot(self, path: str | None = None):
        if not self.hwnd or not user32.IsWindow(self.hwnd):
            self._find_window()
        return _capture(self.hwnd, path)

    def _client_lparam(self, x: int, y: int) -> int:
        return (int(y) & 0xFFFF) << 16 | (int(x) & 0xFFFF)

    def tap(self, x: int, y: int, hold: float = 0.08):
        """Chạm tại toạ độ màn HMI (pixel 1024x600 = toạ độ client)."""
        lp = self._client_lparam(x, y)
        user32.PostMessageW(self.hwnd, WM_MOUSEMOVE, 0, lp)
        user32.PostMessageW(self.hwnd, WM_LBUTTONDOWN, MK_LBUTTON, lp)
        time.sleep(hold)
        user32.PostMessageW(self.hwnd, WM_LBUTTONUP, 0, lp)

    def press(self, x: int, y: int, seconds: float):
        """Giữ nút (nút giữ-1-giây xác nhận...)."""
        self.tap(x, y, hold=seconds)


# ---------------------------------------------------------------- bộ nhớ link qua pipe
class LinkClient:
    """Đọc/ghi thẳng bộ nhớ link 2 của HMI mô phỏng (thanh ghi W4xxxx, bit B) — vai board STM32.

    Địa chỉ dùng ĐÚNG như trong .dpa: W40015 -> reg=40015; B6 -> bit=6.
    (Firmware dùng địa chỉ gửi = số - 1 qua ModbusMaster; ở đây không trừ.)
    """

    def __init__(self, name: str = r"\\.\pipe\otl_hmi_link"):
        self.name = name
        self.h = None

    def open(self, wait: float = 15.0):
        t0 = time.time()
        while time.time() - t0 < wait:
            h = k32.CreateFileW(self.name, 0xC0000000, 0, None, 3, 0, None)
            if h and h != INVALID:
                mode = wt.DWORD(2)  # PIPE_READMODE_MESSAGE
                k32.SetNamedPipeHandleState(h, ctypes.byref(mode), None, None)
                self.h = h
                return self
            time.sleep(0.2)
        raise RuntimeError("không nối được %s (HMIApp chưa nạp driver otl_link?)" % self.name)

    def close(self):
        if self.h:
            k32.CloseHandle(self.h)
            self.h = None

    def _call(self, frame: bytes, want: int) -> bytes:
        n = wt.DWORD()
        if not k32.WriteFile(self.h, frame, len(frame), ctypes.byref(n), None):
            raise OSError("ghi pipe lỗi %d" % ctypes.get_last_error())
        buf = ctypes.create_string_buffer(want + 16)
        k32.ReadFile(self.h, buf, want + 16, ctypes.byref(n), None)
        out = buf.raw[:n.value]
        if not out or out[0] != 1:
            raise IOError("driver từ chối: %s" % frame[:8].hex(" "))
        return out[1:]

    def read_words(self, reg: int, count: int = 1):
        r = self._call(struct.pack("<cBiH", b"R", 0, reg, count), 2 * count)
        return list(struct.unpack("<%dH" % count, r[:2 * count]))

    def write_words(self, reg: int, values):
        values = [int(v) & 0xFFFF for v in values]
        self._call(struct.pack("<cBiH", b"W", 0, reg, len(values)) +
                   struct.pack("<%dH" % len(values), *values), 0)

    # Bit: driver giả lập của Delta chỉ xử lý đúng 1 bit mỗi lệnh (đo 02/10/2026: ghi 6 bit
    # 1 lệnh thì chỉ bit đầu ăn) -> lặp từng bit, giống HMIApp tự làm.
    def read_bits(self, bit: int, count: int = 1):
        out = []
        for i in range(count):
            r = self._call(struct.pack("<cBiH", b"R", 1, bit + i, 1), 1)
            out.append(r[0] & 1)
        return out

    def write_bits(self, bit: int, values):
        for i, v in enumerate(values):
            self._call(struct.pack("<cBiH", b"W", 1, bit + i, 1) + bytes([1 if v else 0]), 0)


# ---------------------------------------------------------------- Modbus TCP của HMIApp
class TcpMaster:
    """Modbus TCP tới máy chủ Modbus có sẵn trong HMIApp (cổng 502).

    Bảng ánh xạ (mục [Modbus_TCP_Server] trong HMI.cin của OTL-30A):
      thanh ghi 4x số 1..1024  -> $0..$1023      (địa chỉ gửi a = $a)
      thanh ghi 4x số 2001..3024 -> $M0..$M1023  (địa chỉ gửi 2000+n = $Mn — firmware đọc 2001 = $M1)
      coil 1..1024 -> $2000.0.. ; coil 1025..2048 -> $M200.0..
    ⚠ Trên bộ mô phỏng, W4xxxx/B của {Link2} nằm trong driver otl_link (dùng LinkClient),
      KHÔNG trùng $ như panel thật. $M (cài đặt) thì đúng ở đây.
    """

    def __init__(self, host="127.0.0.1", port=502, unit=1, timeout=2.0):
        self._addr, self._timeout = (host, port), timeout
        self._connect()
        self.unit = unit
        self.tid = 0

    def _connect(self):
        import socket
        self.sock = socket.create_connection(self._addr, timeout=self._timeout)

    def close(self):
        self.sock.close()

    def _tx(self, pdu: bytes) -> bytes:
        # HMIApp tự đóng kết nối TCP 502 để lâu không dùng (đo 03/10/2026: đọc $M sau ~40 s nghỉ bị
        # WinError 10053). Nối lại và gửi lại MỘT lần; lỗi lần hai thì để nổi lên.
        try:
            return self._tx_once(pdu)
        except OSError:
            try:
                self.sock.close()
            except OSError:
                pass
            self._connect()
            return self._tx_once(pdu)

    def _tx_once(self, pdu: bytes) -> bytes:
        self.tid = (self.tid + 1) & 0xFFFF
        self.sock.sendall(struct.pack(">HHHB", self.tid, 0, len(pdu) + 1, self.unit) + pdu)
        hdr = b""
        while len(hdr) < 7:
            chunk = self.sock.recv(7 - len(hdr))
            if not chunk:
                raise ConnectionResetError("HMIApp đóng kết nối Modbus TCP")
            hdr += chunk
        tid, proto, ln, unit = struct.unpack(">HHHB", hdr)
        body = b""
        while len(body) < ln - 1:
            body += self.sock.recv(ln - 1 - len(body))
        if body[0] & 0x80:
            raise IOError("Modbus TCP ngoại lệ %d (FC %d)" % (body[1], body[0] & 0x7F))
        return body

    def read_holding(self, addr: int, count: int = 1):
        r = self._tx(struct.pack(">BHH", 3, addr, count))
        return list(struct.unpack(">%dH" % count, r[2:2 + 2 * count]))

    def write_register(self, addr: int, value: int):
        self._tx(struct.pack(">BHH", 6, addr, value & 0xFFFF))

    def write_registers(self, addr: int, values):
        values = [v & 0xFFFF for v in values]
        self._tx(struct.pack(">BHHB", 16, addr, len(values), 2 * len(values)) +
                 struct.pack(">%dH" % len(values), *values))

    # tiện: $Mn
    def read_M(self, n: int, count: int = 1):
        return self.read_holding(2000 + n, count)

    def write_M(self, n: int, values):
        self.write_registers(2000 + n, list(values) if not isinstance(values, int) else [values])


# ---------------------------------------------------------------- Modbus RTU qua pipe
def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.CreateFileW.restype = wt.HANDLE
k32.PeekNamedPipe.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD),
                              ctypes.POINTER(wt.DWORD), ctypes.POINTER(wt.DWORD)]
INVALID = wt.HANDLE(-1).value


class PipeMaster:
    """Modbus RTU master nói qua \\\\.\\pipe\\otl_hmi_com<N> — đóng vai board STM32."""

    def __init__(self, comm_no: int = 2, unit: int = 1, timeout: float = 0.5):
        self.name = r"\\.\pipe\otl_hmi_com%d" % comm_no
        self.unit = unit
        self.timeout = timeout
        self.h = None
        self.stats = {"ok": 0, "timeout": 0, "exc": 0}

    def open(self, wait: float = 10.0):
        t0 = time.time()
        while time.time() - t0 < wait:
            h = k32.CreateFileW(self.name, 0xC0000000, 0, None, 3, 0, None)
            if h and h != INVALID:
                self.h = h
                return self
            time.sleep(0.2)
        raise RuntimeError("không nối được %s (bộ mô phỏng chưa chạy driver?)" % self.name)

    def close(self):
        if self.h:
            k32.CloseHandle(self.h)
            self.h = None

    def _write(self, data: bytes):
        n = wt.DWORD()
        if not k32.WriteFile(self.h, data, len(data), ctypes.byref(n), None):
            raise OSError("WriteFile lỗi %d" % ctypes.get_last_error())

    def _avail(self) -> int:
        a = wt.DWORD()
        if not k32.PeekNamedPipe(self.h, None, 0, None, ctypes.byref(a), None):
            raise OSError("PeekNamedPipe lỗi %d" % ctypes.get_last_error())
        return a.value

    def _read(self, n: int) -> bytes:
        buf = ctypes.create_string_buffer(n)
        got = wt.DWORD()
        k32.ReadFile(self.h, buf, n, ctypes.byref(got), None)
        return buf.raw[:got.value]

    def transact(self, pdu: bytes, expect: int | None = None) -> bytes:
        """Gửi 1 khung, chờ trả lời. expect = độ dài khung trả lời nếu biết trước."""
        adu = bytes([self.unit]) + pdu
        adu += struct.pack("<H", crc16(adu))
        # bỏ rác còn sót
        while self._avail():
            self._read(self._avail())
        self._write(adu)
        t0 = time.time()
        rx = b""
        last = t0
        while time.time() - t0 < self.timeout:
            a = self._avail()
            if a:
                rx += self._read(a)
                last = time.time()
                if len(rx) >= 5 and rx[1] & 0x80:
                    break
                if expect and len(rx) >= expect:
                    break
            elif rx and time.time() - last > 0.02:
                break
            else:
                time.sleep(0.001)
        if not rx:
            self.stats["timeout"] += 1
            raise TimeoutError("HMI không trả lời %s" % pdu[:1].hex())
        if crc16(rx[:-2]) != struct.unpack("<H", rx[-2:])[0]:
            raise IOError("sai CRC: %s" % rx.hex(" "))
        if rx[1] & 0x80:
            self.stats["exc"] += 1
            raise IOError("HMI báo ngoại lệ %d cho FC %d" % (rx[2], rx[1] & 0x7F))
        self.stats["ok"] += 1
        return rx[1:-2]

    # Địa chỉ ở đây là địa chỉ GỬI (= số thanh ghi - 1), giống thư viện ModbusMaster trong firmware
    def read_holding(self, addr: int, count: int = 1):
        r = self.transact(struct.pack(">BHH", 3, addr, count), expect=5 + 2 * count)
        return list(struct.unpack(">%dH" % count, r[2:2 + 2 * count]))

    def write_register(self, addr: int, value: int):
        self.transact(struct.pack(">BHH", 6, addr, value & 0xFFFF), expect=8)

    def write_registers(self, addr: int, values):
        values = [v & 0xFFFF for v in values]
        pdu = struct.pack(">BHHB", 16, addr, len(values), 2 * len(values))
        pdu += struct.pack(">%dH" % len(values), *values)
        self.transact(pdu, expect=8)

    def read_coils(self, addr: int, count: int = 1):
        r = self.transact(struct.pack(">BHH", 1, addr, count), expect=5 + (count + 7) // 8)
        bits = []
        for i in range(count):
            bits.append((r[2 + i // 8] >> (i % 8)) & 1)
        return bits

    def write_coil(self, addr: int, on: bool):
        self.transact(struct.pack(">BHH", 5, addr, 0xFF00 if on else 0), expect=8)
