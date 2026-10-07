# Đề xuất: bộ đếm cho báo cáo bảo trì định kỳ (OTL-30A)

Soạn 08/10/2026 (đêm) — **chờ chủ máy duyệt, chưa làm gì trên HMI / firmware.**

## Vì sao chưa xuất được báo cáo bảo trì

Mẫu `138_HMI\1.File_Mau\File_Mau_Xuat_Bao_Cao_Maintenance.xlsx` cần, cho từng hạng mục: **chế độ** (theo giờ chạy hay theo số mẻ),
**tần suất**, **đã dùng**, **còn lại**, **trạng thái**, **lần bảo trì gần nhất**. Máy OTL-30A hiện **không đếm** giờ chạy động cơ,
không đếm số mẻ bền qua mất điện, và không có nút "đã bảo trì". Web 6081 chỉ thấy máy khi máy tính bật, nên đếm ở web sẽ hụt.

## Đề xuất (3 phần, nhỏ)

1. **Lua trên HMI đếm** (đã có máy Lua chạy ghi mẻ vào thẻ nhớ — thêm vào cùng vòng lặp, mỗi 10 s một lần):
   - Giờ chạy (đơn vị 0,1 h) của: trống, quạt gió, làm mát, tay đảo, hút liệu, đầu đốt (đèn lửa `$600`).
   - Số mẻ (tăng khi mã mốc Drop = 5).
   - Lưu bền: vùng EM0 trên USB (cùng chỗ Lua đang ghi) **và** bản sao trong bộ nhớ giữ khi mất điện của HMI nếu panel có — cần đo trên panel thật.
2. **Màn "Bảo trì" trên HMI** (màn phụ trong mục Cài đặt): bảng 15 hạng mục như file mẫu; mỗi dòng có nút **"Đã làm"** (giữ 1 giây,
   theo quy ước xác nhận đang dùng) để ghi ngày giờ + đặt lại bộ đếm; ô ⚠ khi còn < 10 %.
3. **Web 6081** đọc bộ đếm qua cổng 502 (`$7xx`), xuất đúng file mẫu Maintenance (cùng cách đã làm cho 5 báo cáo kia).

## Hạng mục lấy từ file mẫu + chế độ đề nghị (chủ máy sửa số)

| TT | Hạng mục | Chế độ đề nghị | Tần suất đề nghị |
|---|---|---|---|
| 1 | Động cơ trống | giờ chạy | ? h |
| 2 | Động cơ gió | giờ chạy | ? h |
| 3 | Động cơ hút liệu | giờ chạy | ? h |
| 4 | Động cơ làm mát | giờ chạy | ? h |
| 5 | Động cơ tay đảo | giờ chạy | ? h |
| 6 | Vệ sinh bồn lắng bụi khí nóng | số mẻ | ? mẻ |
| 7 | Bơm mỡ bò cửa trống | giờ chạy trống | ? h |
| 8 | Vệ sinh buồng đốt | giờ đầu đốt | ? h |
| 9 | Vệ sinh khay làm mát | số mẻ | ? mẻ |
| 10 | Làm sạch vỏ trấu khay trống rang | số mẻ | ? mẻ |
| 11 | Bơm mỡ bò trục trống rang | giờ chạy trống | ? h |
| 12 | Vệ sinh ống khói khí thải | số mẻ | ? mẻ |
| 13 | Vệ sinh đường ống hút liệu | giờ hút liệu | ? h |
| 14 | Vệ sinh bồn lắng bụi silo | số mẻ | ? mẻ |
| 15 | Vệ sinh phễu chứa liệu silo | số mẻ | ? mẻ |

Tần suất để "?" vì em không có số của hãng cho từng hạng mục — **không tự đặt**. Mục 14–15 (silo) chỉ có ở máy kèm silo.

## Cần chủ máy quyết

1. Đồng ý làm theo 3 phần trên không (Lua đếm + màn Bảo trì + web xuất mẫu)?
2. Điền tần suất từng hạng mục (hoặc chỉ chỗ lấy số: manual máy, kinh nghiệm xưởng).
3. Tín hiệu "đang chạy" của từng động cơ: dùng trạng thái nút trên HMI (W40003…W40006) hay đọc tần số biến tần — biến tần chính xác hơn nhưng cần firmware gửi thêm.
