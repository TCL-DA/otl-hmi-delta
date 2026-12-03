---
name: project-rang-qua-web-6081
description: "Khách (cả chủ lẫn thợ) THƯỜNG XUYÊN rang bằng web 6081 — bấm thẳng màn panel nhúng noVNC từ máy văn phòng; tính năng chính, không được cắt. Quyền bấm hiện chỉ là cờ ?dk=1 trên trình duyệt + mật khẩu VNC lộ trong panel.html"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-08T02:44:05.278Z
---

Chủ máy 08/10/2026 (kèm ảnh web 192.168.1.44:6081): "khách thường xuyên thao tác kiểu đó", "thao tác trên web này nè, cả chủ lẫn công nhân".
Web 6081 nhúng màn HMI thật qua noVNC (`noVNC-1.5.0/panel.html`, websockify 0.0.0.0:6080) → bấm Start batch, Gas command,
Charge, Drop, Settings, PC control… như đứng tại panel. `cho_bam.txt` = `tat-ca` (chủ máy chọn 07/10).

**Why:** mọi kế hoạch an ninh / giao diện phải GIỮ rang qua web; đề xuất "VNC tắt / chỉ xem" là sai với cách khách dùng.

**How to apply:**
- Lỗ đang có (chưa sửa): `panel.html` cho bấm khi địa chỉ có `?dk=1` (kiểm phía trình duyệt) → ai mở thẳng 6080 cũng bấm được;
  mật khẩu VNC `12345678` nằm trong mã trang (dòng 28, 35).
- Hướng đã đưa vào kế hoạch tài khoản Rev 10 §5.14 (W-1…W-10): web tự chuyển tiếp VNC cho phiên đăng nhập, lọc gói bấm phía
  máy chủ, một người giữ quyền, vai trò theo người thay `cho_bam.txt`; "Cho phép từ xa" bật tại máy, còi 5 s trước khởi động,
  nhịp sống phiên từ xa. Chưa làm; chờ Q15, Q17.
- **Chủ máy chốt 08/10/2026: "nếu đã có mật khẩu rồi thì web nên toàn quyền"** → đăng nhập web = làm mọi thứ như tại panel
  (kể cả cài đặt, chế độ dịch vụ, PC control); "Cho phép từ xa" tại máy chỉ là tuỳ chọn theo máy (mặc định TẮT, bật cho máy EU).
  Đừng đề xuất lại kiểu bớt quyền web; chỉ thêm thứ không bớt quyền (đăng nhập chắc, một người điều khiển, còi báo trước, nhật ký).
- **Chủ máy chốt thêm 08/10: nút KHOÁ WEB tại máy** = nút "Lock" có sẵn (màn 9, pid 31, hiện chỉ chuyển màn khoá 15 — khoá cả
  panel lẫn web, mở bằng mật khẩu được cả từ web). Thiết kế mới: **chỉ khoá web** (khoá → web chỉ xem, người tại máy dùng bình
  thường), chỉ mở được tại máy, **giữ trạng thái khi mất điện** (bit vùng $M). Kế hoạch Rev 12 W-4 / ACC-38, gói R0.
Liên quan: [[project-modbus-tcp-lo-thong-so-board]] · [[project-xuong-0710-drum-ghi-va-khoa-b6]]
