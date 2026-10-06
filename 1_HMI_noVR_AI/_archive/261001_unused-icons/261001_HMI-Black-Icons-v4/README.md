# Bộ 8 icon HMI xám — 01/10/2026

Dựng vector mới theo chức năng của bản concept: Back, Open profile, Loader, Destoner, Afterburner, Drum + Air, Mixer, Cooling. Công tắc Auto loader là widget, không tính vào tám icon.

## File

- `svg/`: tám bản vector nguồn, viewBox 128×128, màu #000000.
- `png-transparent/`: PNG alpha 64/96/128/256 px, dùng thiết kế và ứng dụng có trộn alpha.
- `png-dopsoft-white-key/`: PNG RGB nền trắng #FFFFFF, 96/128 px. Import vào Picture Bank; đặt TransEffect=1 và TransColor=#FFFFFF. Màu nền phải khớp tuyệt đối.
- `png-dopsoft-grey/`: PNG RGB nền #ECEEEF, 96/128 px. Dùng nền nút cùng màu và tắt transparency để giữ mép khử răng cưa. Đây là lựa chọn ưu tiên cho panel xám của concept.
- `PREVIEW.png`: xem toàn bộ icon.
- `manifest.json`: mục lục kích thước và màu.
- `build_icons.py`: dựng lại bộ file.

## Dùng trong DOPSoft / DIAScreen

Import PNG vào Picture Bank; SVG là nguồn chỉnh sửa, không mặc định phần mềm nhận SVG. Không dùng PNG alpha trực tiếp khi bộ vẽ Delta không trộn alpha. Các icon cùng khung vuông và nét đồng nhất; chọn cỡ vừa vùng ảnh, không kéo vuông thành chữ nhật. Tắt PictureStretch khi muốn vẽ 1:1. Dùng cùng kích thước cho mọi trạng thái của một đối tượng. Không gán trạng thái chạy/dừng chỉ bằng icon; giữ nhãn chức năng cạnh icon.

Chưa import hoặc thử trên panel thật. Chưa đổi project .dpa. Phiên bản v4 màu đen thuần: dựng lại đường hình học sạch từ bộ v2; giữ nhận diện mảng đặc, làm mượt vòng tròn, cân đối chi tiết và khoảng trống. Không còn đường biên răng cưa từ ảnh raster. Bộ v2 được giữ riêng để đối chiếu.
