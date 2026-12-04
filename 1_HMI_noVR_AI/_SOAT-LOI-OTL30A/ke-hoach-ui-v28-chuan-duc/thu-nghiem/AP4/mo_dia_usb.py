# -*- coding: utf-8 -*-
"""Bước 1 nạp USB (10/11/2026): chép bản sao .dpa, mở DIAScreen, chọn đường nạp USB — KHÔNG gửi Download.
Bước 2: nap_ribbon.py (bấm nút ribbon 'Download All Data' bằng UI Automation; WM_COMMAND 50068 chỉ biên dịch,
không truyền với panel firmware 1.0144).
    python mo_dia_usb.py <file.dpa>  &&  python nap_ribbon.py
"""
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nap_usb as U  # noqa: E402  (chon_usb, panel_cam_usb, log)

D, N = U.D, U.N
dpa = os.path.abspath(sys.argv[1])
if not U.panel_cam_usb():
    raise SystemExit("panel CHƯA cắm USB vào máy tính")
if D.dia_pids():
    raise SystemExit("đang có DIAScreen chạy — chỉ 1 DIAScreen")
loi = N.kiem_ini()
if loi:
    raise SystemExit("DOPSoft.ini hỏng: " + "; ".join(loi))
os.makedirs(N.WORK, exist_ok=True)
sao = os.path.join(N.WORK, "NAP.dpa")
shutil.copy2(dpa, sao)
U.log("bản sao: " + sao)
subprocess.Popen([D.DIA_EXE, sao])


def da_mo():                       # DIAScreen có thể chạy ở tiến trình con -> dò theo tên tiến trình
    for p in D.dia_pids():
        for h, t, texts, buttons in D.dialogs(p):
            D.click_button(buttons, "No", "Không", "Cancel")
        w = D.loaded_window(p)
        if w:
            return (p, w)
    return None


kq = N._cho(da_mo, 300, 1)
if not kq:
    raise SystemExit("DIAScreen không mở xong project")
pid, m = kq
U.log("đã mở project, pid=%d" % pid)
U.chon_usb(pid, m)
U.log("sẵn sàng — chạy nap_ribbon.py")
