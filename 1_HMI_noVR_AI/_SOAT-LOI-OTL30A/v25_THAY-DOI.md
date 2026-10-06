# OTL-30A-AI-1002-v25 — làm nốt 4 việc chờ quyết (03/10/2026)

Gốc: `OTL-30A-AI-1002-v24.dpa` (không đụng). Sinh lại: `_script/make_v25.py` (142 thao tác).
Kiểm:
- DIAScreen 1.8 biên dịch.
- `dpa_exact_lint` EN + VI: **0 lỗi**. Chỉ còn X6 vùng bấm nhỏ để tham khảo, và 9 cặp chữ ẩn/hiện loại trừ nhau.
- Chạy HMIApp thật với giá trị thật.

**CHƯA nạp panel.**

## 1. Tốc độ trống thực = 49 rpm ở 50 Hz
W40085 (tần số biến tần ×100, firmware đọc từ biến tần, 5000 = 50 Hz) dùng GainValue **0,098** ở mọi màn
(2, 3, 31). Trước đây màn 2 ×0,0966 (48,3 rpm), màn 3 ×0,116 (58,0 rpm).
Đo runtime: W40085 = 5000 → hiện **49.0 Rpm**.

## 2. Ô trống thanh dưới → nút AFTERBURNER (lọc khói)
- Màn 2, 3 (AUTO) và 31: icon đen = tắt, đỏ = bật, cùng bộ icon với thanh dưới.
- Ghi/đọc W40012 (màn 31: W41012). Firmware tự bật Afterburner khi BT ≥ cài đặt và tự tắt theo hẹn giờ, rồi ghi trạng thái về W40012, nên nút vừa là nút bấm vừa là đèn báo. Firmware cũng tôn trọng lệnh tắt tay (`abUserOff`).
- Trước đây nút này chỉ có trong popup Setup.
- Đo runtime: bấm đổi W40012 0→1→0, icon đổi đen↔đỏ. Nhật ký thao tác ghi "Afterburner button".

## 3. Màn 10 "History" và màn 23 "Operation logging" có bảng thật
- **Màn 10:** bảng dữ liệu lịch sử (Delta 9.2), đọc bộ đệm lịch sử 1. Bộ đệm này lấy mẫu W40060…69 khi B1=1 (đang rang) và lưu không mất khi tắt máy.
  - Các cột: Giờ · Ngày · BT · ET · RoR BT · RoR ET · Gas % · Gió % · Trống % · Phút · Giây.
  - Mẫu lấy từ ví dụ chính hãng Delta "History function.dpa".
  - Đo runtime: ghi mẫu → bảng hiện BT 185,0 / ET 240,0 / RoR **-3,50** (có dấu đúng) / phút:giây 05:10.
- **Màn 23:** bảng nhật ký thao tác (Delta 9.5).
  - Các cột: Ngày giờ · Màn · Mô tả · Thao tác · Giá trị cũ · Giá trị mới.
  - Mẫu lấy từ project CMS_06 của công ty. Project đã bật ghi nhật ký sẵn (`[LOG] LogEnable=1`).
  - Đo runtime: "PROGRAM MANUAL · Afterburner button · Set Val · 0 → 1".

## 4. Màn 19 "So sánh hồ sơ rang" — dữ liệu thật + đường vào
- Dàn lại bảng: PHA · MỤC TIÊU · THỰC TẾ · % KHỚP; 4 hàng Sấy / Maillard / Phát triển / Tổng.
- Macro chu kỳ của màn 19 (500 ms) tính thời lượng từng pha (mm:ss):
  - Hồ sơ đang chọn: W40108…118.
  - Mẻ đang rang: W40068…81.
  - % khớp = thực tế / mục tiêu × 100, có chặn tràn số 16 bit.
  - Dùng vùng nhớ nội bộ $3000…$3033 (trước chưa dùng).
- Nút **"Compare roast / So sánh mẻ rang"** ở khung Thống kê màn 6/12/13 (dưới nút chuyển trang) mở popup này.
- Bỏ 12 ô số cũ cùng đọc W40116 (nhiệt DROP), vốn là chỗ giữ chỗ chưa nối.
- Đo runtime:
  - Hồ sơ: DE 4:30 / FCs 7:45 / DEV 1:45 / DROP 9:30.
  - Mẻ: DE 4:40 / FCs 7:50 / DEV 1:30 / 9:20.
  - Bảng hiện 04:30–04:40 **103 %** · 03:15–03:10 **97 %** · 01:45–01:30 **85 %** · 09:30–09:20 **98 %**, đúng như tính tay.
- Lưu ý: cột MỤC TIÊU = 00:00 khi chưa gạt chọn hồ sơ. Đó là logic sẵn có của project: macro nền xoá thống kê (W40103…) khi W40016 = 0.
