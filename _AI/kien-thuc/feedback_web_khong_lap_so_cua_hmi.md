---
name: feedback-web-khong-lap-so-cua-hmi
description: "Web 6081 đang hiện màn panel thì KHÔNG lặp lại số liệu đã có trên màn đó (BT, ET, RoR, lửa, gas, gió, trống)"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-12T02:37:55.008Z
---

Chủ máy 12/10/2026, gửi ảnh web có khoanh đỏ cột "Số liệu máy" bên phải và các ô cùng số trên màn panel: "trên HMI đã có các
thông số này rồi, mà trên web nó lại lặp lại, tại sao lại lặp lại?"

**Why:** cùng một con số hiện hai chỗ trên một màn làm rối, tốn chỗ, và người xem phải tự hỏi hai số có khác nhau không.

**How to apply:** web chỉ thêm thứ màn panel KHÔNG có (cảnh báo gần nhất kèm lịch sử, mẻ gần nhất, báo cáo, lưu trữ). Khối số
liệu sống chỉ hiện khi màn panel bị che (đang mở một ngăn) — `ui.html`: lớp `che-panel` trên `<html>` do `troNen()` bật / tắt.
Trước khi thêm ô số mới lên web, kiểm xem màn panel đã hiện số đó chưa. (Tôi tự chọn cách "ẩn khi panel đang hiện"; chủ máy
chưa xác nhận cách này, chỉ nêu câu hỏi.)
Liên quan [[feedback-ngan-keo-gon-it-lan]] [[feedback-bao-co-lua-phai-ro]].
