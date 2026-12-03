---
name: project-code-30kg-khong-vr-110ws-cacao-ca-phe
description: "Bộ code đang làm (firmware repo 100 nhánh feat/roast-lab-datasource + HMI v28 trong 113_HMI/1_HMI_noVR_AI) là của MÁY RANG 30 KG, bản KHÔNG VR, màn DOP-110WS, rang CACAO và CÀ PHÊ, máy màu ĐỎ, bán đi Long An"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-12T08:23:24.188Z
---

Chủ máy 12/10/2026 (đang rang thử 5 hồ sơ trên bàn thử): "code này cho máy rang 30kg bản ko VR và dùng 110WS dùng để rang cacao
và cà phê, nhớ lấy".

- **Máy:** OTL 30 kg. **Bản không VR** — gas / gió / trống đặt trên HMI (firmware `SOURCE_AI_VR_FROM_HMI true` trong Config.h,
  thư mục HMI `1_HMI_noVR_AI`), không có biến trở tay.
- **Màn:** Delta DOP-110WS (có cổng mạng -> có web 6081, VNC, Modbus TCP). Cùng ngày chủ máy cũng nói bản HMI này dùng cho cả
  110CS (không mạng, không web) — HMI tự ẩn dòng địa chỉ web khi không có mạng (Z52), nhưng máy đang nói tới ở đây là 110WS.
- **Sản phẩm rang:** cả CACAO và CÀ PHÊ trên cùng một máy.
- **Màu máy:** ĐỎ (chủ máy 12/10/2026: "màu đỏ").
- **Nơi giao:** máy bán đi **Long An** (chủ máy 12/10/2026: "bán đi Long An"). Chưa biết tên khách / ngày giao. Chỉ ghi ở bộ nhớ
  và tài liệu ngoài repo — KHÔNG viết tên, địa chỉ khách vào repo.

**Why:** để không nhầm với các cấu hình khác trong cùng repo (06ALS, 15 kg, 12 kg CMS, bản có VR) khi sửa firmware / HMI / tài liệu.

**How to apply:** mọi quyết định về thông số, ngưỡng nhiệt, câu chữ, hồ sơ mẫu phải hợp với máy 30 kg và CẢ hai loại hạt
(cacao rang nhiệt thấp, lâu hơn cà phê — đừng mặc định mốc FCs / nhiệt xả của cà phê là duy nhất; tên mốc 'FCs' vô nghĩa với
cacao). Trước khi phát hành kiểm `Config.h` đúng cấu hình máy 30 kg không VR. Chưa hỏi chủ máy: cacao dùng chung hồ sơ / màn với
cà phê hay cần chế độ riêng. Liên quan [[project-cacao-machine-config]] [[project-30kg-loader-vacuum-gio-0915]]
[[project-ban-thu-board-panel-that]] [[project-hmi-otl30-v28-ke-hoach]].
