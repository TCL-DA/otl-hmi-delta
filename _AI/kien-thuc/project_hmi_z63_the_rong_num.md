---
name: project-hmi-z63-the-rong-num
description: "Z63 (20/10/2026) thẻ rộng + thước 0–100 % khi theo núm vặn (màn 2) — bản ZOOM100 / LO100 ĐÃ NẠP panel bàn thử, chưa commit; số lớn = mức ra W40067/65/66, KHÔNG phải $M36; bẫy mô phỏng W ≠ $"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-20T11:58:56.371Z
---

Chủ máy 20/10 (web 6081, bật núm ở màn 36): "ủa xấu v. có cách nào đẹp chỗ này hơn không" → chọn "Thẻ rộng + thước", "soi mô phỏng xong nạp luôn".

**Đã làm:** `113_HMI/1_HMI_noVR_AI/_script/ui_the_num.py` (Z63, gọi trong `ui_zoom.lam` sau Z62; chạy nhanh `python ui_the_num.py <ZOOM vào> <ZOOM ra>`).
Bản `AP4/R0-1020-ZOOM100.dpa` → `AP4/nap/T-R0-1020-LO100.dpa` NẠP panel 169.254.116.153 lúc 18:00 20/10 (65 s, tự đăng nhập).
Mô phỏng 9 bài 160/160. CHƯA commit (113_HMI). Chưa áp bản DIEN 110WS/110CS.
- Theo núm ($460.0 gas+gió, $460.1 trống, $460.2 = núm VÀ không áp hút): thẻ 732..1016 phủ thẻ hẹp, xếp NGAY DƯỚI lớp che công nhân.
- Số lớn + kim = MỨC RA (W40067 gas / W40065 gió / W40066 trống ×10). ⛔ Theo núm firmware KHÔNG ghi ngược $M36/35/34 → số $M trên thẻ hẹp là số cũ vô nghĩa. Không có ô "vị trí núm" riêng → thước chỉ MỘT kim.
- Nhãn nguồn = đèn 3 trạng thái đọc thẳng W40015 (0 Núm vặn · 1 PC · 2 Tự động). Bỏ 3 nhãn 'Núm' của Z55; khung khoá ± gas $913 → $460.6.
- Ô mới: kim $468/$469/$470 (Lua), chép mức ra $472/$473/$474 (macro đồng hồ, 487 → 491/512 dòng).

**Bẫy:** bộ mô phỏng giữ W4xxxx và $ RIÊNG (kể cả có board ảo) — Lua `rd(66)` thấy 0 dù W40067 = 405; panel thật thì trùng. Đọc board trong Lua → chép bằng macro. Bài thử ra ảnh 819×480 + chạm trượt = cửa sổ mô phỏng bị thu 80 % sau phiên MCP; chạy lại là đạt.
Bàn thử không có núm thật: bật cấu hình núm thì gas đọc chân analog trôi (đo 100 %).
Panel thật 20/10 18:2x (chủ máy "test trên màn thật luôn đi"): scratchpad `thu_z63_that.py` 10/10 (VR3, VR2, núm hỏng, PC, áp hút,
công nhân) + soi ảnh. Để lại $M62 = 36591 (VR3) cho chủ máy xem — trước đó 36588 (không núm).
Liên quan [[project-mot-ban-nhieu-may]] · [[feedback-an-thiet-bi-khong-lap]] · [[project-ban-thu-board-panel-that]]
