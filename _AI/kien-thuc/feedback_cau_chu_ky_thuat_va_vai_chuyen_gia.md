---
name: feedback-cau-chu-ky-thuat-va-vai-chuyen-gia
description: "Câu chữ trên HMI / web / app: chuẩn kỹ thuật, đanh thép, dứt khoát; KHÔNG gọi 'chủ xưởng' / 'thợ vận hành' / 'công nhân' — dùng chế độ Chuyên gia / Tiêu chuẩn"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-12T02:16:09.426Z
---

Chủ máy 12/10/2026, hai lời dặn liền nhau khi soi HMI v28 trên panel thật:

1. "sửa tất cả câu từ, câu văn trong HMI sao cho chuẩn kỹ thuật hơn, đanh thép và dứt khoát hơn — ví dụ: PC/app điều khiển gas,
   gió, trống khi không auto" (câu cũ: "PC/app cầm gas, gió, trống…").
2. "đừng có dùng từ chủ xưởng hay thợ vận hành, nó phân biệt lắm, mình nên dùng từ khôn khéo hơn, ví dụ mode chuyên gia (chính là
   mode chủ xưởng), mode tiêu chuẩn (chính là mode cho thợ vận hành)".

**Why:** giao diện giao cho khách; chữ khẩu ngữ làm máy trông thiếu chuyên nghiệp, chữ gọi vai theo thân phận làm người dùng
thấy bị phân biệt.

**How to apply:** chữ hiện cho người dùng (HMI, web 6081, app, manual) — thuật ngữ kỹ thuật, câu lệnh ngắn chủ động: điều khiển
(không "cầm"), lỗi (không "hỏng"), đầu đốt (không "bếp"), trống (không "lồng"), khởi động lại, dao động; không "bạn / thì / cứ /
coi như". Vai: **Chuyên gia** (cấp 2 — EN Expert) · **Tiêu chuẩn** (cấp 1 — EN Standard); điều khiển tay ghi "Tay". Trong mã
nguồn / ghi chú nội bộ vẫn có thể còn chữ cũ, nhưng không được lọt ra màn. HMI v28: bảng thay + gác từ cấm ở
`113_HMI\1_HMI_noVR_AI\_script\ui_cau_chu.py` (bước Z50, chạy cuối `ui_zoom.lam`). Đây là suy diễn của tôi: lời dặn nói về HMI,
tôi áp luôn cho web / app vì cùng người đọc — nếu chủ máy muốn khác thì sửa.
Liên quan [[feedback-hmi-bo-cuc-the-va-nhan-en]] [[reference-tai-khoan-hmi-otl30]].
