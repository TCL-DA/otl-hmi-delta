---
name: project-hmi-1410-z56-z59
description: "14/10/2026 — HMI v28 ZOOM93/LO93 (Z56 giờ rang con trỏ, Z57 thẻ 2 dòng, Z58 ô hồ sơ chọn đảo màu, Z59 boot logo DIB) + fw SD bắt buộc / hồ sơ 50 phút / mã 96"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-19T08:13:28.014Z
---

Commit 14/10: fw `89b3bda` (SD_REQUIRED_AT_BOOT=1: boot chờ thẻ, mã 11), `5a0ff79` (PROFILE_MAX_SECONDS 3000 = 50 phút, RAM 83 %,
mã 96 khi mẻ đang lưu vượt) — ĐÃ NẠP board bàn thử 14/10. HMI repo 113 `1a1fc31` = Z56..Z59, bản ZOOM93 / nap LO93.
- Z56: giờ rang tại con trỏ = đường 8 đồ thị 9.1 đọc word 8 bản ghi ($1708 = 10000 + giây rang, NGOÀI trục 0..350 nên không vẽ),
  ValueCopyAddr8 = $1124, Lua giải $1125 phút / $1126 giây. Lua lua_do_thi_gian.lua KENH thêm 8 (vẽ lại giữ đúng giờ).
  $1124..$1126 KHÔNG nằm trong bảng TCP (emu_write lỗi ngoại lệ 2 — bình thường).
- Z57: thẻ con trỏ 2 dòng 'Tại mm:ss' (chủ máy chọn); nút Bắt đầu + Chế độ 400..466 (hạ 6+4 px). Luật kit: chữ >= 16 (ABW-01).
- Z58: ảnh 'đã chọn' 30 ô hồ sơ (màn 6/12/13) dựng lại từ ảnh thường, ĐẢO MÀU than đá #52504A (= dock đang mở, đo panel).
  ⛔ nền chọn (230,230,230) = nền màn hình -> trông như nút khoá; ảnh cũ in số hai lớp.
- Z59: boot logo Delta = BMP DIB thô ngay sau 'EnableCustomerLogo=1 / CustomerLogoSize=1840168' (1024 × 599, 24 bit, dưới lên),
  KHÔNG có tên ảnh trong project. Nguồn thiết kế: F:\Kho-anh\99_Xuat-Photoshop\261014_bootlogo-hmi\ve_bootlogo.jsx (chạy qua
  PowerShell COM; Image Trace ảnh xám -> màu GrayColor, phải xoá mảng nền sáng).
- Bàn thử: tín hiệu lửa CH1 = CÔNG TẮC TAY; board chỉ chốt $M62 khi KHÔNG lửa. Có biến tần gió ID 5 + relay ID 7, KHÔNG núm VR,
  KHÔNG cân. Thẻ SD hỏng sáng 14/10 (106/120) -> rút cắm lại thì tốt.
- Web noVNC 14/10: otl.local (ten_mien.py, zeroconf), điện thoại dọc/ngang (ui.html), favicon 16/32 nét (261014_favicon-net),
  đa hệ điều hành (phiên khác: cai_tu_chay.py — sửa ExecStart ngoặc kép cho systemd). Web chưa khởi động lại sau đổi ICON_WEB.
Liên quan [[project-mot-ban-nhieu-may]] [[project-ket-noi-tu-xa-ban-may]] [[project-ban-thu-board-panel-that]].

**15/10 sửa Z56 (thẻ "Tại" luôn 00:00 trên panel thật):** gốc = đồ thị 2:77 `nField = 7` → Delta CHỈ chép con trỏ (ValueCopyAddr)
cho 7 đường đầu, đường 8 ($1124) không bao giờ được chép. Sửa: `nField = 8`, `GlobeMinMax = 0`, `LineCurveMax8 = 30000`,
Lua `GIO_GOC = 0` (word 8 = giây rang thô). Đã thử trên mô phỏng (At 01:29 khớp) + NẠP panel máy điện: `nap/T-R0-1015-LO99-DIEN.dpa`.
Bản gốc mới: `AP4/R0-1015-ZOOM99.dpa`, `-DIEN-110WS`, `-DIEN-110CS` (dựng biến thể sau lấy từ 1015). Repo 113 commit `08966e1`.
⛔ Bẫy dpa: thêm đường có ValueCopy vào đồ thị lịch sử thì phải tăng `nField` ≥ số thứ tự đường đó.
19/10: bản vá 15/10 chỉ nằm trong .dpa — đã đưa vào nguồn `_script/ui_zoom.py` `gio_con_tro()` (nField ≥ 8, GlobeMinMax 0,
LineCurveMax8 30000, kiểm 7 đường đầu cùng trục chung). Mới py_compile, CHƯA dựng lại trọn, CHƯA commit.
Mẹo: DIAScreen gọi qua MCP hay tự thoát → mở tay `Start-Process ... -WindowStyle Minimized` (lần 2 thường lên) rồi
`dia_compile.compile_dpa(None, d, attach=True)`; chụp emu đủ 1024×600 phải `SetProcessDpiAwareness(2)` (máy scale 125 %).
