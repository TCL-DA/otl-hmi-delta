---
name: feedback-mo-phong-dung-nguyen-ly
description: "Mô phỏng/rang thử: không đặt cứng nhiệt, theo đúng quy trình + nguyên lý thiết bị (bếp premix), tra firmware/ghi chú TRƯỚC khi hỏi, thợ chỉnh gas ít, không bấm dồn"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-08T16:44:40.883Z
---

Chủ máy 08/10/2026 tối, nhiều lần sửa:
- "mô phỏng thì mô phỏng cho đúng, biết nguyên lý bếp premix không?", "nhiệt nhảy lên nhảy xuống, giả tạo", "ET giả trân" — KHÔNG đặt cứng
  BT/ET/vách cho đỡ chờ; máy ảo phải theo nguyên lý thật (premix: mồi ~40 s, lửa tối thiểu, công suất theo lệnh) và khớp dữ liệu thật CÓ ET.
- "ủa không đọc firmware à, giờ hỏi mấy cái này" — tra firmware (Config.h/Program.h), ghi chú bộ nhớ (số đọc panel) TRƯỚC; chỉ hỏi số chỉ nằm trên panel.
- "rang dở quá, dùng skill rang", "kịch bản không nên cố chấp, tùy cơ ứng biến", "người ta rang chỉnh lửa ít lắm" — lập lịch gas trước theo hồ sơ,
  thợ kiểm 10 s nhưng chỉ chỉnh khi lệch rõ (bước 5 %, cách ≥ 60 s), sau FCs không tăng gas; xả theo phát triển.
- Hồ sơ rang thật nằm trong F:/Artisan (453 .alog, có ET) — quét HẾT, không chỉ F:/Artisan/Profile (CSV SD không có ET).
- Bấm nhanh phải ĐỌC LẠI; nút ± gas bấm dồn 100 ms/lần làm HMI cộng dồn 0↔100 — bấm từng nhịp ~250 ms.
- Đoạn tua nhanh làm sự kiện ngắn (đèn Charge 15 s) gần như không thấy — về ×1 trước sự kiện cần xem.

**Why:** chủ máy là người vận hành máy thật, nhìn đồ thị là biết giả.
**How to apply:** trước mỗi lượt mô phỏng: đọc firmware đoạn liên quan, so với số đo thật; chạy xong đối chiếu log từng giây rồi mới báo. Liên quan [[project-rang-mo-phong-0810-toi]].
