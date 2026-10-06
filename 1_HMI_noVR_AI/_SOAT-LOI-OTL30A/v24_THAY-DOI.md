# OTL-30A-AI-1002-v24 — sửa lỗi HMI thật (03/10/2026)

Gốc: `OTL-30A-AI-1002-v23.dpa` (không đụng). Sinh lại được bằng `_script/make_v24.py` (125 thao tác).
Kiểm: biên dịch bằng DIAScreen 1.8 → `dpa_exact_lint` (chính xác điểm ảnh, cả EN và VI) → chạy HMIApp
thật (bộ mô phỏng) với giá trị thật. **CHƯA nạp panel.**

## Đếm lỗi đúng (thay con số 1.941 bị thổi phồng)

| | v23 EN | v23 VI | v24 EN | v24 VI |
|---|---|---|---|---|
| Chữ tàng hình / tương phản thấp (X5) | 17 | 21 | 0 | 0 |
| Chữ đè icon (X10) | 12 | 12 | 0 | 0 |
| Chữ tràn khung (X1) | 0 | 2 | 0 | 0 |
| Chữ đè chữ / đè nút thật (X3, X4 không loại trừ) | 1 | 2 | 0 | 0 |
| Số đè chữ ở dải giá trị THẬT (X9, vd 100 %) | 4 | 5 | 0 | 0 |
| Cùng địa chỉ hiện độ lớn khác (X7) | 1 | 1 | 1 (W40085, chờ quyết) | 1 |
| Bản dịch VI sai nghĩa / thừa | — | 37 ô | — | 0 |

(Dải thật dùng khi đếm X8/X9: chân không ±1000 Pa, cân -5,0…999,9 kg, tiến trình 0…100 %, gas 0…100 %.)

Còn lại không phải lỗi: X3 = 9 cặp ẩn/hiện loại trừ nhau (B10/B11); X6 = 98 vùng bấm < 40 px (tham khảo).

## Đã sửa

1. **Popup Warm-up (14)**: ô Target $M52 Gain 10/DotNum 1 → Gain 1/DotNum 0 ("210" khớp Set temp);
   số + °C cam #FF8000 (2,15) → #B35900; nút **START chữ trắng trên ảnh trắng** → chữ đen; '%' rộng 13 → 18.
2. **Nút chữ trắng tàng hình** (Style 3, mặt không vẽ): Preheat màn 4, Config / PC Control / Switch to auto /
   Preheat màn 21–22 → Style 0, mặt cam đậm #D9600B (chữ trắng 3,7).
3. **Popup Xoá hồ sơ (8) / Xoá tất cả (11)**: thêm nút **Cancel / Huỷ** (ghi $777 + CLOSESUBSCREEN), nút Xoá
   thu còn nửa; chữ canh phải để không đè icon.
4. **Màn 5/24/25**: Back / Next / Exit hết dùng chung "⇆" → chevron trái / chevron phải / mũi tên quay về;
   icon sát trái, chữ canh phải (trước đây chữ nằm đè giữa icon). Màn 9 Scale / Lock cũng vậy.
5. **Màn 12**: xoá nút "trang sau" thừa (12/12) nằm chồng lên nút Refresh.
6. **Màn 4**: xoá nút "Hand" lặp (4/54) → hết chữ Hand hiện 2 lần.
7. **Số tiến trình "100 %"** (màn 6/12/13/20): khung số canh giữa chồng khung "%" → đo runtime ra "100%"
   chữ 0 đè %. Khung số kết thúc đúng chỗ % bắt đầu, canh phải.
8. **Màn 19**: chữ xám trên ô màu (DRYING / MAILLARD / DEVELOPMENT) → màu tương phản cao.
9. **Màn 15**: "TOUCH TO LOGIN" chữ đen trên nút xanh → chữ trắng.
10. **Popup 16/17/18, nút Delete màn 6/12/13**: chữ canh phải (bản VI "Không", "Xoá toàn bộ" đè icon).
11. **Bản dịch tiếng Việt sai** (chỉ lộ khi panel chạy VI):
    - Số dòng màn 12/13: EN "21" bị dịch VI "11", EN "16"–"30" đều bị dịch "15".
    - Số trang "1/2/3" bị dịch "Thống kê".
    - "%" bị dịch "°C" (màn 2, 31).
    - "Set burner -" bị dịch "Set temp" → sửa thành "Cài đầu đốt -".
    - "Time out" bị dịch "Tự động nạp liệu" → sửa thành "Thời hạn".
    - "Setup (kg)" bị dịch "Hẹn tắt" → sửa thành "Cài đặt (kg)".
    - "% MATCH" bị dịch "LIVE" → sửa thành "% KHỚP".
    - "Prof No." bị dịch "Chương \r\ntrình" (2 dòng, tràn khung) → sửa thành "Hồ sơ số".
    - Nút Charge EN trống mà VI có chữ "Tắt nạp / Bật nạp liệu" đè icon → xoá chữ VI.
12. Ô gas màn 4 (4/51) cỡ chữ VI 20 trong khung cao 19 → 12 như EN.

## Chờ anh quyết

- **W40085 tốc độ trống thực** (tần số biến tần ×100): màn 2/31 nhân 0,0966, màn 3 nhân 0,116 → cùng 50 Hz
  màn 2 hiện **48,3 rpm**, màn 3 hiện **58,0 rpm**. Tỉ số truyền trống máy 30 kg là bao nhiêu?
- Ô trống ở thanh dưới (x=417) màn 2/3/31: có từ bản 0926 — giữ làm chỗ dành sẵn hay đặt nút gì?
- Màn 10/23 thiếu bảng History / Operation Log: phải thêm bằng DIAScreen (chưa có mẫu phần tử trong project).
- Màn 9: nút ⇆ không chữ (9/4, 30/16) đi tới Config — có nên gắn nhãn?
- Màn 19 (Roast profile comparison): 12 ô số cùng đọc W40116 (chưa nối dữ liệu), và màn chưa có đường vào.
