---
name: project-ket-noi-tu-xa-ban-may
description: "KẾ HOẠCH chờ làm (chốt 13/10/2026, \"mai làm\"): web tên .local + thẻ QR/IP trên HMI + bộ mini PC giao kèm máy bán cho khách"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-14T02:23:42.480Z
---

Chủ máy 13/10/2026 hỏi: sao tắt máy tính là mất IP web; điện thoại nối thẳng máy rang qua wifi tòa nhà được không; "hiển thị IP
hay cái gì trên HMI mà bất kỳ thiết bị nào cũng kết nối được, máy tính thì địa chỉ xịn xò hơn"; "bán máy cho khách thì làm sao".
Chốt: "lưu lại đi mai làm". CHƯA code gì.

Sự thật nền: web 6081 chạy trên MÁY TÍNH (panel_web.py), panel Delta chỉ có VNC 5900 + Modbus TCP 502 (502 KHÔNG mật khẩu —
[[project-modbus-tcp-lo-thong-so-board]]). Code web chạy được trên macOS trừ 3 chỗ: o_usb() dùng ctypes.windll, giu_web_song.pyw
(CREATE_NO_WINDOW -> macOS dùng launchd), su_kien.NGUON_MA đường dẫn F:\ (có dự phòng stt_ma.json).

Việc theo thứ tự (đề xuất làm 1 + 2 trước, thử trên bàn thử):
1. Web: tên mDNS `otl.local` / `otl-<số máy>.local` (zeroconf), thêm cổng 80 (giữ 6081), web ghi IP + trạng thái sống xuống ô $ trên
   panel qua Modbus TCP. Câu hỏi CÒN TREO: tên mặc định `otl.local` hay theo máy `otl-30a.local`.
2. HMI: thẻ "Kết nối từ xa" (địa chỉ chữ + QR + chấm Web đang chạy / Chưa có máy chủ web — tắt máy tính thì không hiện IP cũ).
   Kiểm DIAScreen có ô QR đọc từ thanh ghi không; không có thì ảnh hoặc chỉ chữ. Thêm màn nhập wifi. Chỉ nạp panel khi được bảo.
3. Bộ cài mini PC một lần (Python, web, tự chạy, đặt tên theo số máy).
4. Chọn mini PC: chịu nhiệt tủ điện, nguồn 24/12 V, 2 cổng LAN.
5. Phiếu bàn giao + hướng dẫn 1 trang có QR.

Mô hình bán máy: panel ──LAN riêng── mini PC trong tủ ──wifi/LAN── mạng khách. Panel KHÔNG bao giờ nằm trên mạng khách.
Tại xưởng đổi hết mật khẩu mặc định (PIN Chuyên gia <PIN>, VNC, web), mỗi máy một bộ, lưu hồ sơ OTL. Tại khách: bắt wifi, quét QR,
ghim web, khách tự đổi PIN trước thợ. Hỗ trợ từ xa bằng Tailscale (khách bật/tắt). Dữ liệu mẻ thuộc khách (nút xuất USB).
Gói bán: Cơ bản / Kết nối (mini PC + web) / Kết nối + Wifi (router riêng) / Hỗ trợ từ xa — theo [[feedback-ke-hoach-goi-ban-duoc-tung-phan]].

**Why:** khách mua máy cần vào web bằng điện thoại mà không phải bật máy tính văn phòng, và không lộ panel ra wifi chung.
**How to apply:** phiên sau chủ máy nói "làm tiếp" / "làm cái kết nối" -> bắt đầu mục 1, hỏi câu tên mặc định trước. Liên quan [[project-web-r1-dong-icon-1310]].

**14/10/2026 — mục 1 XONG (tên chung `otl.local`, chủ máy chọn):** `noVNC/ten_mien.py` (zeroconf 0.151.5 đã cài) xưng
`otl.local` + mở thêm cổng 80 (bận thì bỏ qua); chỉ web chính 6081 (web thử 6092 không giành tên); đổi tên OTL_WEB_TEN, =0 tắt.
Máy văn phòng: cổng 80 do IIS/HTTP.sys giữ (PID 4) → địa chỉ là `http://otl.local:6081` (đo 200). Mini PC không IIS sẽ là `http://otl.local`.
Trang Cài đặt web: link otl.local đứng đầu. pytest kiem 108 + test_ten_mien 5 đạt; sao lưu `_luu-tru/truoc-otl-local-1410/`.
**14/10/2026 — chủ máy "dẹp cách 3": BỎ mini PC / Raspberry Pi gắn trong tủ** → mục 3, 4 và mô hình "mini PC trong tủ" ở trên
KHÔNG làm nữa, đừng đề xuất lại. Còn lại: web chạy trên máy tính của khách (như hiện nay), hoặc không máy chủ = Web Monitor
có sẵn của panel (cổng 80, đang tắt) / app VNC nối thẳng 5900 (mất ngăn Mẻ rang, phân tích).
**14/10/2026 — chọn cách A, web 6081 chạy được cả Windows / macOS / Linux:** o_usb() theo hệ (/Volumes, /media), giu_web_song
creationflags chỉ Windows, bao_ve lệnh quản trị theo hệ (set/export), su_kien OTL_NGUON_MA; mới: cai_tu_chay.py (Startup lnk /
launchd / systemd --user hoặc autostart), chay_panel_web.sh + .command, requirements.txt, CAI-DAT.md. Kiểm: Windows pytest 113;
Linux Docker python:3.11-slim 112 + 1 bỏ qua, web 200, USB giả đúng. macOS + nhánh systemd CHƯA chạy thử thật. Sao lưu `_luu-tru/truoc-da-he-dieu-hanh-1410/`.
Mục 2 (HMI hiện địa chỉ) đã có từ Z52 (IP:cổng + tự ẩn khi không có web) — CHƯA thêm otl.local / QR lên HMI (ô 184 px chật).
