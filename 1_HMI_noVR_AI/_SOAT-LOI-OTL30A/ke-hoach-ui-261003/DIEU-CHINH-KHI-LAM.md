# Điều chỉnh so với KE-HOACH-CHINH.md khi triển khai (Claude, 03/10/2026)

Kế hoạch gốc giữ nguyên, file này ghi những chỗ bản v27 làm khác và lý do. Kết quả và số đo: `..\v27_THAY-DOI.md`. Script: `..\..\_script\ui_g2.py` (kit `ui_kit.py`, khung `ui_parts.py`, `ui_profile.py`, `ui_main.py`, bộ gác `ui_guard.py`).

## 1. Khác với kế hoạch

| Mục kế hoạch | Kế hoạch | Bản v27 | Lý do |
|---|---|---|---|
| 3.1 màu | PRIMARY xanh | XÁM–ĐỎ–ĐEN: nền `#C9CCD0`, thẻ `#ECEEEF`, viền `#6E7378`, đầu trang đen `#1A1A1A`, nhấn đỏ `#D32F2F` | Chủ máy đã duyệt bảng màu này ở màn 1 (v17) |
| 3.4 công tắc | 112×44 có chữ ON/OFF | Ảnh gạt 64×36: tắt xám, bật đỏ, không chữ | Một bộ ảnh cho mọi màn; nguồn đang lẫn 3 bộ |
| 4.1 khung màn 2/3 | Biểu đồ 744×380, sidebar 232 | Biểu đồ 768×426, sidebar 216 | Giữ biểu đồ lớn hơn. Sidebar 216 vẫn đủ nút ± 44×44 |
| 4.1 mốc rang | Dải riêng cao 64, 3 dòng | Nằm chung thanh trên cao 44, 2 dòng; đơn vị % của DEV ghi vào nhãn | Tiết kiệm 64 px chiều cao cho biểu đồ |
| 4.4 thanh dưới | Icon trên, nhãn dưới | Nhãn trên, icon dưới | Theo ô thiết bị màn 1 đã duyệt |
| 6.1 đầu trang popup 960 | Nền sáng, tiêu đề đen | Thanh đen cao 72, tiêu đề trắng | Theo đầu trang màn 1 |
| 6.2 thẻ cấu hình | Cao 144, y 96/252/408 | Cao 160, y 84/252/420 | Đầu trang cao 72 thay vì 88 |
| 7.1 ngày giờ hồ sơ | 2 dòng trong cột 176 | 1 dòng `dd/mm/yy hh:mm` cỡ 18 | Vừa 1 dòng, dễ đọc hơn |
| 8.2 tiêu đề popup 16 | Cỡ 22 | Cỡ 24 | Cỡ 22 đậm ra nét thường trên runtime |
| 9.1 đơn vị % cột Match | Thêm chữ % | Không thêm | Tiêu đề cột đã là "% MATCH" |
| 9.3 bảng nhật ký | Chữ 18 | Chữ 16, cột chia lại theo tỉ lệ nguồn | Cột ngày giờ không đủ rộng ở cỡ 18 |
| 3.2 chữ trục biểu đồ | ≥ 14 | Giữ 12 | Trục trái do biểu đồ tự vẽ; thang RoR lên 14 thì vạch đè số |

## 2. Khoảng chưa rõ ở G0 đã được trả lời

- **Nút Close màn 20.** Macro ghi `W40032 = 0` rồi mới đóng popup. Firmware gọi `pidFactoryTuneStop()`. Nhãn đổi thành "Stop tuning", nút đỏ.
- **Nút ⇄ màn 9 và màn 30.** Cả hai đều mở màn 5, không phải "trở về". Gắn nhãn "Params / Thông số", icon thanh trượt.
- **Popup 17/18.** Macro chỉ đóng popup và ghi `$10 = 0`. Đây là thông báo "đã chuyển", đổi icon cảnh báo thành icon thông tin.
- **Khả năng bảng 9.2 / 9.5.** Bề rộng cột và cỡ chữ đổi được (`ColumnWidthN`, `TimeFieldWidth`, `DateFieldWidth`, `FontSize` của 9.2; `ColWidthN` và `FontSize0/1` trong State của 9.5). Chiều cao hàng tự theo cỡ chữ.

## 3. Còn mở

- VI trên runtime chưa nhìn được (mô phỏng luôn mở EN). Bản VI mới qua lint điểm ảnh.
- Nhãn kỹ thuật chưa có nghĩa chốt: `Loop.`, `W ThresHigh/Medium/Low`, `DifHigh/Medium/Low`, `Vacuum traction`, `MinPT`, `MaxPT`. Giữ nguyên.
- Thử chạm tự động mới phủ màn 2. Ma trận trạng thái 12.3 và kiểm biên số 12.4 của kế hoạch chưa chạy đủ.
- Đèn `Twinkles=1` nhấp nháy đỏ ↔ xanh lơ là hành vi nguồn, giữ nguyên, chờ chủ máy quyết.

## 4. Luật đo được khi làm (đã đưa vào công cụ)

- Màu viền hình 10.2 là `FontColor` của State, không phải `BorderColor`.
- Khoá ảnh của State phải nằm trước `PictureAlign`. Nối vào cuối khối thì DIAScreen báo thiếu kho ảnh `PicBank01` và sập ngẫu nhiên khi đóng. `ui_guard.py` và `dpa_writer.ensure_pic_keys` đã chặn.
- Khoá màu có số đuôi (`FgFillStopColor0`) phải ghi số COLORREF, không ghi `#RRGGBB`.
- Chữ đậm chỉ ra đậm ở cỡ 16/18/24/28/32. Cỡ 22 và chữ có `UseBMPText=1` ra nét thường. Số chạy runtime cỡ 18 đậm ra font khác.
- Dấu khoá liên động vẽ ở giữa nút, đè lên chữ căn giữa.
- Chữ dài hơn khung tự xuống dòng tại dấu cách.
- Vùng vẽ biểu đồ 9.1: lề trên 15 px, lề dưới 28 px, thêm 19 px khi `ShowDTBar=1`. Lề không đổi theo kích thước phần tử.
