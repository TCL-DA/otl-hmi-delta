---
name: feedback-cam-vach-mau-mep-nut
description: "⛔ CẤM TUYỆT ĐỐI dải/vạch màu nhấn gắn ở MÉP nút hay thẻ (vạch đỏ cạnh trên, gạch chân màu, sọc màu cạnh trái…) trong TOÀN BỘ sản phẩm OTL — chủ máy 11/10/2026 'cực ghét'"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-11T07:08:30.737Z
---

Chủ máy 11/10/2026, khoanh đỏ vạch đỏ 4 px Claude thêm ở cạnh trên các nút lệnh máy (bản thử v6 màn rang):
*"tôi cực ghét cái này, cấm tuyệt đối có cái này trong toàn bộ sản phẩm, nhớ lấy"* → *"cập nhập vô skill UI/UX promax luôn"*.

**Why:** chủ máy thấy dải màu dán ở mép nút/thẻ là trang trí rẻ tiền, làm nút trông như bị dán băng keo; không phải gu OTL.

**How to apply:**
- CẤM ở HMI, web 6081, app Roast Lab, bản thử, manual: vạch/dải màu ở cạnh trên · dưới · trái · phải của NÚT hoặc THẺ;
  CSS `border-top/left/bottom` dày màu nhấn, `box-shadow: inset` tạo sọc, `::before` dải mép; PIL `rectangle` sát mép ô.
- Muốn tách nhóm nút / báo đang chọn / đang chạy: dùng **màu nền cả ô**, **màu icon/chữ**, **khoảng cách + vạch ngăn giữa NHÓM**,
  **chữ trạng thái** ("CHẠY", "ĐANG MỞ"). Mục đang mở = đảo màu cả ô, KHÔNG gạch chân.
- Luật skill gợi ý "underline / accent border" (vd `nav-state-active` 'color/underline') → bỏ phần underline, dùng đổi nền.
- Đã ghi vào skill `ui-ux-pro-max` (mục OTL hard bans + luật `no-edge-accent-stripe` trong `data/design-books.csv` + cheatsheet).
- Chỗ đang có trong sản phẩm (quét 11/10): HMI `_script/ui_dock.py` (ô lệnh BẬT = vạch đỏ trên đỉnh; mục đang mở = gạch chân đỏ),
  `ui_tai_khoan.py` (vạch đỏ mép phải bảng thương hiệu); app `OTL Roast Lab.html` `.nsfav` border-left 6px, `.profcard` border-left 4px.
  Chưa rõ có tính là cùng loại không (chờ chủ máy): vạch đỏ 4×18 trước tiêu đề thẻ (`ui_otl_style.py`, `ui.html .the h3::before`,
  `bao_ve.py h1::before`), vạch đỏ cạnh tiêu đề trang (`ui_parts/ui_g1/ui_g2` accent 7×40). KHÔNG tính: vạch chú giải màu kênh
  BT/ET/RoR (chức năng), gạch chân ô đang gõ số `.ovedit` (dấu hiệu nhập liệu) — trừ khi chủ máy nói khác.
- Liên quan [[feedback-bo-ao-otl-do-xanh-den-xam]] · [[feedback-thiet-ke-dung-ui-ux-pro-max]] · [[feedback-sua-ca-loai-loi]].
