---
name: project-modbus-tcp-lo-thong-so-board
description: "⛔ OTL-30A (08/10/2026): bảng Modbus TCP 502 của HMI TRÙNG HỆT bảng nối tiếp board đọc ($0..$1023, $M0..) → mạng đổi được thông số bảo vệ board ($M28 max gas, $M22 làm nguội); chưa sửa"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-08T02:11:50.685Z
---

Đo 08/10/2026 trên `OTL-30A-AI-1007-v28-AP4I.dpa`: mục `Modbus_COM_Server` (board STM32 đọc qua RS485) và
`Modbus_TCP_Server` (mạng, cổng 502) **giống hệt**: thanh ghi 1…1024 → `$0…$1023`, 2001… → `$M0…`, bit 1… → `$2000.0`,
1025… → `$M200.0`. Board đọc thông số từ `$M` (`iMemHMI`, ví dụ `maxGasSet_W = 28` → `$M28`, `coolTimer_W = 22` → `$M22`).
→ **Máy nào tới được cổng 502 của panel ghi thẳng được thông số bảo vệ board**, vượt mọi cấp quyền HMI. Panel thật 08/10 đang mở 502.

**Why:** lỗ an ninh nặng nhất của OTL-30A; liên quan cả web 6081 / PC_Link (xem [[project-pclink-cfg-hardening]]).

**How to apply:** chưa sửa gì. Kế hoạch Rev 9 (`113_HMI\…\bao-cao\DE-XUAT_quan-ly-tai-khoan_chuan-EU.md`, gói R0) đề xuất
**thu hẹp bảng Modbus TCP** chỉ còn ô web cần (giữ nguyên bảng nối tiếp cho board) + chốt chặn trong firmware (gói R1). Trước
khi thu hẹp phải kê đủ ô web 6081 đọc/ghi, thử trên HMIApp + web 6092. Ô ngoài vùng TCP thì mạng không ghi được (ghi `$1200` → ngoại lệ 2).
Chủ máy 08/10: kế hoạch này **không thêm phần cứng, không sửa EPLAN, không có Codex**.
Liên quan: [[project-dem-0710-20-viec]] · [[reference-delta-history-kich-bit-va-macro-chia]]
