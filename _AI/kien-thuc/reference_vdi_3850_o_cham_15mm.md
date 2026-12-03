---
name: reference-vdi-3850-o-cham-15mm
description: "Chuẩn Đức cho màn cảm ứng máy: ô chạm > 15×15 mm, khe ≥ 3 mm (VDI/VDE 3850 Blatt 3:2015 §6.2 + DIN EN ISO 9241-410:2012) — KHÁC chuẩn điện thoại 44 px / 8 px của UI/UX Pro Max"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-03T17:44:33.471Z
---

Số đo đã mở nguồn ngày 04/10/2026 (bảng kiểm công thái học máy, mục 9.2.1, dẫn điều khoản):
<https://resources-eu-prd.wk-onega.com/docmedia/attach/WKDE-LTR-DOCS-PHC/ccc_1900_checkliste31.pdf>

- **VDI/VDE 3850 Blatt 3:2015 §6.2 + DIN EN ISO 9241-410:2012 J.2.2.1 / J.2.2.2:** ô vuông/chữ nhật **> 15 × 15 mm**, ô tròn **> 20 mm**; khe không nhạy giữa hai ô **≥ 3 mm**; ô kích hoạt chức năng an toàn phải lớn hơn rõ. Chuẩn cho phép nhỏ hơn với màn chính xác cao → ngoại lệ phải ghi lý do.
- **§6.4:** phản hồi nhìn/nghe ngay khi chạm. **§6.5:** thông tin an toàn/hay nhìn không bị cửa sổ hoặc bàn tay che; chú ý thuận tay trái/phải.
- VDI/VDE 3850 Blatt 1:2014 §5.1.4: phần tử không dùng được phải đánh dấu. Blatt 2:2017 §9.6: cùng chức năng cùng vị trí.

Quy đổi panel Delta DOP-110CS 10,1″ 1024×600 (0,2162 mm/px): 15 mm = **70 px**, 3 mm = **14 px**, 20 mm = 93 px. Skill UI/UX Pro Max khuyên 44 px / 8 px (chuẩn điện thoại) = 9,5 mm / 1,7 mm → **không đạt chuẩn máy**; khi làm HMI máy thì chuẩn máy thắng.

Cỡ chữ theo EN ISO 9241-303 (tối thiểu 16′, nên 20–22′), chữ hoa Arial = 0,716 cỡ chữ: ở 1,5 m, cỡ 48 → 17,0′; cỡ 40 → 14,2′ (trượt); cỡ nhỏ nhất đạt 16′ là 46.

Cũng đã tra: DIN EN 60204-1 (VDE 0113-1):2026-06 có thật (thay 2019-06); DIN EN ISO 13577-2 thay DIN EN 746-2 từ 09/2024.

Áp dụng: hồ sơ HMI v28 ([[project-hmi-otl30-v28-ke-hoach]]), và mọi màn cảm ứng trên máy sau này (kể cả app Roast Lab chạy trên tablet gắn máy).
