---
name: project-doi-mau-hmi-theo-web
description: "VIỆC CHỜ: đổi màu chú giải / đồ thị trên HMI .dpa cho khớp bộ màu chung web 6081 đã chốt 14/10/2026 (gas cam, RoR tím, pha xanh lá / vàng nghệ / nâu)"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-14T04:54:37.647Z
---

Chủ máy 14/10/2026 chọn "Đổi web, ghi việc đổi HMI": web 6081 (đồ thị trang mẻ, ô số dò, ảnh lưu, ảnh tem) đã sang BỘ MÀU CHUNG
(`noVNC/xem_me.js` `MAU_DT` / `PHA_MAU` / `PHA_CHU` / `PHA_TREN`): BT #1565C0 · ET #C62828 · RoR #7C3AED · gas #EA580C (chữ #C2410C) ·
gió #0891B2 · trống #57534E; pha Sấy #65A30D · Maillard #CA8A04 (chữ trên nền: #422006) · Phát triển #7C2D12. Nâu #8D5524 vẫn = tiến
trình rang (đèn pill).

**Còn lại:** HMI .dpa (OTL-30A, `F:\Project\113_HMI\…`, theme `_script/theme_otl.py`) vẫn chú giải cũ: Sấy xanh dương, Maillard nâu, gas
nâu, RoR xám — thấy rõ khi web hiện màn panel cạnh đồ thị web.

**Why:** web hiện màn panel ngay cạnh đồ thị web — hai bên lệch màu thì người xem phải tự dịch màu.

**How to apply:** làm SAU khi phiên đang sửa HMI (14/10) xong; đọc 2 sổ lỗi dpa trước ([[feedback-dpa-so-loi-va-toc-do]]), đổi trend pen
+ ô chú giải pha, soi điểm ảnh mọi trạng thái. Kiểm `kiem/test_bo_ao_otl.py::test_bang_mau_web_khop_theme_hmi` (đọc token theme HMI)
nếu thêm token màu mới vào theme. Liên quan [[project-web-r1-dong-icon-1310]].
