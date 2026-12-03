---
name: feedback-nap-hmi-khong-hien-diascreen
description: "⛔ Nạp HMI panel thật thì KHÔNG để cửa sổ DIAScreen bật lên màn hình chủ máy — 22/11/2026 chủ máy ngắt lệnh nạp giữa chừng: 'tìm cách nạp mà ko cần mở dia screen'"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-11-28T10:01:51.538Z
---

22/11/2026 nạp HMI máy điện VX4: `dpa_nap_panel_mang` mở DIAScreen lên màn hình → chủ máy bấm dừng ngay và dặn
*"tìm cách nạp mà ko cần mở dia screen"*.

**Why:** cùng gốc với [[feedback_khong_chiem_man_hinh_artisan]] — chủ máy đang làm việc trên máy, cửa sổ lạ bật lên
chiếm màn hình. DIAScreen còn đứng chờ hộp thoại (nâng firmware panel 1.0142-4 → 1.0144-5) mà không ai trả lời.

**How to apply:** nạp HMI bằng `python F:\Project\112_Quanly\mcp-dpa\emu\nap_kin.py <file.dpa> <ip> [--thu|--nang_fw]`
(đã nạp thật máy điện 22/11, 178 s) — DIAScreen chạy với cửa sổ dồn về góc 1 điểm ảnh. ⛔ Desktop ẩn / đẩy hẳn ra ngoài
làm DIAScreen sập 0xC0000090. MCP `dpa_nap_panel_mang` vẫn là đường CŨ (hiện cửa sổ) — đừng dùng. Chi tiết: skill
dopsoft-dpa `references/nap-panel-that.md`.
**28/11/2026 — đường USB (110CS):** ghép `GiuKin` với `nap_usb.py` (`AP4\nap_usb_kin.py`) → DIAScreen SẬP 0xC0000090
ngay lúc mở project. Chưa có cách nạp USB kín → HỎI chủ máy trước; M11 chủ máy chọn "cho DIAScreen hiện, nạp luôn".
Hướng sửa chưa làm: chỉ bật móc sau khi `loaded_window()` có.
Liên quan [[reference-diascreen-nap-qua-mang]] · [[feedback-khong-tu-bam-chuot-phim]].
