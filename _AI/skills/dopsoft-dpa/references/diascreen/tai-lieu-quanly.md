# Tài liệu DIAScreen và DOPSoft trong kho Quanly

Cập nhật 01/10/2026. Phiên bản phần mềm cài trên máy: **1.8.1.19**, kiểm bằng FileVersion của DIAScreen.exe.

## Nguồn và ranh giới phiên bản

- Mục lục chính: `F:/Project/112_Quanly/Manuals/Delta/Delta_DIAScreen__INDEX.md`.
- Nguồn tải, SHA-256 và nguồn cục bộ: `F:/Project/112_Quanly/Manuals/Delta/Delta_DIAScreen__sources-20261001.json`.
- Toàn văn có thể tìm kiếm: `F:/Project/112_Quanly/Manuals/_md/Delta/`.
- Download Center: https://diastudio.deltaww.com/home/downloads?sec=download#document ; Release Notes: https://diastudio.deltaww.com/home/ReleaseNotes#revision . Cả hai yêu cầu đăng nhập khi kiểm ngày 01/10/2026.
- Chưa lấy được manual/Release Notes riêng V1.8.x, toàn bộ ngôn ngữ và DOP-300 IIoT operation manual. Không tuyên bố bộ này đầy đủ mọi tài liệu Delta.
- Manual V1.6.1 có ba bản khác nội dung: 734/767 trang tải Delta, 815 trang chép F:/HMI. Tên URL không đủ để xác định phiên bản/nội dung. Ngày trong tên là 20250929 nhưng Revision History ghi 10/03/2025; giữ cả hai dữ kiện.
- Bảng tra cũ được nhập từ nguồn tự nhận V1.6.1 767 trang. Dùng bản 767 trang để đối chiếu trước; bản 815 trang có Basic Shape/Drawing riêng. Không đổi số trang giữa các bản.
- Bản Lua 2021 và DOPSoft 2021 là tài liệu nền; xác minh lệnh/cú pháp trên đúng DIAScreen và model HMI trước khi triển khai.

## Tài liệu đã có

| Nguồn | Trang PDF | File trong Manuals/Delta |
|---|---:|---|
| Manual DIAScreen V1.6.1, biến thể tên có dấu gạch nối | 734 | `Delta_DIAScreen-V1.6.1__software-user-manual-ENG-20250929.pdf` |
| Manual DIAScreen V1.6.1, biến thể tên có dấu gạch dưới | 767 | `Delta_DIAScreen-V1.6.1__software-user-manual-ENG-20250929-variant.pdf` |
| Cài đặt và quản lý phiên bản qua DIAInstaller | 29 | `Delta_DIAInstaller-V2.2.0__download-installation-manual-ENG-20240201.pdf` |
| Tập lệnh Lua HMI; bản có sẵn, tải trực tiếp hiện trả HTML | 175 | `Delta_HMI-LUA__instruction-manual-EN-20211208.pdf` |
| DOPSoft: đối chiếu dự án cũ và macro; bản có sẵn, tải trực tiếp hiện trả HTML | 2093 | `Delta_DOPSoft__user-manual-EN-20211230.pdf` |
| Tổng quan bộ DIAStudio | 16 | `Delta_DIAStudio__catalogue-EN-20210413.pdf` |
| How to use the DIAScreen Sample project example | 17 | `Delta_DIAStudio__how-to-use-the-diascreen-sample-project-example-EN.pdf` |
| AX-8 series OPC UA TAG and DOP100 TAG synchronization application | 45 | `Delta_DIAStudio__ax-8-series-opc-ua-tag-and-dop100-tag-synchronization-application-EN.pdf` |
| Tag Synchronization Application between AX Series and DOP-100 | 19 | `Delta_DIAStudio__tag-synchronization-application-between-ax-series-and-dop-100-EN.pdf` |
| CodeMeter Startup Failure Troubleshooting | 18 | `Delta_DIAStudio__codemeter-startup-failure-troubleshooting-EN.pdf` |
| Software Installation Troubleshooting | 9 | `Delta_DIAStudio__software-installation-troubleshooting-EN.pdf` |
| Manual DIAScreen V1.6.1 bản cục bộ 815 trang; có Basic Shape và Drawing; nguồn URL gốc chưa xác minh | 815 | `Delta_DIAScreen-V1.6.1__software-user-manual-ENG-815-pages-local.pdf` |

## Cách tra cứu đầy đủ

1. Chọn nhóm trong [00-bang-tra.md](00-bang-tra.md) để đọc hướng dẫn ngắn và kinh nghiệm đã kiểm.
2. Dùng `rg -n -i "<từ khóa tiếng Anh>" "F:/Project/112_Quanly/Manuals/_md/Delta"`; mở đoạn xung quanh kết quả, không đọc tất cả manual cùng lúc.
3. Mục lục bookmark theo số trang vật lý PDF: `_md/Delta/DIAScreen__PDF-PAGE-INDEX.md`. Số trang vật lý PDF khác số trang in trong sách.
4. Nếu anydoc bỏ qua trang cần OCR, dùng bản nguồn PDF; danh sách trạng thái nằm trong `_md/Delta/INDEX.md`.
5. Khi trả lời nêu phiên bản nguồn và trang PDF; với hình/bảng/kích thước cần mở PDF nguồn, không suy đoán từ Markdown.
6. Khi cập nhật nguồn mới, tải bản riêng, kiểm PDF mở được và SHA-256, cập nhật manifest/mục lục rồi chạy `python "F:/Project/100_OTL_06ALS - CMS - Cacao/tools/doc2md.py" "F:/Project/112_Quanly/Manuals/Delta" -o "F:/Project/112_Quanly/Manuals/_md/Delta"`. Giữ nguồn cũ và kinh nghiệm đã kiểm.

## Chọn nguồn theo công việc

| Công việc | Nguồn ưu tiên / từ khóa |
|---|---|
| Cài đặt, cập nhật | DIAInstaller V2.2.0; Software Manual, View Release Notes, Software Installation Troubleshooting |
| Màn hình, font, ảnh, tag | Manual V1.6.1 767 trang; Screen, Picture Bank, Text Bank, Font Management, All Tags |
| Shape/Drawing | Manual V1.6.1 815 trang cục bộ; Basic Shape, Drawing; nguồn cục bộ chưa có URL xác minh |
| Giao tiếp/Modbus | Manual V1.6.1; Device Communication, MODBUS TCP/COM Mapping Table, Communication Error Codes |
| Alarm/history/recipe | Manual V1.6.1; Alarm, History Buffer, Recipe, Operation Log Setup |
| Bảo mật | Manual V1.6.1; Security Setting, Account; FAQ Delta system-menu-permission |
| Macro | DOPSoft manual 20211230, chương Macro; đối chiếu macro.md và dữ liệu .dpa thực tế |
| Lua | Lua Instruction Manual 20211208; tìm chính xác tên API và kiểu trả về |
| AX/DOP-100 tag | Hai FAQ Tag Synchronization; phân biệt OPC UA và loại PLC/HMI được ví dụ hỗ trợ |
| Cloud/MQTT/OPC UA | Manual V1.6.1; DIACloud, MQTT Settings, OPC UA; phụ thuộc model |

## Trang Delta được lưu

`F:/Project/112_Quanly/Manuals/Delta/_DIAScreen_web/` có HTML và văn bản của FAQ, giới thiệu DIAScreen, hướng dẫn video và quyền vào system menu. Video chỉ có liên kết, chưa tải media. Nội dung trang web và trích xuất manual giữ nguyên ngôn ngữ nguồn; ghi chú của skill dùng tiếng Việt.

## Lua khi anydoc từ chối

Toàn bộ lớp chữ có sẵn của 175 trang được trích bằng PyMuPDF tại F:/Project/112_Quanly/Manuals/Delta/_text/Delta_HMI-LUA__instruction-manual-EN-20211208.md, có số trang PDF. anydoc báo trang 4, 5, 17 cần OCR; hình và chữ trong hình phải đọc PDF. Tìm API Lua ở file này, không coi việc anydoc bỏ qua cả file là không có dữ liệu tra cứu.
