# -*- coding: utf-8 -*-
"""Nạp HMI xuống panel QUA CÁP USB (110CS không có mạng) — bước A: mở bản sao, chọn USB, gửi Download,
theo dõi hộp thoại tới khi gặp thứ chưa biết thì DỪNG (không đóng DIAScreen) để xử lý tiếp.
Không SendInput/SendKeys: chỉ WM_COMMAND / BM_CLICK / UI Automation vào đúng cửa sổ DIAScreen."""
import os
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa/emu")
import dia_compile as D  # noqa: E402
import dia_download as N  # noqa: E402

u32 = N.u32
log = lambda s: print(time.strftime("%H:%M:%S"), s, flush=True)  # noqa: E731


def chon_usb(pid, main):
    u32.PostMessageW(main, D.WM_COMMAND, N.ID_ENVIRONMENT, 0)
    env = N._cho(lambda: N._hop(pid, "Environment"), 20)
    if not env:
        raise N.LoiNap("không mở được hộp Environment")
    log("Environment: %r nút=%r" % (env[2], [b[1] for b in env[3]]))
    usb = N._nut_con(env[0], "USB")
    if not usb:
        raise N.LoiNap("hộp Environment không có nút USB")
    if u32.SendMessageW(usb, N.BM_GETCHECK, 0, 0) != 1:
        u32.PostMessageW(usb, D.BM_CLICK, 0, 0)
        time.sleep(0.5)
    if u32.SendMessageW(usb, N.BM_GETCHECK, 0, 0) != 1:
        raise N.LoiNap("chọn USB không ăn")
    D.click_button(env[3], "OK")
    for _ in range(10):
        time.sleep(0.6)
        hoi = N._hop(pid, chua="language")
        if hoi:
            D.click_button(hoi[3], "No")
            log("  hỏi đổi ngôn ngữ -> No")
        if not N._hop(pid, "Environment"):
            log("đường nạp = USB")
            return
    raise N.LoiNap("hộp Environment không đóng")


def qt_hmi_selection():
    import uiautomation as A
    w = A.WindowControl(searchDepth=3, Name="HMI Selection")
    try:
        return w if w.Exists(0.3) else None
    except Exception:  # noqa: BLE001 — COMError thoáng qua, vòng sau dò lại
        return None


# Mật khẩu cấp 10 panel: KHÔNG ghi trong repo (đẩy GitHub). HMI v28 của OTL không bật mật khẩu nạp (NeedPWD = 0)
# nên thường không cần. Panel còn HMI cũ có khoá thì đặt biến môi trường OTL_PANEL_MK; không có thì gặp hộp là DỪNG.
MK = os.environ.get("OTL_PANEL_MK", "")
WM_SETTEXT = 0x000C


def go_mat_khau(h, buttons):
    """Hộp Win32 'Disable Protection': WM_SETTEXT vào ô Edit rồi BM_CLICK OK (không phím/chuột thật)."""
    import ctypes
    if not MK:
        D.click_button(buttons, "Cancel")
        raise SystemExit("panel hỏi mật khẩu nạp mà chưa đặt OTL_PANEL_MK — đã Cancel, dừng")
    o = [c for c, cc, _t in D.children(h) if cc == "Edit"]
    if not o:
        return False
    u32.SendMessageW(o[0], WM_SETTEXT, 0, ctypes.c_wchar_p(MK))
    time.sleep(0.3)
    return D.click_button(buttons, "OK")


def go_mat_khau_qt():
    import uiautomation as A
    w = A.WindowControl(searchDepth=3, Name="Disable Protection")
    try:                                   # 10/11: UIA ném COMError thoáng qua lúc DIAScreen "Processing font"
        if not w.Exists(0.3):
            return None
    except Exception as e:  # noqa: BLE001 — bỏ nhịp này, vòng sau dò lại
        log("  (UIA lỗi thoáng qua: %s)" % e)
        return None
    if not MK:
        w.ButtonControl(Name="Cancel").GetInvokePattern().Invoke()
        raise SystemExit("panel hỏi mật khẩu nạp (Qt) mà chưa đặt OTL_PANEL_MK — đã Cancel, dừng")
    w.EditControl().GetValuePattern().SetValue(MK)
    time.sleep(0.3)
    w.ButtonControl(Name="OK").GetInvokePattern().Invoke()
    return True


def panel_cam_usb():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "@(Get-PnpDevice -PresentOnly | Where-Object { $_.FriendlyName -match 'HMI Mass' }).Count"],
                       capture_output=True, text=True)
    return r.stdout.strip() not in ("", "0")


def _sha(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(dpa, bam=None):
    if not panel_cam_usb():
        raise N.LoiNap("panel CHƯA cắm USB vào máy tính (không thấy 'HMI Mass Storage') — cắm cáp USB-B + bật nguồn panel")
    sao = os.path.join(N.WORK, "NAP.dpa")
    if bam:
        # 10/11: lần mở trước, tiến trình Popen tự thoát và DIAScreen chạy ở tiến trình con -> bám vào đúng tiến trình đó,
        # chỉ khi nó mở BẢN SAO của bộ nạp và bản sao trùng mã băm file cần nạp
        if _sha(sao) != _sha(dpa):
            raise N.LoiNap("bản sao NAP.dpa KHÁC file cần nạp — không bám")
        pid = int(bam)
        m = D.loaded_window(pid)
        if not m:
            raise N.LoiNap("DIAScreen pid %d chưa mở project" % pid)
        log("bám DIAScreen pid=%d (bản sao trùng mã băm)" % pid)
    else:
        if D.dia_pids():
            raise N.LoiNap("đang có DIAScreen chạy — chỉ 1 DIAScreen")
        loi = N.kiem_ini()
        if loi:
            raise N.LoiNap("DOPSoft.ini hỏng: " + "; ".join(loi))
        os.makedirs(N.WORK, exist_ok=True)
        shutil.copy2(dpa, sao)
        log("bản sao: " + sao)
        subprocess.Popen([D.DIA_EXE, sao])

        def da_mo():                              # DIAScreen có thể chạy ở tiến trình con -> dò theo tên tiến trình
            for p in D.dia_pids():
                for h, t, texts, buttons in D.dialogs(p):
                    log("  hộp thoại khi mở: %r %r" % (t, texts[:2]))
                    D.click_button(buttons, "No", "Không", "Cancel")
                w = D.loaded_window(p)
                if w:
                    return (p, w)
            return None
        kq = N._cho(da_mo, 300, 1)
        if not kq:
            raise N.LoiNap("DIAScreen không mở xong project")
        pid, m = kq
        proc = None
    log("đã mở project, pid=%d" % pid)
    chon_usb(pid, m)
    u32.PostMessageW(m, D.WM_COMMAND, N.ID_DOWNLOAD, 0)
    log("đã gửi Download")
    t0 = time.time()
    da_thay = set()
    lan_mk = 0
    lan_cuoi_co_hop = None
    while time.time() - t0 < 900:
        if pid not in D.dia_pids():
            log("DIAScreen đã thoát")
            return
        if qt_hmi_selection():
            log("DỪNG: có hộp Qt 'HMI Selection'")
            return
        hop = D.dialogs(pid)
        if hop:
            lan_cuoi_co_hop = time.time()
        elif lan_cuoi_co_hop and time.time() - lan_cuoi_co_hop > 20:
            log("hết hộp thoại 20 s (sau %.0f s) — dừng để soi" % (time.time() - t0))
            return
        laws_mk = [x for x in hop if "Protection" in x[1]]
        if not laws_mk and lan_mk == 0 and go_mat_khau_qt():
            lan_mk += 1
            log("hộp Qt 'Disable Protection' -> đã điền mật khẩu mặc định + OK")
            continue
        for h, t, texts, buttons in laws_mk:
            if lan_mk >= 1:
                D.click_button(buttons, "Cancel")
                log("DỪNG: hộp mật khẩu hiện LẦN 2 -> mật khẩu mặc định SAI, đã Cancel")
                return
            ok = go_mat_khau(h, buttons)
            lan_mk += 1
            log("hộp %r -> điền mật khẩu mặc định + OK (%s)" % (t, ok))
            time.sleep(2)
        for h, t, texts, buttons in hop:
            k = (h, t, tuple(texts[:3]))
            if k in da_thay or "Protection" in t:
                continue
            da_thay.add(k)
            log("hộp thoại hwnd=%d %r chữ=%r nút=%r" % (h, t, texts[:6], [(b[0], b[1]) for b in buttons]))
            if any("error(s)" in x for x in texts):
                rows = D.output_messages(pid)
                log("LỖI BIÊN DỊCH: %s" % D.compile_errors(rows)[-5:])
                return
            if any("language" in x for x in texts):
                D.click_button(buttons, "No")
                continue
            if any("firmware version will be updated" in x for x in texts):
                D.click_button(buttons, "Yes")
                log("  -> Yes (nâng firmware panel, chủ máy đã đồng ý lần nạp trước)")
                continue
        time.sleep(1)
    log("hết 900 s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
