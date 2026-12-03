---
name: feedback-che-thong-so-bang-muc-va-giai-doan
description: "Giấu công thức với thợ = THAY số bằng MỨC (5 mức) + GIAI ĐOẠN rang sinh động, KHÔNG che tấm trắng 100 % — chủ máy 09/10/2026"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-09T16:55:17.007Z
---

Chủ máy 09/10/2026 xem màn rang của công nhân (5 tấm trắng ghi "Recipe data hidden (master only)"):
*"dùng UX/UI để nâng cấp giao diện của người thợ nó sinh động hơn và bớt nhàm chán hơn coi, ko phải là che hết 100% như v, có thể thay thế bằng mức và giai đoạn mà, ví dụ thay % gas thành mức gas (5 mức) bằng cái gì đó sinh động coi, rồi giản đồ thì giấu đi, thay bằng cái gì đó sinh động như giai đoạn rang"*.
Cùng buổi: *"cái giao diện đăng nhập phối đỏ đen có thêm logo công ty vào, thông tin hãng vào"*.

**Why:** che trắng làm thợ mất định hướng (không biết máy đang làm gì) và trông như màn hỏng; mục tiêu chỉ là không lộ CON SỐ công thức (°C, %, giây mốc), không phải giấu trạng thái máy.

**How to apply** (HMI, web 6081 vai công nhân, app — mọi nơi có vai thợ):
- Giữ đúng chỗ của màn chủ xưởng, đổi nội dung: hàng mốc → dải 5 giai đoạn (Heating · Drying · Browning · Development · Cooling, theo cờ firmware W40094..96); đồ thị → hình minh hoạ đổi theo giai đoạn (ô kính trống rang, hạt đổi màu, xoay khi chạy) + tên giai đoạn to + một câu việc cần làm; số gas / gió / trống / nhiệt → mức 0..5 dạng cột (kèm chữ "n/5", không chỉ màu).
- Một dòng nói rõ vì sao bị ẩn ("Recipe values are hidden for operators" + ổ khoá) — đồng bộ ở mọi màn bị ẩn.
- Màn đăng nhập: bộ áo đỏ–đen + logo + thông tin hãng (đọc từ cấu hình; bản OEM thay bằng tệp ngoài repo).
- Bản dựng HMI: `113_HMI\...\_script\ui_tho.py` + `lua_tho.lua` (Z19–Z20). Xem [[feedback-thiet-ke-dung-ui-ux-pro-max]] · [[project-ban-thu-board-panel-that]].
