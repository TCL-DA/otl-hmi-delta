---
name: project_status_mc_flag
description: "STATUS_MC_W (reg 92) cờ ready/not-ready máy đẩy lên HMI, ghi qua setStatusMC() change-gated"
metadata: 
  node_type: memory
  type: project
---

Thêm cờ trạng thái máy nhị phân lên HMI (đèn "Ready" xanh / "Not ready" cam ở màn login OTL ROASTER), build+flash OK 2026-06-30:

- Register `STATUS_MC_W = 92` trong Define.h (**0 = not ready, 1 = ready**). Trước đó scaffold dở: define tên `STATUS_MC` (thiếu `_W`) nhưng macro `STATUS_MC_R`/`STATUS_MC_R_CP` lại trỏ `STATUS_MC_W` → đã đổi define thành `STATUS_MC_W` cho khớp.
- Ghi bằng helper `setStatusMC(uint8_t v)` trong Modbus_Master.h (đặt ngay trên `checkError()`): **chỉ ghi HMI khi giá trị ĐỔI** (static `last`, -1=chưa ghi). User yêu cầu không ghi register liên tục, chỉ khi đổi trạng thái.
- `checkError()`: `setStatusMC(0)` ngay sau khi HMI kết nối (đang dò thiết bị) → `setStatusMC(1)` ở cuối cùng khi mọi thiết bị OK (cùng chỗ `STT_SYSTEM_READY`).
- Khác hệ `STT_W` (reg 41) vốn đẩy mã trạng thái chi tiết qua [[reference_debug_serial]]; STATUS_MC chỉ là cờ ready nhị phân.
- checkError là boot gate blocking (đếm buzz biết kẹt thiết bị nào: BT=2, ET=3, Air=4, Drum=5).
- **Runtime (đã làm 2026-06-30):** `updateStatusMC()` trong Modbus_Master.h gọi mỗi vòng `loop()` (sau controlIO trong main.cpp). Quét `modbusFailCount[]`: thiết bị nào lỗi liên tiếp ≥ `MODBUS_GAS_CUTOFF_FAIL_LIMIT` (=5, cùng ngưỡng cắt gas) → setStatusMC(0); tất cả đọc lại OK → setStatusMC(1). Nhờ change-gate nên gọi mỗi vòng vẫn chỉ ghi HMI khi đổi. Vậy BT/ET/inverter rớt lúc chạy → đèn về "Not ready", cắm lại → "Ready".
