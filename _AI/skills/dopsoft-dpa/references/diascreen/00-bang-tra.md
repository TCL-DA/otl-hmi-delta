# DIAScreen 1.6.1 - tra theo doi tuong (bang tra)

> Nhap tu repo **SangTDH-HT/DIA_MCP_Sever** (`skills/diascreen`), 30/09/2026.
> Nguon goc: so tay DIAScreen V1.6.1 ENG 767 trang, viet lai gon bang tieng Viet.
> Nhan **Sach / Da kiem / Chua kiem** giu nguyen theo ban goc - "Chua kiem" thi
> thu tren emulator truoc khi dung that.


Nguồn hiện có: `F:/Project/112_Quanly/Manuals/Delta/Delta_DIAScreen-V1.6.1__software-user-manual-ENG-20250929-variant.pdf`
(767 trang, tải từ Delta ngày 01/10/2026). Đường dẫn C:/OTL trong bản nhập không tồn tại trên máy này.
Bộ tài liệu toàn văn, các biến thể manual và giới hạn áp dụng cho DIAScreen 1.8: [tai-lieu-quanly.md](tai-lieu-quanly.md). Mỗi file trong thư mục này = phần sách về một nhóm đối tượng, viết lại gọn bằng
tiếng Việt, **cộng** phần "Thực tế" - khoá `.dpa` tương ứng và những gì đã kiểm trên dự án
thật / emulator.

## Cách dùng (đi song song với thực tế)

1. Làm đối tượng nào → mở đúng file trong bảng dưới **trước khi** chọn phần tử / đặt thuộc tính.
2. Mỗi mục có nhãn:
   - **Sách** - Delta nói vậy, chưa chắc bản `.dpa`/panel làm đúng y vậy.
   - **Đã kiểm** (kèm ngày) - đã chạy trên file thật / DIAScreen tự lưu / emulator.
   - **Chưa kiểm** - định dùng thì thử trên emulator (DOP-110WS Emulator) trước, rồi ghi lại vào chính file này.
3. Sách và thực tế lệch nhau → **tin thực tế**, sửa file tham khảo: ghi rõ sách nói gì, thực tế ra sao, ngày.
4. Thử xong một mục "Chưa kiểm" → đổi nhãn thành "Đã kiểm dd/mm" trong file đó (skill này là tài liệu sống).
5. Phong cách (màu, lưới, thẻ, nút mặt ảnh) → file `../phong-cach-hmi-delta.md`. Định dạng file và cách ghi → `../kien-thuc-dpa-dia.md` va `../cau-truc-dpa.md`.

## Bảng tra

| Đang làm | Mở |
|---|---|
| Screen thường / base screen / sub-screen (popup) / keypad screen / xác nhận / đăng nhập / tài khoản / template / in | `screens.md` |
| Thuộc tính chung mọi phần tử: đọc/ghi, offset, style, chữ, ảnh, interlock, **ẩn theo bit**, xác nhận, bảo mật, macro trước/sau, toạ độ động | `element-common.md` |
| Nút: Set ON/OFF, Momentary, Maintained, Checkbox, Multistate, Set Value/Constant, Tăng/Giảm, Goto Screen, **Multiple Actions**, nút hệ thống | `buttons.md` |
| Ô số, ô chữ, ngày/giờ/thứ, Message Display, Moving Sign, QR, Barcode; Gain/Offset, đổi đơn vị | `display.md` |
| Numeric/Character Entry, Barcode, Multi-language Input, Multi-line Text; giới hạn, trigger, chế độ nhập | `input.md` |
| Multistate/Range/Simple Indicator; State Graphic, Animated Graphic, GIF, Real-time Image | `indicator-graphic.md` |
| ComboBox, Drop-down, ListBox, **GridBox**, PDF/Text Viewer, File Browser, Picture Viewer, Text List, FTP list | `lists.md` |
| Meter, Bar, Pipe, **Flow Block**, Pie, Trend Graph, X-Y Chart/Distribution, Curve Input | `gauges-charts.md` |
| Keypad element, bàn phím chung, bàn phím tự làm | `keypad.md` |
| Alarm: cài đặt, địa chỉ liên tục/rời, tin nhắn động %d/%f/%s, màn hình alarm, bảng/moving sign, gửi mail/LINE | `alarm.md` |
| History Buffer, Historical Trend/Data/Event/Overview/Circular, xuất CSV | `history.md` |
| Recipe 16/32-bit, **Enhanced Recipe (tên công thức Unicode)**, RCP/ENRCP…, Recipe Viewer | `recipe.md` |
| Tài khoản/cấp bảo mật 0–10, mật khẩu cao nhất, đăng nhập bằng tham số nội bộ, Operation Log | `security-oplog.md` |
| Configuration: macro chu kỳ, lưu khi mất điện, screensaver, **Control/Status Block** (PLC chuyển màn hình…), RTC, mặc định, boot, mạng/VNC/FTP/SMTP, đa ngôn ngữ, electronic record | `configuration.md` |
| Địa chỉ: `$`, `$M` (giữ khi mất điện), `*$` gián tiếp, EM, **tham số nội bộ** (tài khoản, USB, mạng, giờ, VNC…), địa chỉ PLC, Tag/UDT | `addresses.md` |
| COM/Ethernet, tham số chung, **mã lỗi truyền thông** (cả S7), Modbus slave mapping, EIP | `communication.md` |
| Biên dịch, mô phỏng online/offline, Monitor IO, tải/xuất file màn hình, firmware, kho ảnh/chữ/phông, đa ngôn ngữ, Duplicate, Scheduler, Address Conversion, Change Model, Environment, trả góp, in, OPC UA/MQTT/Cloud | `project-tools.md` |
| **Macro**: loại (On/Off, Before/After, Screen Open/Close/Cycle, Submacro, Initial, Background, Clock), toàn bộ lệnh, mã lỗi, opcode `.dpa` | `macro.md` |
| Menu hệ thống trên panel, HMI Doctor | `system-menu.md` |
| Khoá `.dpa` thật theo từng loại (mã 1.1…19.10) | `dpa-khoa-theo-loai.md` |

## Mười điều hay cần nhất (tóm tắt, chi tiết trong file)

1. `$` mất khi tắt nguồn; **`$M0..$M4999` giữ** khi mất điện → tên bồn / tên công thức HMI tự giữ thì để ở `$M`. (addresses)
2. Mọi phần tử có **Invisible Address + Invisible State** (ẩn/hiện theo bit) và nhiều loại có **Interlock** (khoá thao tác, hiện biển cấm). (element-common)
3. **Read/Write Offset Address**: địa chỉ thật = địa chỉ + giá trị ô offset × cỡ kiểu dữ liệu → hiện phần tử thứ n của mảng mà không cần PLC chép. Chưa kiểm với Character Display. (element-common)
4. **Multiple Actions** button: tới 32 thao tác cho nhấn / nhả / nhấn giữ (Set, Constant, Goto, Delay…); macro của nút bị bỏ qua. (buttons)
5. Goto Screen lấy số màn hình **từ địa chỉ** được; PLC đổi màn hình qua **Control Block – Screen No.**; Status Block trả màn hình đang mở. (buttons, configuration)
6. ComboBox chỉ lấy mục gõ sẵn (mỗi state một chữ); danh sách chữ lấy từ địa chỉ → **GridBox** cột String hoặc popup tự dựng. (lists)
7. **Enhanced Recipe** có tên nhóm Unicode (`ENRCPGNAME`), đổi được trên HMI qua Multi-language Input. (recipe)
8. Ô nhập có Min/Max theo kiểu dữ liệu; Word signed −32768..32767; "số lẻ" chỉ là định dạng trừ khi Floating (Double Word). (input)
9. Macro trước/sau chạy khi **người bấm**; nút bị PLC/ macro khác đổi trạng thái thì macro không chạy. Tập lệnh macro **không có trong sách này** (tài liệu macro riêng của Delta). (element-common)
10. Mã lỗi truyền thông 0x03 NoResponse, 0x06/0x07 sai lệnh/địa chỉ, 0x20 LinkBroken, 0x24 >16 kết nối; khi ghi thì OR 0x40. (communication)
