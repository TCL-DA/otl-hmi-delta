---
name: reference-hmi-graph-window
description: Công thức chỉnh Sampling Cycle (ms) trên HMI Delta để đặt cửa sổ đồ thị theo phút
metadata: 
  node_type: memory
  type: reference
---

Trong Buffer Properties (Data Sampling) của HMI Delta, ô **Sampling Cycle (ms)** quyết định độ rộng cửa sổ đồ thị. Đồ thị hiển thị ~156 điểm mẫu.

Công thức: **Sampling Cycle (ms) = số phút × 60000 ÷ 156**

Bảng tra nhanh:
- 20 phút → 7680
- 25 phút → 9600
- 30 phút → 11520

Ghi chú: đây là chu kỳ lấy mẫu (bao lâu ghi 1 dòng), không phải tổng thời gian. Liên quan [[reference-debug-serial]] và cấu hình profile HMI.
