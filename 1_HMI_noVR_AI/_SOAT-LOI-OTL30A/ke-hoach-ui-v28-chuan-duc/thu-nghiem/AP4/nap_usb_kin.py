# -*- coding: utf-8 -*-
"""⛔ CHƯA DÙNG ĐƯỢC (28/11/2026, 16:40): DIAScreen SẬP 0xC0000090 ngay lúc mở project (3 lần liền) khi chạy trong GiuKin.
   Cùng file, mở thường (dpa_build / nap_usb.py) thì không sập. Nghi: GiuKin dời cửa sổ lúc DIAScreen đang khởi tạo
   (màn chờ). Hướng sửa: chỉ bật móc SAU khi loaded_window() có (project mở xong). Máy M11 đã nạp bằng nap_usb.py
   (DIAScreen hiện, chủ máy đồng ý).

Nạp HMI qua CÁP USB (110CS không có mạng) mà KHÔNG để DIAScreen chiếm màn hình — 28/11/2026 (máy M11, dự án 47).

= nap_usb.main()  (mở bản sao, chọn Environment → USB, gửi Download, tự trả lời hộp thoại)
  chạy trong   nap_kin.GiuKin()  (móc sự kiện cửa sổ: mọi cửa sổ DIAScreen bị dồn về góc dưới-phải, chừa 1 điểm ảnh,
  không giành tiêu điểm — chủ máy 22/11: "tìm cách nạp mà ko cần mở dia screen").

Dùng:  python nap_usb_kin.py <file.dpa>
LUẬT: chỉ nạp khi chủ máy BẢO nạp. nap_usb tự bấm Yes ở hộp "firmware version will be updated" (nâng firmware panel) —
lúc đang nâng KHÔNG rút cáp, KHÔNG tắt điện panel.
Bẫy đã biết (M10, 10/11): panel firmware 1.0144 có lúc DIAScreen chỉ BIÊN DỊCH rồi không truyền, không hộp thoại —
khi đó script dừng sau 20 s không còn hộp thoại; kiểm panel có khởi động lại không (ổ G: DELTA đổi giờ).
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa/emu")
import nap_kin as K  # noqa: E402
import nap_usb as U  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    ma = 0
    with K.GiuKin():
        try:
            U.main(sys.argv[1])
        except U.N.LoiNap as e:
            print("LOI NAP: %s" % e, flush=True)
            ma = 2
    print("cửa sổ DIAScreen đã dồn về góc: %d" % len(K.DA_DOI), flush=True)
    sys.exit(ma)
