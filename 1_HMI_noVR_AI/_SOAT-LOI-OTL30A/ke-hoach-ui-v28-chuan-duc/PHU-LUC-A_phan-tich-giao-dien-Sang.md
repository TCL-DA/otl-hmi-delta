# Phụ lục A — Phân tích giao diện tham chiếu "30kg hiện đại" (Sáng)

Nguồn: 49 ảnh trong `F:\Kho-anh\images-giao diện 30kg hiện đại`, đã xem đủ 49/49 ngày 03/10/2026. Số đo lấy từ script `script\ui_measure.py` và `script\ui_measure2.py`. Để chống ánh màu ClearType, độ tương phản đo theo phân vị độ sáng chứ không theo màu.

## A.1 Nguồn gốc và nền tảng

| Bằng chứng | Kết luận |
|---|---|
| `xuat-bao-cao.png`: điều khiển Reports / Report jobs / Job parameters / Global settings, file .xlsx | Đây là Report control của **Siemens WinCC Unified** |
| `quan-ly-cong-thuc.png`, `cau-hinh-popup.png`: "Parameter set / Number / Name–Value–Unit of measurement" + thanh công cụ ghi/đọc PLC | Parameter set control của WinCC Unified |
| `canh-bao.png`: cột trạng thái "Incoming/Outgoing", thanh công cụ bảng cảnh báo | Thuật ngữ cảnh báo WinCC |
| `tao-ho-so.png`: thư mục `C:\Users\Public\Profile` | Chạy trên Windows (WinCC Unified PC Runtime hoặc IPC) |
| 16 ảnh 1280×800; các ảnh 1736×1080 là bản chụp phóng 1,35× | Thiết kế ở 1280×800 |
| `bon-can.png`, `cong-thuc-loi.png`: người vận hành "Nguyễn Hữu Sáng", nút "MP_Nhiệt" | Do Sáng làm, có cả bản đang phát triển |
| Trang nạp/xả/phối trộn silo trùng bố cục và token `phong-cach-hmi-delta.md` (START vòng xanh `#2BB57A`, tiêu đề thẻ có gạch + chấm, nhãn van SFV/GHFV/SDV) | Các trang silo được chuyển từ HMI Delta Silo của chính Sáng sang |
| Ngày trên ảnh 20/08 → 02/10/2026; bản tháng 8 tiếng Anh ("Operating Mode"), bản tháng 9–10 tiếng Việt | Thiết kế tiến hoá theo thời gian — **học theo bản mới nhất (02/10)** |

## A.2 Phong cách icon

Ảnh phóng 4×: `bang-chung\icon_Sang_a.png`, `bang-chung\icon_Sang_b.png`. Đối chiếu v27: `bang-chung\icon_v27.png`.

| Vị trí | Cỡ (px) | Nét đo được | Độ phủ mực | Mô tả |
|---|---|---|---|---|
| Thanh điều hướng dưới (Tổng quan, Máy rang, Hồ sơ, Cảnh báo, Đèn, Thông số) | 18–28 | 1 px | 0,09–0,21 | Nét mảnh, một màu xám. Tab đang chọn đảo màu: icon trắng trên nền `#757A80`. |
| Hàng tab con (Máy rang, Công thức, Cài đặt, Hiệu chỉnh, Hồ sơ máy…) | 28–30 | 2 px | 0,15–0,17 | Nét đều, đầu tròn. Tab chọn có icon sẫm `#2D343D` + nền `#DFE1E5` + gạch chân. |
| Góc phải thẻ mốc rang (phễu, đồng hồ, đường TP, hạt rang, cột tăng) | 22–28 | 2–3 px | 0,13–0,31 | Đặt trong ô vuông bo góc nền `#F3F4F6` |
| Thẻ số liệu (nhiệt độ hạt, nhiệt độ gió, ngọn lửa, gió) | 28 | 2 px | 0,19–0,31 | Ngọn lửa là icon **duy nhất có màu**: xanh lơ → cam/đỏ theo trạng thái đốt |
| Cột quy trình 01–04 (nạp liệu, lồng rang, làm mát, tách đá) | 35–50 | 4 px | 0,26 | Đậm hơn, gần dạng tô đặc — lệch với hệ nét mảnh |
| Header (bánh răng, lịch, người dùng) | 40 | — | 0,45 | Vòng tròn trắng chứa ký hiệu đậm — dạng "huy hiệu" |
| Sơ đồ máy | 20–24 | 1,5–2 px | ~0,19 | Icon thiết bị tự vẽ (cyclone, phễu, tay đảo, xả khay…) cùng nét với icon chung |

Kết luận về icon:

1. **Hai họ trộn có kiểm soát:** icon giao diện chung (gần Lucide: bánh răng, chuông, bóng đèn, thanh trượt, thư mục, lịch, người dùng) và **icon thiết bị tự vẽ cùng nét**. Cách "vẽ đúng bộ phận máy" là điểm mạnh nên giữ.
2. Icon là **nhãn phụ**: nhỏ hơn hoặc bằng chữ, màu xám, đặt góc phải trên thẻ hoặc bên trái chữ trên nút.
3. **Trạng thái không vẽ bằng icon** mà bằng vật chứa (nền tab, viên "● BẬT", đèn chấm). Ngoại lệ có chủ đích: ngọn lửa đổi màu.
4. Điểm yếu: icon điều hướng nét 1 px, quy về 1024×600 chỉ còn ~0,8 px nên **không vẽ được trên panel của mình**. Icon quy trình lại đậm 4 px, lệch hệ.

So với v27: icon v27 cỡ 31–84 px, nét đo 1–8 px lẫn lộn, đen đặc, độ phủ mực 0,20–0,33. Có 3 nguồn trộn: hamburger kiểu Material, lửa kiểu Lucide, icon thiết bị nét 7–8 px, cộng icon `Loop.` có vòng đỏ. Icon to hơn chữ nên thành thứ đập vào mắt đầu tiên.

## A.3 Mười hai nguyên lý giao diện rút ra

| # | Nguyên lý | Thể hiện trong bản Sáng | Chuẩn liên quan |
|---|---|---|---|
| P1 | **Khung 3 tầng cố định** | Header trạng thái (62 px) · thân · thanh điều hướng (54 px) — nhất quán trên mọi màn | ISO 9241-110 đúng kỳ vọng |
| P2 | **Điều hướng 2 cấp** | Thanh dưới 4 mục (Tổng quan / Máy rang / Hồ sơ / Cảnh báo). Hàng tab con ≤ 8 mục: Máy rang có 8 trang con, Cảnh báo có 4 (Cảnh báo, Xuất báo cáo, Bảo trì, Điện năng). | VDI/VDE 3850 |
| P3 | **Tách điều hướng và tác vụ** | Tab bên trái · Đèn / Thông số bên phải · "KẾT THÚC MẺ" viền đỏ ở góc xa nhất · lệnh cơ cấu nằm trong ngăn kéo "Điều khiển thủ công" | ISO 9241-110 chịu lỗi |
| P4 | **Thẻ là đơn vị bố cục** | Tiêu đề trái-trên · icon phải-trên · giá trị lớn ở giữa · phụ chú dưới — mọi thẻ cùng một "ngữ pháp" | ISO 9241-112 nhất quán |
| P5 | **Thứ bậc bằng cỡ chữ, không bằng màu** | Giá trị thực ~56 px · giá trị cài ~28 px đứng sau "/" · nhãn ~15 px | ISO 9241-112 phân biệt |
| P6 | **Màu tối giản** | Xám + một màu trạng thái: xanh lá = đang chạy/đạt · đỏ = lỗi/dừng · cam = đang tiến hành · xanh ngọc = hành động chính trang hồ sơ (lệch hệ) | ISA-101 (đối chiếu) |
| P7 | **Trạng thái kép: chấm màu + chữ** | "● BẬT", "Có lửa", "Đạt", "Đang chạy" | EN 60073 |
| P8 | **Hiển thị tiến trình** | Bước 01–04 dọc (bước chưa tới làm mờ) · stepper 6 bước (✓ / đang làm / chưa) · vòng đếm ngược · thanh % · dải pha rang trên đồ thị | ISO 9241-110 tự mô tả |
| P9 | **Ô nhập có ngữ cảnh** | Khoảng cho phép trong nhãn ("[50 – 250 Pa]") hoặc dưới ô · bước "±5%" · đơn vị trong ô · mục bị khoá làm mờ | ISO 9241-110 chịu lỗi |
| P10 | **Hộp thoại chuẩn** | Tiêu đề là câu hỏi + giải thích · nút phụ trái, nút chính phải · xoá có thẻ tóm tắt đối tượng · cảnh báo có tam giác trong vòng hồng | Chỉ thị Máy §1.2.2 |
| P11 | **Sơ đồ thiết bị** | Hình nét xám · thẻ thông số neo bằng đường đứt · đường ống mã màu theo môi chất (khí nóng đỏ, chân không xanh lơ, liệu xanh lá) | VDI 3699-3 |
| P12 | **Đa ngôn ngữ toàn phần** | VI/EN kể cả header, đổi bằng nút cờ trong menu tài khoản | Chỉ thị Máy §1.7.1 |

## A.4 Số đo

### Màu (WinCC, 1280×800)

| Vai trò | Màu | Ghi chú |
|---|---|---|
| Header | `#60656B` | Chữ trắng 5,88:1 |
| Nền trang | `#F5F6F8` | — |
| Thẻ | `#FFFFFF`, viền `#E1E3E6`–`#E6E7EA` 1 px | — |
| Giếng số | `#EAEDF0` | — |
| Thanh điều hướng | `#D7D9DD` | Tab tắt `#CDD0D5`; tab chọn `#757A80` |
| Nút "KẾT THÚC MẺ" | Nền `#E5CED1`, viền `#F2ABAC`, chữ `#FC4451` | — |
| Nút "DỪNG" tròn | Vòng `#FDE2E7`/`#FBC9D3`, ô vuông đỏ `#F43F5E` | — |
| Chữ | `#5A656B` cho cả nhãn lẫn số lớn (5,99:1) | Phụ `#6E788C` (4,44:1); mờ `#BDC1C5` (1,81:1) |

### Cỡ chữ

Đo theo chiều cao nét chữ số/chữ hoa; quy về 1024×600 theo hệ số ×0,78.

| Phần tử | Sáng (font ~) | Quy về 1024×600 | v27 |
|---|---|---|---|
| Nhiệt độ hạt (PV) | 56 | ~44 | 24 |
| Giá trị cài (SP) | 28 | ~22 | — |
| Thời gian rang | 35 | ~27 | 28 |
| Giá trị điều khiển gió | 42 | ~33 | 28 |
| Số thẻ mốc | 21 | ~16 | 14–18 |
| Nhãn thẻ | 15 | ~12 | 14 |
| Nhãn tab dưới | 14 | ~11 | 14 |
| Trục đồ thị | 15 | ~12 | 13 |

### Lưới (`tong-quan.png`, 1280×800)

- Lề ngoài 8–10 px; khe trong vùng ~10 px; khe giữa các tầng ~18 px.
- Dải mốc: 7 thẻ đều 137 px, khe 10–11 px.
- Chiều dọc: header 62 · dải mốc 94 · đồ thị 371 (46 %) · hàng thẻ dưới 149 · thanh điều hướng 54 (nút cao 44).
- Nút điều hướng 134×44, khe 19 px; nhóm tác vụ phải 145×44.

v27 để so: lề hai bên 16 px, khe 8 px; cột phải rộng 216; nút dưới 91×88, khe 8; đồ thị 768×426 (71 %).

## A.5 Điểm yếu đo được — không nên chép

| Chỗ | Tương phản | Vấn đề |
|---|---|---|
| Dòng trạng thái đỏ trên header ("Tự động, hồ sơ: 1 · Mẻ 1/5") | **1,47:1** | Gần như không đọc được |
| Chữ "KẾT THÚC MẺ" | **2,31:1** | Nút quan trọng nhất lại tương phản thấp nhất |
| Nút xanh ngọc "Dùng làm nền" | 2,26:1 | Lệch hệ màu |
| Chữ trắng trên hàng cảnh báo đỏ `#FF6666` | ~2,6:1 | Cả bảng tô đỏ, không phân mức |
| Bước quy trình mờ (Làm mát, Tách đá) | 1,81:1 | Vẫn chứa số liệu nhưng khó đọc |
| Dòng bị khoá trong cài đặt | 1,82:1 | — |
| Nhãn tab dưới đang tắt | ~3,7:1 | Dưới 4,5:1 |
| Ngày giờ header | ~3,5:1 | — |

Các điểm khác:

- Nút điều hướng cao 44 px ở 1280×800 → quy về chỉ còn ~34 px, **dưới 44**.
- Icon điều hướng nét 1 px → không vẽ được trên 1024×600.
- Đỏ/xanh lá dùng làm cặp phân biệt trạng thái → khó với người mù màu đỏ–lục.
- Hai phong cách song song theo thời gian: tháng 8 nút WARM UP màu xanh dương, tháng 10 xám.

## A.6 Đối chiếu chuẩn Đức với bản của Sáng

| Điểm | Đánh giá |
|---|---|
| Viên "● BẬT" xanh lá cho thiết bị đang chạy | ✅ Đúng EN 60204-1 Bảng 4 |
| Ô lệnh trong ngăn kéo tô đỏ khi đang bật (Trống/gió, Đầu đốt) | ❌ Đỏ = nguy hiểm/khẩn cấp |
| Nút DỪNG/KẾT THÚC MẺ màu đỏ | ✅ Đỏ được phép cho STOP (§10.2.1) — nhưng tương phản 2,31:1 ❌ |
| Bảng cảnh báo không phân mức, tô đỏ cả hàng | ❌ EN 62682 |
| Đèn 3 màu góc phải mỗi trang (đỏ/vàng/xanh) | ⚠ Chỉ bằng màu, không có chữ → EN 60073 |
| Hộp xác nhận dừng / xoá có câu hỏi + hậu quả | ✅ Chỉ thị Máy §1.2.2 |
| Không có nút nào giả dạng dừng khẩn cấp | ✅ |

## A.7 Ánh xạ màn Sáng ↔ màn OTL-30A và điều học được

| Màn Sáng | Màn OTL-30A (v27) | Học gì cho v28 |
|---|---|---|
| Tổng quan (đồ thị + mốc + 4 thẻ điều khiển + cột quy trình + DỪNG) | 2 (MANUAL) + 3 (AUTO) | **Gộp một màn**; PV lớn + SP nhỏ; dải mốc chỉ đọc; header chế độ; khối điều khiển ± có bước |
| Thanh điều hướng dưới | Hàng 10 nút dưới màn 2/3 | Tách điều hướng ↔ dock lệnh máy |
| Sơ đồ máy + ngăn kéo điều khiển thủ công | Không có (lệnh thiết bị ở menu màn 1) | Ngoài phạm vi v28. Delta làm được bằng ảnh + State Graphic nếu sau này cần. |
| Cài đặt (3 nhóm thẻ có icon + khoảng cho phép trong nhãn) | 5 / 24 / 25 | Thêm khoảng cho phép vào nhãn; làm mờ mục không áp dụng |
| Hiệu chỉnh cân | 30 SCALE | Bố cục bảng 4 kênh (nếu có dữ liệu) |
| Hồ sơ (danh sách + chi tiết + mốc chấm màu) | 6 / 12 / 13 / 19 | Danh sách có trạng thái, thẻ thống kê, mốc có chấm màu + chữ |
| Cảnh báo / báo cáo / bảo trì | Bảng cảnh báo trong menu màn 1, nhật ký 10 / 23 | Cảnh báo có mức (AP4b); nhật ký dễ đọc |
| Popup làm nóng (stepper 6 bước + vòng đếm ngược) | 14 Warm up | Stepper + thanh tiến độ (vòng tròn sau T-ARC) |
| Popup xác nhận dừng / xoá / thiếu liệu | 8 / 11 / 16 / 17 / 18 / 20 | Mẫu hộp thoại 3 phần thống nhất |
| Tài khoản + ngôn ngữ (cờ) | 15 Login | Menu tài khoản gọn |
