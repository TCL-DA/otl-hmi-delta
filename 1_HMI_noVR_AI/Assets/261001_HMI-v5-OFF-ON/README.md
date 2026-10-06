# Icon v5 — OFF đen / ON đỏ

Ngày 01/10/2026. Giữ nguyên tám hình icon v5 đã được duyệt.

- OFF: đen thuần #000000.
- ON: đỏ #D32F2F.
- Mỗi bộ: 8 SVG và 64 PNG. PNG alpha: 64/96/128/256 px; PNG RGB nền xám #ECEEEF hoặc nền trắng: 96/128 px.
- PREVIEW-OFF-ON.png: xem các cặp cạnh nhau.

## Chuẩn bị DOPSoft / DIAScreen

Import hai PNG cùng cỡ vào Picture Bank. Gán ảnh OFF và ON theo giá trị trạng thái thực của đối tượng; kiểm tra địa chỉ/cấu hình trước khi chọn state 0/1. Chọn PictureStretch=0 khi dùng 1:1. Bản nền xám dùng trên nút #ECEEEF với transparency tắt; bản trắng dùng TransEffect=1, TransColor=#FFFFFF. Không dùng PNG alpha trực tiếp nếu bộ vẽ Delta không trộn alpha.

Cặp OFF/ON có cùng kích thước, vị trí và hình học. Đã kiểm alpha khớp từng cặp, màu phần đặc và ảnh OFF không thay đổi so với v5. Back và Profile cũng có hai màu theo yêu cầu, nhưng là nút điều hướng: không mặc định gán chúng với trạng thái thiết bị chạy/dừng.

Chưa sửa .dpa và chưa thử trên panel thật. Nguồn dựng lại: bộ v5 ở thư mục bên cạnh.
