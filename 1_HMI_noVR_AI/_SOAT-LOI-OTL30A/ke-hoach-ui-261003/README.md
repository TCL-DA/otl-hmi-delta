# Hồ sơ kế hoạch sửa UI HMI OTL-30A — 03/10/2026

Trạng thái: kế hoạch đề xuất, chưa sửa DPA, chưa compile lại, chưa nạp panel.

## Mục lục

| Tệp | Nội dung |
|---|---|
| [KE-HOACH-CHINH.md](KE-HOACH-CHINH.md) | Mục0: target sản phẩm, tiêu chí đo được và trải nghiệm; tiếp theo là đặc tả22 màn, màu/font/icon, tọa độ, vùng chạm, nhãn, trình tự triển khai và nghiệm thu |
| [v26_toa-do-va-trang-thai.csv](v26_toa-do-va-trang-thai.csv) | Tọa độ nguồn,1222 phần tử/1329 dòng kiểm kê trạng thái, font EN/VI, địa chỉ và khóa |
| [v26_kiem-ke-phan-tu.json](v26_kiem-ke-phan-tu.json) | Dữ liệu nguồn chi tiết để đối chiếu; không thay baseline macro/payload đầy đủ phải lập ở G0 |
| [ui_hinh-hoc-de-xuat.json](ui_hinh-hoc-de-xuat.json) | 267 hộp nhóm/component đề xuất phủ22 SID, tọa độ cục bộ và kích thước popup đích |

## Kiểm tra đã thực hiện khi lập kế hoạch

- Parser đọc đủ22 màn và1222 phần tử; bảng CSV có1329 dòng dữ liệu.
- Hash SHA-256 nguồn vẫn là `7351ef51786ad0292dbd87e8cfabab3ff9b80ad801e1df4b9d681d608a703201`.
- 267 hộp đề xuất trong JSON: không vượt kích thước nội dung đích; các hộp đánh dấu thao tác đều có cạnh nhỏ nhất≥44px; không chồng nhau trong nhóm thao tác đã liệt kê cùng SID.
- Văn bản kế hoạch và JSON được đọc lại bằng UTF-8; CSV dùng UTF-8 BOM.
- Reviewer Astra đã soát ràng buộc logic và phát hiện thiếu Refresh, vùng chạm thanh dưới, lề timer và khung popup; bản kế hoạch đã được sửa các điểm đó.

## Giới hạn cần giữ rõ

267 hộp là **hình học nhóm/component**, không phải manifest ánh xạ1222 phần tử nguồn sang đích. Manifest này là đầu ra bắt buộc ở G0. Kiểm hộp không xác nhận glyph Delta, mọi State, viền native popup, bảng Delta, RTU hay khóa liên động thực. Các thông số đề xuất chưa được triển khai hoặc đo lại trong HMIApp.

Các nhãn chưa rõ ý nghĩa/đơn vị, khả năng hiển thị VI runtime và giới hạn bảng phải được giải quyết trước khi sửa nhóm liên quan. Không dùng vị trí số tròn hay lint0 lỗi làm bằng chứng pixel-perfect.
