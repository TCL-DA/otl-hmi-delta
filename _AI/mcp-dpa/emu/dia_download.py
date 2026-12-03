"""NẠP HMI XUỐNG PANEL QUA DÂY MẠNG bằng DIAScreen 1.8 — MỘT LỆNH, không chuột/phím hệ thống (14/10/2026).

Rút từ lần nạp HMI máy điện 14/10 (mất ~40 phút làm tay từng bước). Các bước, mỗi bước đều kiểm kết quả:
  1. Kiểm DOPSoft.ini SẠCH (chỉ ĐỌC — ⛔ không bao giờ sửa tay file này: DIAScreen ghi lệch cả file khi thoát ->
     HMIPackagesInfoFileName / Language / SkinPath hỏng -> mọi biên dịch báo 'Memory calculation failed (file (CIN) access error)').
  2. Chép .dpa ra bản SAO trong emu/work/nap (DIAScreen 'Save all data' lưu đè file đang mở khi Download).
  3. Mở bản sao, chọn đường nạp Ethernet trong hộp Environment (WM_COMMAND 50086 + BM_CLICK radio + OK; hỏi đổi ngôn ngữ -> No).
     ⛔ 19999 (ID_COMM_PARAMETER) là 'Device Communication' của PROJECT, KHÔNG phải đường nạp.
  4. WM_COMMAND ID_DOWNLOAD 50068 -> biên dịch; 'Find N error(s)' với N > 0 thì đọc HẾT bảng Output và dừng.
  5. Hộp 'HMI Selection' vẽ bằng Qt (không ô Win32): UI Automation bật 'Automatic search', chờ dòng có IP panel;
     Qt chỉ nhận 'đã chọn' khi có cú nhấn chuột -> PostMessage WM_LBUTTONDOWN/UP vào ĐÚNG hwnd Qt của hộp (không SendInput,
     không thể rơi sang app khác); rồi Invoke 'Start transfer' (thu=True: Invoke 'Close', không nạp).
  6. Chờ truyền xong (hết hộp thoại), chờ panel khởi động lại (cổng 502 mất rồi có lại), đóng DIAScreen không lưu.

Dùng:  python dia_download.py <file.dpa> [ip] [--thu]
LUẬT: chỉ nạp khi chủ máy BẢO nạp; mỗi lúc chỉ MỘT DIAScreen.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import shutil
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dia_compile as D  # noqa: E402

# 06/11/2026 (may moi chi co DIAScreen 1.9): theo ban DIAScreen dang cai, het ghim 1.8.
INI = os.path.join(r"C:\ProgramData\Delta Industrial Automation\DIAStudio", D.BAN_DIA, "DOPSoft.ini")
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "nap")
ID_ENVIRONMENT, ID_DOWNLOAD = 50086, 50068
WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON, BM_GETCHECK = 0x0201, 0x0202, 0x0001, 0x00F0
IP_MAC_DINH = "169.254.116.153"
DONG_THAY = []            # mọi ô bảng HMI Selection của lần dò gần nhất (chẩn đoán)
u32 = ctypes.windll.user32


class LoiNap(RuntimeError):
    pass


def kiem_ini():
    """DOPSoft.ini có sạch không (chỉ đọc). Trả danh sách lỗi; [] = sạch."""
    try:
        with open(INI, "rb") as f:
            b = f.read()
    except OSError as e:
        return ["không đọc được DOPSoft.ini: %s" % e]
    kv = {}
    for line in b.decode("latin1").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            kv[k.strip()] = v.strip()
    loi = []
    if not kv.get("HMIPackagesInfoFileName", "").startswith("HMIPackages_"):
        loi.append("HMIPackagesInfoFileName=%r (đúng: HMIPackages_<ban>.xml)" % kv.get("HMIPackagesInfoFileName"))
    for k in ("Language", "SkinPath", "OutputPath"):
        if not kv.get(k):
            loi.append("%s trống" % k)
    ci = kv.get("CommInterface", "")
    if not ci.isdigit() or int(ci) > 3:
        loi.append("CommInterface=%r lạ" % ci)
    if b.count(b"\n") and b.count(b"\r\n") != b.count(b"\n"):
        loi.append("mất CRLF (file bị ghi bằng sed/Git Bash?)")
    return loi


def _cho(dk, giay, buoc=0.5):
    t0 = time.time()
    while time.time() - t0 < giay:
        r = dk()
        if r:
            return r
        time.sleep(buoc)
    return None


def _hop(pid, tieu_de=None, chua=None):
    for h, t, texts, buttons in D.dialogs(pid):
        if (tieu_de is None or t == tieu_de) and (chua is None or any(chua in x for x in texts)):
            return h, t, texts, buttons
    return None


def _nut_con(hwnd, chu):
    out = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(h, _l):
        b = ctypes.create_unicode_buffer(256)
        u32.GetWindowTextW(h, b, 256)
        if b.value == chu:
            out.append(h)
        return True
    u32.EnumChildWindows(hwnd, cb, 0)
    return out[0] if out else None


def chon_ethernet(pid, main, log):
    u32.PostMessageW(main, D.WM_COMMAND, ID_ENVIRONMENT, 0)
    env = _cho(lambda: _hop(pid, "Environment"), 20)
    if not env:
        raise LoiNap("không mở được hộp Environment")
    eth = _nut_con(env[0], "Ethernet")
    if not eth:
        raise LoiNap("hộp Environment không có nút Ethernet")
    if u32.SendMessageW(eth, BM_GETCHECK, 0, 0) != 1:
        u32.PostMessageW(eth, D.BM_CLICK, 0, 0)
        time.sleep(0.5)
    if u32.SendMessageW(eth, BM_GETCHECK, 0, 0) != 1:
        raise LoiNap("chọn Ethernet không ăn")
    D.click_button(env[3], "OK")
    for _ in range(10):
        time.sleep(0.6)
        hoi = _hop(pid, chua="language")
        if hoi:
            D.click_button(hoi[3], "No")
            log("  hỏi đổi ngôn ngữ -> No")
        if not _hop(pid, "Environment"):
            log("đường nạp = Ethernet")
            return
    raise LoiNap("hộp Environment không đóng")


def _bang_hmi(ip):
    import uiautomation as A
    w = A.WindowControl(searchDepth=3, Name="HMI Selection")
    if not w.Exists(1):
        return None
    cb = w.CheckBoxControl(Name="Automatic search")
    if cb.Exists(1) and cb.GetTogglePattern().ToggleState != 1:
        cb.GetTogglePattern().Toggle()
    hang = [c for c in w.TableControl().GetChildren() if c.ControlTypeName == "DataItemControl"]
    global DONG_THAY
    DONG_THAY = [c.Name for c in hang]            # 06/11/2026: nhớ CẢ BẢNG để báo lỗi nói được "thấy gì"
    o = [c for c in hang if c.Name == ip]
    return (w, o[0]) if o else None


def _cham_qt(hop_hwnd, o):
    """PostMessage nhấn chuột vào ô Qt — vào đúng hwnd Qt con của hộp, không đụng chuột thật."""
    qt = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(h, _l):
        c = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(h, c, 64)
        if c.value.startswith("Qt") and u32.IsWindowVisible(h):
            qt.append(h)
        return True
    u32.EnumChildWindows(hop_hwnd, cb, 0)
    if len(qt) != 1:
        raise LoiNap("hộp HMI Selection: thấy %d cửa sổ Qt (cần 1)" % len(qt))
    r = o.BoundingRectangle
    pt = wt.POINT((r.left + r.right) // 2, (r.top + r.bottom) // 2)
    u32.ScreenToClient(qt[0], ctypes.byref(pt))
    lp = (pt.y << 16) | (pt.x & 0xFFFF)
    u32.PostMessageW(qt[0], WM_LBUTTONDOWN, MK_LBUTTON, lp)
    time.sleep(0.08)
    u32.PostMessageW(qt[0], WM_LBUTTONUP, 0, lp)


def _cong_502(ip):
    try:
        socket.create_connection((ip, 502), 1).close()
        return True
    except OSError:
        return False


MAT_KHAU_CAP10 = ("22121997", "12345678")   # HUONG-DAN-NAP.txt: thử lần lượt, sai cả hai thì DỪNG (Delta khoá nếu sai nhiều)
WM_SETTEXT = 0x000C


def _o_nhap(hwnd):
    return [h for h, c, _t in D.children(hwnd) if c == "Edit"]


def _xu_ly_hop_truyen(pid, tt, nang_fw, log):
    """22/11/2026 — hộp thoại hiện ra SAU 'Start transfer' (DIAScreen 1.9, panel firmware cũ 1.0142-4):
    'firmware version will be updated … Do you want to update' -> Yes chỉ khi nang_fw, không thì No + dừng;
    'Disable Protection' / password -> điền mật khẩu cấp 10 (tối đa 2 lần); hộp lạ -> ghi lại 1 lần, không bấm bừa."""
    for h, t, texts, buttons in D.dialogs(pid):
        chu = " ".join(texts).lower()
        if "firmware" in chu and "update" in chu:
            if nang_fw:
                if D.click_button(buttons, "Yes", "Có"):
                    if not tt.get("fw"):
                        log("  panel cần nâng firmware -> Yes (KHÔNG rút cáp / tắt panel): %s" % texts[0][:160])
                    tt["fw"] = True
            else:
                D.click_button(buttons, "No", "Không")
                raise LoiNap("panel cần nâng firmware (%s) — đã bấm No, KHÔNG nạp. Chủ máy cho thì chạy lại với --nang_fw"
                             % texts[0][:160])
            continue
        o = _o_nhap(h)
        if o and ("protection" in chu or "password" in chu or "protection" in t.lower()):
            lan = tt.get("mk", 0)
            if lan >= len(MAT_KHAU_CAP10):
                D.click_button(buttons, "Cancel", "Huỷ")
                raise LoiNap("mật khẩu cấp 10 sai cả %d lần — DỪNG, hỏi người nạp bản cũ" % lan)
            mk = ctypes.create_unicode_buffer(MAT_KHAU_CAP10[lan])
            u32.SendMessageW(o[0], WM_SETTEXT, 0, ctypes.cast(mk, ctypes.c_void_p).value)
            D.click_button(buttons, "OK")
            tt["mk"] = lan + 1
            log("  hộp %r -> điền mật khẩu cấp 10 lần %d" % (t, lan + 1))
            time.sleep(2)
            continue
        khoa = (t, tuple(texts[:2]))
        if khoa not in tt.setdefault("da_ghi", set()):
            tt["da_ghi"].add(khoa)
            log("  hộp đang mở: %r %r nút=%r" % (t, texts[:2], [b[1] for b in buttons]))


def nap_mang(dpa, ip=IP_MAC_DINH, thu=False, log=print, cho_bien_dich=600, cho_truyen=900, nang_fw=False):
    """Nạp `dpa` xuống panel `ip` qua Ethernet. thu=True: đi hết tới hộp HMI Selection, thấy panel thì Close (không nạp).
    nang_fw=True: panel firmware cũ thì cho DIAScreen nâng (chủ máy phải cho phép)."""
    t0 = time.time()
    if D.dia_pids():
        raise LoiNap("đang có DIAScreen chạy — luật: chỉ 1 DIAScreen. Đóng nó trước.")
    loi = kiem_ini()
    if loi:
        raise LoiNap("DOPSoft.ini hỏng (KHÔNG sửa tay — chép lại bản sạch rồi chọn Ethernet trong Environment): " + "; ".join(loi))
    if not os.path.isfile(dpa):
        raise LoiNap("không có file %s" % dpa)
    os.makedirs(WORK, exist_ok=True)
    sao = os.path.join(WORK, "NAP.dpa")
    shutil.copy2(dpa, sao)
    log("bản sao: %s" % sao)
    # 14/10: lần chạy ngay sau khi đóng DIAScreen trước, tiến trình mới có lúc tự thoát (bản cũ chưa nhả hẳn) -> mở lại 1 lần
    _cho(lambda: not D.dia_pids(), 30, 1)
    for lan in (1, 2):
        proc = subprocess.Popen([D.DIA_EXE, sao])
        pid = proc.pid

        def da_mo():
            if proc.poll() is not None:
                return "thoat"
            for h, t, texts, buttons in D.dialogs(pid):
                log("  hộp thoại khi mở: %r %r" % (t, texts[:1]))
                D.click_button(buttons, "No", "Không", "Cancel")
            return D.loaded_window(pid)
        main = _cho(da_mo, 300, 1)
        if main == "thoat" and lan == 1:
            log("  DIAScreen tự thoát khi mở — mở lại")
            time.sleep(3)
            continue
        break
    try:
        if not main or main == "thoat":
            raise LoiNap("DIAScreen không mở xong project")
        log("đã mở sau %.0f s" % (time.time() - t0))
        chon_ethernet(pid, main, log)
        u32.PostMessageW(main, D.WM_COMMAND, ID_DOWNLOAD, 0)
        log("đã gửi Download, chờ biên dịch")

        def sau_bien_dich():
            loi_hop = _hop(pid, chua="error(s)")
            if loi_hop:
                return ("loi", loi_hop)
            return ("ok", None) if _bang_hmi(ip) or _hop(pid, "HMI Selection") else None
        kq = _cho(sau_bien_dich, cho_bien_dich, 1)
        if not kq:
            raise LoiNap("không thấy kết quả biên dịch / hộp HMI Selection sau %d s" % cho_bien_dich)
        if kq[0] == "loi":
            rows = D.output_messages(pid)
            errs = D.compile_errors(rows)
            D.click_button(kq[1][3], "OK")
            raise LoiNap("biên dịch hỏng: %s" % ("; ".join(errs[-5:]) or kq[1][2]))
        log("biên dịch đạt sau %.0f s" % (time.time() - t0))
        bang = _cho(lambda: _bang_hmi(ip), 30, 1)
        if not bang:
            raise LoiNap("dò mạng không thấy panel %s trong HMI Selection — bảng đang có: %s (cắm dây? panel đổi IP?)"
                         % (ip, DONG_THAY or "KHÔNG panel nào"))
        w, o = bang
        if thu:
            w.ButtonControl(Name="Close").GetInvokePattern().Invoke()
            log("THỬ: thấy panel %s — đã Close, không nạp" % ip)
            return {"nap": False, "thay_panel": True, "giay": round(time.time() - t0)}
        _cham_qt(w.NativeWindowHandle, o)
        time.sleep(0.8)
        w.ButtonControl(Name="Start transfer").GetInvokePattern().Invoke()
        time.sleep(3)
        chon = _hop(pid, chua="select a HMI")
        if chon:
            D.click_button(chon[3], "OK")
            raise LoiNap("Qt chưa nhận dòng panel ('Please select a HMI')")
        log("đang truyền...")
        import uiautomation as A
        tt = {}

        def xong_truyen():
            _xu_ly_hop_truyen(pid, tt, nang_fw, log)
            return not A.WindowControl(searchDepth=3, Name="HMI Selection").Exists(0.2) and not D.dialogs(pid)
        het = _cho(xong_truyen, cho_truyen + (900 if nang_fw else 0), 2)
        if not het:
            raise LoiNap("truyền chưa xong sau %d s: %r" % (cho_truyen, [d[1:3] for d in D.dialogs(pid)]))
        mat = _cho(lambda: not _cong_502(ip), 60, 1)
        lai = _cho(lambda: _cong_502(ip), 120, 2) if mat else _cong_502(ip)
        log("xong sau %.0f s — panel %s" % (time.time() - t0, "khởi động lại, cổng 502 có lại" if mat and lai else
                                             "chưa thấy khởi động lại (kiểm bằng VNC)"))
        return {"nap": True, "panel_khoi_dong_lai": bool(mat and lai), "nang_fw": bool(tt.get("fw")),
                "giay": round(time.time() - t0)}
    finally:
        try:
            m = D.loaded_window(pid)
            for h, t, texts, buttons in D.dialogs(pid):
                D.click_button(buttons, "OK", "Close", "Cancel")
            if m:
                D.close_no_save(pid, m, lambda s: None)
        except Exception as e:  # noqa: BLE001 — dọn dẹp: báo, không che lỗi chính
            log("  dọn DIAScreen lỗi: %s" % e)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    try:
        print(nap_mang(a[0], a[1] if len(a) > 1 else IP_MAC_DINH, thu="--thu" in sys.argv,
                       nang_fw="--nang_fw" in sys.argv), flush=True)
    except LoiNap as e:
        print("LOI NAP: %s" % e, flush=True)
        sys.exit(2)
