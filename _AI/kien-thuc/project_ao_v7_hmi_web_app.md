---
name: project-ao-v7-hmi-web-app
description: "Bộ áo V7 (11/10/2026, không đen, xám đá + đỏ) đã áp vào HMI v28 — bản mới nhất LO68 12/10 (mô phỏng, CHƯA nạp/commit; file nạp bàn thử NAP-CAI-NAY_BAN-THU_v28-LO68_1012.dpa), web 6081 (ui.html — CÓ HIỆU LỰC NGAY) và Roast Lab (bỏ vạch mép)"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-11T12:15:35.262Z
---

Chủ máy duyệt bản V7 (89/100) và bảo "ok sửa đi" (11/10/2026). Trạng thái tối 11/10:

- **HMI v28**: bước Z43 `113_HMI\1_HMI_noVR_AI\_script\ui_ao_v7.py` (gọi trong `ui_zoom.py` trước `kiem_nen_man_phu`), cộng thêm sửa nguồn ở theme_otl / ui_dock / ui_otl_style / ui_tai_khoan / ui_giai_thich / ui_preheat / ui_pha / ui_ngon_ngu (`vach_tieu_de: 0`). Bản dựng `thu-nghiem\AP4\nap\T-R0-1011-LO62.dpa`. Đã soi bằng mắt trên máy ảo; 8 bài thử emu đạt 8/8 (129 mục, 0 lỗi). Web: soi_bo_cuc_web 21/21, pytest kiem 55/55. **CHƯA nạp panel, CHƯA commit** (repo 113_HMI, nhánh `v28-lo50-1010`). Sao lưu: `_script\_luu-tru\truoc-ao-v7_261011\`.
- **Web 6081** (`112_Quanly\noVNC`): ui.html, bao_ve.py (trang đăng nhập), noVNC-1.5.0/panel.html. `--chinh` = đỏ #B91C1C (nút chính), `--dao` = #57534E (mục đang mở / đang chọn), vạch kênh 4×14 → chấm tròn 10 px. ui.html được đọc lại mỗi lần tải trang, nên **web 6081 thật đổi ngay**. bao_ve.py cần khởi động lại dịch vụ thì mới có hiệu lực. Bài kiểm `kiem/test_bo_ao_otl.py` (cấm đen, cấm vạch mép) và B19 trong `soi_bo_cuc_web.py` đã viết lại cho V7. Sao lưu: `noVNC\_luu-tru\truoc-ao-v7_261011\`.
- **Trang đăng nhập web** (11/10 chiều, chủ máy hỏi "đăng nhập bằng tài khoản nào"): chưa có tài khoản nào thì `/dang-nhap` tự chuyển về `/`; trang có hướng dẫn (ai cấp, hai vai trò, khoá 5 phút); lệnh tạo tài khoản chỉ hiện khi mở trên chính máy chạy web. Bài kiểm `kiem/test_trang_dang_nhap.py`. CLI `them` giờ bỏ dấu cách thừa của mật khẩu (bẫy `set X=abc && …` của cmd). Web 6081 thật phải khởi động lại mới có.
- **Roast Lab**: bỏ `border-left` của `.nsfav` / `.profcard`. ĐÃ build EXE (md5 khớp). Sao lưu ở `docs/ui/backup/OTL Roast Lab.pre-bo-vach-mep-20261011.html`.
- **LO64 (11/10 tối, thay LO62)**: ZOOM64 → `AP4\nap\T-R0-1011-LO64.dpa`. Sửa 3 lỗi soi từ ảnh chủ máy gửi: (1) màn Tài khoản — Show PINs lòi 3 px khỏi thẻ, đã dời về (702,430); dòng báo từ chối dời lên (702,374); nút chính đổi sang đỏ (`ui_tai_khoan._mat_nut`); (2) nút Xoá ở màn 6, 12, 13 bị trống khi chưa khoá, nay thêm icon thùng rác (`ui_otl_style.icon_xoa_khi_mo`, bước Z28); (3) chữ "ON" trên ô lệnh đang bật (`ui_dock`). 8 bài thử emu đạt (129 mục, 0 lỗi). Còn một chỗ: đèn khoá của tấm che thông số thợ ở màn 6 (phần tử 265) lòi 8 px khỏi thẻ, chưa sửa.
- **LO65 → LO68 (12/10 rạng sáng, thay LO64)**: `R0-1012-ZOOM68.dpa` → `AP4/nap/T-R0-1012-LO68.dpa` (SHA1 e75823db…) = `1_HMI_noVR_AI/NAP-CAI-NAY_BAN-THU_v28-LO68_1012.dpa` + tệp `_HUONG-DAN.txt` (9 điểm mới, trình tự nạp, 13 mục CẦN SOI TRÊN PANEL THẬT a–m). Thêm trong `ui_zoom.py`: thẻ nhớ ghi vòng (`VONG_TOM_TAT`), tấm che Hồ sơ khít viền (`CHE_HO_SO` x 732), Z44 gợi ý đồ thị trống (`$816`, Lua `lua_do_thi_gian.lua`), Z45 icon ⚠ chớp khi có cảnh báo nghiêm trọng chờ xác nhận (`$817`, ô đè màu `theme_otl.DO`), Z46 chữ trắng trên nút Start / Stop đỏ + bỏ chấm, Z46b số mã trắng trên ô đỏ (hai bản ô số ẩn / hiện theo `$991.0`), Z11 icon con trỏ ở thẻ số-tại-con-trỏ, Z47 công tắc Phụ trợ vẽ thẳng màu V7. Kiểm LO68: 8 bài chức năng đạt (phông chạy lại lúc máy rảnh 13/13, tài khoản 70/70) + `soi_ban_dung_emu.py` 30/30 ×2 + `thu_lua_vong.py` 14/14 + Lua biên dịch đạt. Firmware trong thư mục làm việc build đạt (RAM 73,0 %, Flash 40,8 %), không nạp.
- Vẫn chưa làm: ký hiệu ưu tiên P2–P4 cho cảnh báo thường (chưa có bảng mức ưu tiên từng mã — cần chủ máy chốt); sửa `W.setk` / `_rebuild_screen` trong dpa_writer.

**Why:** chủ máy bỏ màu đen, cấm vạch màu ở mép (xem [[feedback-cam-vach-mau-mep-nut]] và [[feedback-bo-ao-otl-do-xanh-den-xam]]).
**How to apply:** nạp LO68, commit hay build EXE thì chỉ làm khi chủ máy bảo. `kiem/test_tai_khoan_day_du.py` và `test_r0_tai_khoan.py` dùng cổng 6092: phải tắt web thử 6092 trước khi chạy pytest, không thì báo 401 giả.
