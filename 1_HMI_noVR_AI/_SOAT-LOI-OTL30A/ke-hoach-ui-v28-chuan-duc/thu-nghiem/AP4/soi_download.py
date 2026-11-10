# -*- coding: utf-8 -*-
"""Gửi lại ID_DOWNLOAD vào DIAScreen đang mở, ghi MỌI cửa sổ cấp cao của tiến trình (mọi lớp) + dòng Output mới, 120 s.
Không bấm gì ngoài WM_COMMAND; chỉ quan sát."""
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa/emu")
import dia_compile as D  # noqa: E402
import dia_download as N  # noqa: E402

pid = D.dia_pids()[0]
m = D.loaded_window(pid)
n0 = len(D.output_messages(pid))
N.u32.PostMessageW(m, D.WM_COMMAND, N.ID_DOWNLOAD, 0)
print(time.strftime("%H:%M:%S"), "gửi ID_DOWNLOAD, output đang có", n0, "dòng", flush=True)
seen = set()
t0 = time.time()
while time.time() - t0 < 120:
    for h, c, t in D.top_windows(pid):
        if (h, t) not in seen:
            seen.add((h, t))
            kids = [(cc, ct) for _, cc, ct in D.children(h) if ct][:8]
            print(time.strftime("%H:%M:%S"), "cửa sổ hwnd=%d lớp=%s tiêu đề=%r con=%r" % (h, c, t, kids), flush=True)
    rows = D.output_messages(pid)
    if len(rows) != n0:
        for r in rows[n0:][-6:]:
            print(time.strftime("%H:%M:%S"), "  output:", r, flush=True)
        n0 = len(rows)
    time.sleep(1)
print("hết 120 s")
