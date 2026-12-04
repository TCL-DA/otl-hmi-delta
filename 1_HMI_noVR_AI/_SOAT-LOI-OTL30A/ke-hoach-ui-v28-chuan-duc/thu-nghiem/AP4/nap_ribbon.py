# -*- coding: utf-8 -*-
"""Bấm nút ribbon 'Download All Data' của DIAScreen đang mở bằng UI Automation (Invoke / DoDefaultAction — KHÔNG chuột thật),
rồi canh: mọi cửa sổ hiện ra, dòng Output mới, panel mất/có lại USB (khởi động lại = truyền xong). Không điền mật khẩu."""
import subprocess
import sys
import time

import uiautomation as A

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa/emu")
import dia_compile as D  # noqa: E402

log = lambda s: print(time.strftime("%H:%M:%S"), s, flush=True)  # noqa: E731


def co_usb():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "@(Get-PnpDevice -PresentOnly | Where-Object { $_.FriendlyName -match 'HMI Mass' }).Count"],
                       capture_output=True, text=True)
    return r.stdout.strip() not in ("", "0")


pid = D.dia_pids()[0]
m = D.loaded_window(pid)
w = A.ControlFromHandle(m)
nut = w.ButtonControl(Name="Download All Data", searchDepth=6)
if not nut.Exists(2):
    # DIAScreen vừa mở đứng ở thẻ ribbon 'General' — nút Download nằm ở thẻ 'Project' (chỉ có trong cây UIA khi thẻ đó mở)
    the = w.TabItemControl(Name="Project", searchDepth=6)
    if the.Exists(3):
        # 10/11: SelectionItemPattern.Select() báo xong mà ribbon MFC KHÔNG chuyển thẻ -> dùng MSAA DefaultAction 'Switch'
        the.GetLegacyIAccessiblePattern().DoDefaultAction()
        log("chọn thẻ ribbon 'Project' (DoDefaultAction)")
        time.sleep(1.5)
    nut = w.ButtonControl(Name="Download All Data", searchDepth=6)
if not nut.Exists(3):
    raise SystemExit("không thấy nút Download All Data")
n0 = len(D.output_messages(pid))
try:
    nut.GetInvokePattern().Invoke()
    log("Invoke 'Download All Data'")
except Exception as e:  # noqa: BLE001
    log("Invoke lỗi (%s) -> LegacyIAccessible.DoDefaultAction" % e)
    nut.GetLegacyIAccessiblePattern().DoDefaultAction()

seen, mat, t0 = set(), False, time.time()
while time.time() - t0 < 420:
    if pid not in D.dia_pids():
        log("DIAScreen đã thoát")
        break
    for h, c, t in D.top_windows(pid):
        if (h, t) not in seen:
            seen.add((h, t))
            kids = [ct for _, cc, ct in D.children(h) if ct and cc in ("Static", "Button")][:8]
            log("cửa sổ %s %r %r" % (c, t, kids))
    for h, t, texts, buttons in D.dialogs(pid):
        if any("firmware version will be updated" in x for x in texts):
            D.click_button(buttons, "Yes")
            log("  -> Yes (nâng firmware panel)")
        elif any("language" in x for x in texts):
            D.click_button(buttons, "No")
    rows = D.output_messages(pid)
    if len(rows) != n0:
        for r in rows[n0:][-4:]:
            log("  output: " + r)
        n0 = len(rows)
    u = co_usb()
    if not u and not mat:
        mat = True
        log("PANEL MẤT USB (đang khởi động lại sau khi truyền)")
    if u and mat:
        log("PANEL CÓ LẠI USB — xong")
        break
    time.sleep(2)
log("kết thúc canh")
