---
name: feedback-bao-co-lua-phai-ro
description: "HMI / web / app máy rang: trạng thái CÓ LỬA / KHÔNG LỬA là thông tin rất quan trọng — phải hiện rõ bằng chữ + mặt đổi màu, không chỉ icon nhỏ"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-12T02:06:56.937Z
---

Chủ máy 12/10/2026 (lúc soi bản LO68 trên panel thật): "khi có lửa, báo có lửa rất quan trọng, nên ưu tiên sao cho người thợ
rang dễ dàng nhận biết có lửa hoặc không có lửa".

**Why:** thợ rang phải biết ngay bếp đang cháy hay không (an toàn gas + chất lượng mẻ). Bản trước chỉ đổi icon ngọn lửa 20 px
rỗng -> đặc trong ô "Lệnh gas", quá khó thấy; trên panel thật còn lộ ô vuông đỏ nhạt lạc nền khi có lửa mà lệnh gas tắt.

**How to apply:** mọi giao diện vận hành (HMI Delta, web 6081, app Roast Lab) phải có chỉ báo lửa đọc được trong 1 giây:
CHỮ ("Có lửa" / "Không lửa") + mặt đổi cả viên (đặc / rỗng), đặt ngay cạnh lệnh gas, có trên mọi màn thợ đứng. Không chỉ dùng
màu hay icon nhỏ. HMI v28: bước Z48 `ui_zoom.bao_lua` (viên trong ô Lệnh gas, đọc ô gương $820 = W40060).
Liên quan [[feedback-thiet-ke-dung-ui-ux-pro-max]] [[project-ban-thu-board-panel-that]].
