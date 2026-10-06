# OTL-30A-AI-1002-v27 — đồng bộ giao diện 22 màn (03/10/2026)

- **Gốc:** `OTL-30A-AI-1002-v26.dpa` (SHA-256 `7351ef51…`), không đụng. Sao lưu: `_archive\261003_truoc-ui-G1\`.
- **Bản ra:** `OTL-30A-AI-1002-v27.dpa`, SHA-256 `801db5371e62a714d024f13290788b0fccdbc2f62a9a5d85551a605a0b42ad71`.
- **Sinh lại:** `python _script\ui_g2.py E` (ra `…-v27-dotE.dpa`, chép thành `v27.dpa`). Dựng mất khoảng 40 giây.
- **CHƯA nạp panel.**
- **Ảnh xem:** `anh-ket-qua-261003\08_v27_UI-moi\` (22 màn) và `09_so-sanh_v26-v27\` (trái v26, phải v27).

## Kết quả so với target của kế hoạch (mục 0)

| Target | v26 | v27 |
|---|---|---|
| Một phong cách cho 22 màn | 3 kiểu lẫn nhau (màn 1 xám–đỏ–đen, nhóm cấu hình vạch cam, bảng nâu/vàng) | XÁM–ĐỎ–ĐEN của màn 1 đã duyệt trên cả 22 màn |
| Chữ nhỏ hơn 14 | 157 phần tử (cỡ 10 và 12) | 0 |
| Số cỡ chữ đang dùng | 11 cỡ | 6 cỡ: 14 · 16 · 18 · 24 · 28 · 32 |
| Nhãn 16, nút 18, tiêu đề 24, số chính 28 | lẫn 12/14/16/20/22 | đạt; cỡ 14 chỉ dùng ở cột phải màn 2/3, thanh dưới và ô mốc rang |
| Nút cao 56, vùng chạm ≥ 44 | nhiều nút 27–40 px | 0 vùng chạm dưới 44 px (lint X6 trên 22 màn) |
| Chữ bị cắt / đè | — | lint điểm ảnh 22 màn, EN và VI: 0 lỗi |
| Không đổi chức năng | — | `ui_guard.py`: 0 vi phạm trên 1.222 phần tử nguồn |

Lint còn báo 5 cặp "chữ đè chữ" ở màn 2/3. Đó là cặp gió/áp suất hiện theo B10/B11, không bao giờ hiện cùng lúc.

## Thay đổi theo màn

| Màn | Thay đổi |
|---|---|
| 2 MANUAL, 3 AUTO | Thanh trên: nút chế độ + ô mốc rang (ô DE/FCs nhập được cao 44). Biểu đồ 768×426 (trước 825×480). Cột phải 216 px, nút ± 44×44. Thanh dưới 10 ô 92×88, mỗi ô hai vùng chạm 44. |
| 1 Setup | Giữ bố cục đã duyệt. Chữ lên 16/18/24, ô nhập có khung trắng cao 44, công tắc vẽ lại. |
| 5, 24, 25 cấu hình | Đầu trang đen + vạch đỏ, 3 thẻ, ô nhập khung trắng 200×56, nút Back/Next/Exit có icon. Màn 5 thêm thẻ ACCOUNT. |
| 9 hệ thống, 30 cân | Cùng khung với nhóm cấu hình. Nút hệ thống dùng icon nét. Nút ⇄ không nhãn đổi thành "Params / Thông số" (vẫn mở màn 5). |
| 6, 12, 13 hồ sơ | Bảng 10 dòng cao 48, cột thẳng hàng. Cột thống kê xếp lại, ô DE/FCs có khung nhập. Nút Compare đen, Delete chữ đỏ. |
| 19 so sánh | Bỏ bảng nâu/vàng. Hàng trắng, màu pha còn vạch 6 px đầu hàng. |
| 8, 11, 16, 17, 18, 20, 14 popup | Rộng 480, nút cao 56. Nút chính đen, nút xoá/dừng đỏ. |
| 10 lịch sử, 23 nhật ký | Đầu trang đen, nút Back chuẩn, bảng rộng 992, chữ 18 / 16. |
| 15 đăng nhập | Thẻ trắng, icon người dạng nét, nút đen. |

## Lỗi có sẵn ở v26 được sửa trong đợt này

- **Thang RoR lệch biểu đồ.** Thang 0–30 bên phải đặt lệch vùng vẽ: vạch 0 cao hơn đáy biểu đồ 24 px, vạch 5 lệch 19 px. v27 đặt thang khớp đúng vùng vẽ đo trên runtime (màn 2 và màn 3 có lề khác nhau).
- **Nhãn sai nghĩa ở popup tự chỉnh (màn 20).** Nút ghi "Close" nhưng macro ghi W40032 = 0, tức là dừng tự chỉnh. Đổi nhãn thành "Stop tuning / Dừng tự chỉnh", nút đỏ. Macro giữ nguyên.
- **Chữ tiếng Việt chưa dịch.** Popup 17/18 ("You have switched to…"), đèn Invalid/Valid màn hồ sơ.
- **Rãnh thanh tiến trình màu đen** (màn 14, 20, hồ sơ) đổi sang trắng, phần đầy màu đỏ.

## Đã xoá (phần tử trang trí, 56 cái)

Dấu ":" sau nhãn, chấm độ, khung và vạch ngăn cũ, 2 ô nền trống trên thanh dưới màn 3, bút chì cạnh ô không nhập được, 1 chấm 2×2 px lạc ở màn 9. Theo màn: màn 2 xoá 15, màn 3 xoá 18, màn 6/12/13 xoá 7/8/7, màn 9 xoá 1. Danh sách đầy đủ: `OTL-30A-AI-1002-v27.dpa.cho-xoa.txt` (dạng `màn:nPartsID`).

Thêm 102 phần tử trang trí mới (thẻ, khung ô nhập, vạch, 3 dòng chữ tiêu đề). Tổng phần tử: 1.222 − 56 + 102 = 1.268. Không phần tử mới nào có địa chỉ ghi, macro hay đích chuyển màn.

## Đã kiểm

- `ui_guard.py v26 v27`: 0 vi phạm. Giữ nguyên địa chỉ, macro, khoá liên động, cấp bảo mật, giới hạn, định dạng số, đích chuyển màn, số State và giá trị State.
- DIAScreen 1.8 biên dịch sạch, không cảnh báo, không sập khi đóng.
- `dpa_exact_lint` 22 màn, EN và VI.
- Chạy trên HMIApp, chụp đủ 22 màn.
- `_script\ui_smoke.py`: chạm 11 nút ở vị trí mới trên màn 2 (± trống/gió/gas, Charge, Mixer, Cooling), địa chỉ đổi đúng: 11/11.

## Chưa kiểm được

- **Tiếng Việt trên runtime.** Bộ mô phỏng luôn mở ở EN nên bản VI mới kiểm bằng lint (đo trên chữ đã biên dịch), chưa nhìn bằng mắt.
- **Máy thật.** Chưa nạp panel. Chưa thử chạm bằng tay và chưa thử đủ các trạng thái khoá liên động.
- Thử chạm tự động mới làm ở màn 2. Các màn khác dựa vào guard + lint vùng chạm.

## Việc cần anh quyết

1. **Đèn nhấp nháy.** Đèn lửa (thanh dưới) và đèn Invalid (hồ sơ) nhấp nháy bằng cách đảo màu, đỏ ↔ xanh lơ. Đây là hành vi có sẵn từ v26 nên tôi giữ nguyên. Muốn đỏ đứng yên thì tắt `Twinkles`.
2. **Biểu đồ nhỏ đi khoảng 17 %** diện tích để lấy chỗ cho nút ± 44 px và thanh dưới 88 px.
3. **Chữ trục biểu đồ vẫn cỡ 12.** Trục trái do biểu đồ tự vẽ, không đổi được; thang RoR giữ 12 cho cùng cỡ.
4. **Nhãn "Loop.", "W ThresHigh", "DifHigh", "MinPT"…** giữ nguyên. Cần anh cho nghĩa đúng trước khi đổi.
