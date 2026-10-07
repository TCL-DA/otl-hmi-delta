# -*- coding: utf-8 -*-
"""Đóng mọi DIAScreen đang mở, KHÔNG lưu (WM_CLOSE + bấm No/OK bằng BM_CLICK — không phím/chuột hệ thống)."""
import ctypes
import sys
import time

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import dia_compile as DC  # noqa: E402

for pid in DC.dia_pids():
    main = DC.loaded_window(pid)
    if main:
        ctypes.windll.user32.PostMessageW(main, 0x0010, 0, 0)
    t = time.time()
    while pid in DC.dia_pids() and time.time() - t < 60:
        for h, ti, texts, buttons in DC.dialogs(pid):
            DC.click_button(buttons, 'No', 'Không') or DC.click_button(buttons, 'OK')
        time.sleep(1)
print('DIAScreen còn:', DC.dia_pids())
