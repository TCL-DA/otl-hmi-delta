---
name: feedback-bo-ao-otl-do-xanh-den-xam
description: "Bộ áo giao diện OTL (chốt 10/10/2026): đỏ · ĐEN NHÁM · xám · nâu · xanh dương cho TOÀN app (HMI + web 6081); icon khối đặc ít nét; không đèn LED/màu mè; không ghi model máy; tên 'OTL Roast Lab'"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-11T07:13:10.211Z
---

Chủ máy 10/10/2026, nhiều lượt liên tiếp khi soi thanh nút dưới HMI:
- *"cải tiến mấy cái nút này xịn xò hơn, có chất riêng với OTL"* → rồi *"các nút phải hài hoà màu sắc với tổng thể"*
- *"tối giản đừng có led lủng màu mè hoa lá hẹ"*, *"tham khảo từ các icon của tôi (SVG, charge, drop…)"*
- *"không hề hài hoà, cho phép bạn tinh chỉnh icon lại"* → *"các icon chưa đạt, sửa lại cho ÍT NÉT hơn và có chất riêng hơn"*
- *"phối lại màu toàn bộ app theo màu đỏ, đen nhám, xám, nâu, xanh dương"* (thay tông xanh đen navy làm trước đó)
- *"đừng để lộ OTL-30 này, vì giao diện này có thể cho nhiều máy khác xài"* · *"đặt tên giao diện là OTL Roast Lab"*

**⚠ 11/10/2026 chủ máy: "tôi không thích màu đen nữa, loại bỏ màu đen ra, phối lại màu"** → bỏ ĐEN NHÁM khỏi bộ áo (dock, nút ±, nút chính, dải trạng thái). Bản thử đang chờ duyệt (`scratchpad/phoi_mau/khong_den_v3.png`, chưa sửa .dpa/web): nền xám sáng #E4E4E7, nút điều hướng trắng viền #767B85, nhóm nút LỆNH MÁY nền xanh nhạt #E2ECF7 viền #5A82B8 chữ xanh #1565C0, nút ± xanh nhạt dấu xanh, nút chính xanh dương đặc chữ trắng, chữ chính xám xanh than #3D434D (không đen tuyền), đỏ chỉ còn ở kênh ET + báo động, giai đoạn Phát triển nâu đậm #5C3A1E. Phần "đen nhám" bên dưới là LỊCH SỬ, đừng áp nữa.
→ Cùng ngày chủ máy chốt hướng: **"xám và đỏ là chủ đạo nhé, xanh dương ít ít thôi nhưng vẫn phải có"**. Bản v4 (`scratchpad/phoi_mau/xam_do_v4.png`, script `phoi_v4_xam_do.py`, chờ duyệt): dải dock xám #D4D4D8, nút điều hướng xám nhạt #F4F4F5 viền #71717A chữ #3D434D; nhóm LỆNH MÁY nền trắng viền + chữ + icon ĐỎ #B91C1C (đang bật → cả ô đỏ chữ trắng + "ĐANG MỞ/ĐANG CHẠY"); nút ± xám #E4E4E7 dấu đỏ; nút chính "Bắt đầu mẻ" đỏ đặc chữ trắng; chế độ chữ đỏ; xanh dương CHỈ còn kênh BT, giai đoạn Sấy, đường RoR. Claude đề xuất thêm v5 (`xam_am_v5.png`, `phoi_v5_xam_am.py`): XÁM ẤM tông đá (#D6D3D1 dải, #F5F5F4 nút, viền #78716C, chữ #44403C) + đỏ CHỈ ở nút chính, chế độ, icon nhóm lệnh, kênh ET; dấu ± xám than — ước 82 điểm (v4 = 80). Chờ chủ máy chọn v4 hay v5. Chấm kỹ bằng skill: v5 = 79 (nhóm lệnh lẫn nhóm điều hướng, mặt nút chênh 1,09:1). v6 (`v6_len90.png`, `phoi_v6_len90.py`) = v5 + [vạch đỏ 4 px đầu nút lệnh — chủ máy CẤM, đã gỡ, xem [[feedback-cam-vach-mau-mep-nut]]] + ô đang chạy đỏ đặc kèm "CHẠY" + báo động mức 2 tam giác hổ phách đậm #B45309 có số (huy hiệu + cạnh giá trị, nháy tới khi xác nhận) + câu hướng dẫn đồ thị trống + gom xám ấm = 88 (đã báo nhầm 89). **V7 (`V7.png`, `phoi_v7.py`) = bản mới nhất, 89/100**: bỏ vạch mép, tách nhóm dock bằng nền cả ô (điều hướng xám đá #E7E5E4, lệnh máy trắng icon đỏ, vạch ngăn giữa nhóm), nút ± hẹp lại → khe ±↔ô số 15,7/14,3 px, nút "Rang thường" nền xám đá viền 2 px; chữ ≥ 7,8:1. Làm thật thêm nháy báo động + phản hồi nhấn ≤100 ms → ~91. Chuẩn chủ máy thắng luật sách "đỏ chỉ cho báo động" → báo động phải tách bằng HÌNH ký hiệu + NHÁY + chữ, không chỉ màu.

**Why:** muốn nhận diện OTL riêng nhưng sạch, hài hoà một bảng màu cho cả app; một bộ giao diện dùng cho nhiều cỡ máy.

**How to apply:**
- Bảng màu (code `113_HMI\…\_script\theme_otl.py`): đen nhám `#1C1C1F` (dải trạng thái, dock, nút chính, bảng thương hiệu), ô `#2A2A2E`; xám nền `#E4E4E7`, thẻ trắng; ĐỎ `#DC2626` = đang bật / đang mở / đang chạy / lỗi; NÂU `#8D5524` = tiến trình rang (bước đã qua, cột mức, kênh Gas); XANH DƯƠNG `#1565C0` = dữ liệu / OK (thay xanh lá cũ). Vàng hổ phách chỉ cho cảnh báo.
- Icon: KHỐI ĐẶC khoét âm bản, 1–2 khối mỗi icon, cùng cỡ 20 px, cùng hàng (`icon_dock.py`) — KHÔNG kiểu nét mảnh, KHÔNG ghép SVG gốc nguyên xi (lệch cỡ / nét). Mô-típ lấy từ bộ SVG riêng `F:\Kho-anh\04_Icon-HMI\OTL-06ALS-CMS-Cacao_20261003\assets\icon-otl` (file xuất Illustrator khai màu bằng `<style>` — đọc qua `icon_otl.py` nhúng CSS).
- Trạng thái: BẬT = cả ô đỏ, icon + chữ trắng; mục đang mở = ô trắng đảo màu; không đèn LED, không quầng, không gờ sáng, không gradient.
- Chốt 10/10 (hỏi chủ máy): công tắc Bật/Tắt ở cài đặt = CÔNG TẮC I/O kiểu máy (rãnh đỏ + 'I' / rãnh xám + 'O', không chữ); tiêu đề
  thẻ có vạch đỏ 4×18; nút ± ô đen nhám dấu trắng; nút hành động chính (Open preheat, Start preheat, Start batch) đen nhám, đang chạy
  -> đỏ. Code `ui_otl_style.py` (Z28). Nút Start batch: mặt đổi theo W40151 nhưng chữ/icon theo W40001 -> lớp đỏ là đèn đọc W40001.
- Không ghi model / cỡ máy trên HMI, web, tên file hiển thị. Tên giao diện: "OTL Roast Lab". 10/10 đã gỡ: file USB 'OTL_' (ui_zoom BG2),
  web gom về `112_Quanly\noVNC\ten_may.py` (TEN / TIEN_TO / TIEN_TO_USB đọc cả file cũ). Còn sót: chữ gợi ý "24 kg" ở màn Settings.
- **Web 6081 cũng theo bảng này (11/10/2026, chủ máy: "cải tiến tiếp cho cùng tone màu với HMI" — web đang tông navy):** `112_Quanly/noVNC/ui.html`, `noVNC-1.5.0/panel.html`, trang đăng nhập trong `bao_ve.py`. Hai vùng như một màn HMI: ray / thanh trên / thanh dưới = ĐEN NHÁM (ô #2A2A2E, mục đang mở = ô trắng đảo màu, đèn = khối vuông); ngăn kéo = XÁM SÁNG (thẻ trắng, tiêu đề vạch đỏ, nút chính đen nhám, đầu ngăn dải đen). Trên nền đen dùng bậc sáng của cùng màu cho chữ: xanh #64A8F0, đỏ #F87171, nâu #C98F5A. Kênh: BT xanh · ET đỏ · Gas nâu. Phẳng: không bóng, không quầng, không mờ nền. Gác: `kiem/test_bo_ao_otl.py` đối chiếu thẳng `theme_otl.py` + bước B19 của `kiem/soi_bo_cuc_web.py`. Icon web đã là KHỐI ĐẶC (bánh răng + tam giác dựng theo công thức `icon_dock.py`).
- **Đổi màu thôi là CHƯA đẹp** (11/10/2026, chủ máy gửi ảnh: "chưa đẹp … cái web á" ngay sau bản chỉ thay bảng màu): ô nào cũng viền 1 px như nhau = lưới hộp, không có phân cấp. Bản được: ô KHÔNG viền (nền + khoảng trắng); BT / ET / RoR là ô chính số lớn có vạch màu kênh; số phụ gom MỘT thẻ dạng hàng; trạng thái gom MỘT thẻ; điều hướng là hàng icon + chữ, chỉ mục đang mở mới thành ô trắng; viền "đang giữ quyền" mảnh 2 px. Tự soi ở ĐÚNG cỡ cửa sổ chủ máy hay dùng: Chrome nửa màn ≈ 1463 × 725 CSS px, tỉ lệ 175 % (Playwright `device_scale_factor=1.75`) — ray chỉ còn 152 px, chữ dễ gãy dòng xấu.
- Xem [[feedback-thiet-ke-dung-ui-ux-pro-max]] · [[feedback-che-thong-so-bang-muc-va-giai-doan]].
