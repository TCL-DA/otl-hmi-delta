---
name: project-hmi-font-noto-r0
description: "08/10/2026 tối: HMI OTL-30A v28-R0 đổi font Arial -> Noto Sans (chủ máy: 'font méo mó, chưa đẹp') + UI/UX gộp một lượt — ĐÃ NẠP panel thật 20:02, commit 113_HMI 132d768; còn 2 lỗi chỉ panel thật thấy — chủ máy về, 'xíu làm tiếp'"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-08T13:06:36.092Z
---

Chủ máy 08/10/2026 13:24: "kiểm tra kỹ lại font chữ trong toàn bộ giao diện… nâng cấp lại"; 18:0x: "gộp hết lại kể cả UI/UX, chứ ko phải mở riêng lẻ từng cái".
Bản `113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1008-v28-R0.dpa` mã băm 4aa60a05 (python `_script\ui_r0.py dung`), gác 0/0, nạp panel thật 20:02 (bản sao `thu-nghiem\AP4\nap\R0-NOTO_nap.dpa`).

**Đã làm (chưa commit, repo 113_HMI):** `ui_font.py` (đổi font + hạ cỡ chỗ tràn, bỏ qua chuỗi 1 ký tự và ô số kit đã đo — `K.SO_KIT`);
`K.dung_font('Noto Sans')`; chế độ gom lỗi `OTL_GOM_LOI=1` (`K.loi_chu`, ui_r0 ghi `thu-nghiem\AP4\gom_loi_R0.json`, không ghi bản ra);
bảng nhãn ngắn `K.NHAN_NOTO` (P.chu tự tra); chữ nhiều dòng Noto = số dòng × 22 px; **chữ đậm Noto vẽ lúc chạy = 1,03×PIL+1 (+2 nếu có '°'), cỡ ≥24: 1,08×PIL+1**
(đo HMIApp `thi_nghiem_noto_ngat.py`: 'FCs °C' cần PIL+4; chữ thường Noto lúc chạy HẸP hơn PIL ~10 %);
ngày bảng màn 10 + 22 = DateFmt 1 (DD/MM/YYYY — Delta KHÔNG có DD/MM ngắn; bảng mã đã ghi skill dopsoft-dpa);
ĐNTĐ-73 (chủ máy chọn A: lề nhãn ô điều hướng/dock + 2:196/233/237 ≥ 6 px khi Noto); ĐNTĐ-74 (chủ máy chọn: icon hồ sơ 24 px thay chữ nguồn "Profile/Hồ sơ" ở thẻ gió/áp hút/trống);
mục cho phép FONT-R0, R0-NGAY-10, R0-NGAY-22; PROJECT_KEYS thêm ElementFontName/MultiLangFontName.
Bài thử dùng `thu-nghiem\AP4\ban_thu_tcp_rong.py` (R0 thu hẹp TCP -> bộ thử HMIApp không ghi được T3.NEN).

**Còn mở (thấy trên PANEL THẬT 20:03, HMIApp không có):** (1) thẻ con trỏ: panel vẽ "BT", "Gas" ĐẬM (thiết kế thường) -> "Ga" bị cắt, "RoR 0.0" như hai chuỗi chồng — nghi panel dùng chung kiểu cho chuỗi trùng (như PH-43), chưa đo;
(2) nhãn dock 2 dòng: dòng 2 trên panel thấp hơn, chân chữ chạm viền dưới nút. Cần đo trên panel thật (nạp tạm bản thử) trước khi sửa.
Chấm HMIApp: bản thử R0cham2 (`cham-diem-R0cham2\`). Thư mục `mcp-dpa\emu\work` bị gắn ReadOnly + desktop.ini (16:11) -> `attrib -R … /S /D` trước khi chạy HMIApp.

**Chỗ dừng 08/10 ~20:15 (chủ máy "lưu lại đi, xíu làm tiếp, giờ tôi về"):** commit 132d768. Việc kế: (a) xin phép NẠP TẠM bản thử lên panel
(đề nghị đã gửi, chủ máy CHƯA trả lời) để đo: chuỗi trùng có bị vẽ chung kiểu đậm/thường không, số có để bóng khi đổi giá trị không,
nhãn 2 dòng cần cao bao nhiêu; (b) gom sửa thẻ con trỏ + nhãn dock; (c) nạp lại R0, commit. DIAScreen có thể còn mở bản `nap\R0-NOTO_nap.dpa`
(DIAScreen tự lưu đè bản sao này, không phải bản gốc). Chấm HMIApp bản cuối: cỡ chữ min 16 EN/VI, 0 nút < 44, 0 khe < 14.

**Why:** chủ máy muốn giao diện đẹp như WinCC; HMIApp ≠ panel thật về cách vẽ font.
**How to apply:** sửa tiếp bằng chế độ gom, đo trên panel thật cho mọi luật font; dời ô chỉ khi `K.FONT_UI != 'Arial'` để bản cũ dựng lại y hệt. Liên quan [[project-goi-r0-khoa-co-ban]] [[project-hmi-otl30-v28-ke-hoach]] [[reference-delta-luat-runtime-ap2]]
