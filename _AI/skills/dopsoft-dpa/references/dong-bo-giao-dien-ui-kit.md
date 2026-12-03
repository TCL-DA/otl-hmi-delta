# Đồng bộ giao diện cả project bằng bộ thành phần (UI kit) — OTL-30A v27, 03/10/2026

Dùng khi phải đổi phong cách / cỡ chữ / vùng chạm của NHIỀU màn mà không được đổi chức năng. Mẫu chạy được:
`F:\Project\113_HMI\1_HMI_noVR_AI\_script\` — `ui_kit.py` (token + thao tác), `ui_parts.py` (khung, thẻ, giếng, nút),
`ui_profile.py` / `ui_main.py` (từng họ màn), `ui_g2.py` (chạy theo đợt), `ui_guard.py` (bộ gác), `ui_shots.py`
(biên dịch + lint + chụp), `ui_smoke.py` (chạm thử). Kết quả mẫu: 22 màn, 3.600 thao tác, dựng 40 giây.

## Quy trình

1. **Bộ gác trước, sửa sau.** `ui_guard.py <nguồn> <bản sửa>` chụp "vân tay chức năng" của mọi phần tử (địa chỉ,
   macro, khoá, cấp, giới hạn, định dạng số, đích chuyển màn, số State + Value) và so. Được đổi: hình học, font, màu,
   chữ, ảnh. Phần tử thêm chỉ được là trang trí. Phần tử xoá phải nằm trong danh sách cho phép.
2. **Một nguồn token, một hàm cho mỗi thành phần.** Màu, cỡ chữ, thẻ, giếng ô nhập, nút, công tắc đều là hàm. Không
   chép số màu hay cỡ chữ vào từng màn.
3. **Dựng lại từ file nguồn mỗi lần** (không sửa chồng lên bản đã sửa). Chạy theo đợt để có điểm dừng.
4. **Màn dày phần tử thì nhận vai trò theo toạ độ nguồn**, không chép tay chỉ số (3 màn hồ sơ khác chỉ số nhưng cùng
   lưới). Hàm phải dừng nếu còn phần tử chưa xếp.
5. Mỗi đợt: guard 0 vi phạm → biên dịch (`emu\dia_compile_check.py` báo cả việc DIAScreen sập khi đóng) →
   `dpa_exact_lint` lang 0 và 1 → chụp runtime → xem ảnh. Cuối cùng chạm thử nút ở toạ độ mới và đọc lại địa chỉ.

## Tốc độ

Mỗi `W.OPS[...]` quét lại cả file (~83 ms). Màn 217 phần tử mất hơn 1 phút. `Kit` giữ **phiên sửa trong bộ nhớ**:
nạp phần tử của màn một lần, `set_prop` / `set_state` / `set_text` / `el_set_picture` sửa tại chỗ, ghép lại một lần khi
chuyển màn (`flush`). Thao tác khác (chép, xoá, thêm ảnh, xếp lớp) tự `flush` trước. Kết quả: hơn 3 phút còn 36 giây.

## Luật đo được (đã chặn trong công cụ)

| Việc | Luật | Nếu sai |
|---|---|---|
| Khoá ảnh của State | 7 khoá `PictureCoordX/Y, PictureWidth/Height, PictureOffset, PIB Name, Picture Name` phải nằm TRƯỚC `PictureAlign`. Dùng `dpa_writer.ensure_pic_keys` (đã gắn vào `dpa_el_set_picture`) | Nối cuối khối: DIAScreen báo "Picture Banks have not been installed: PicBank01" lúc đóng và sập ngẫu nhiên 0xC0000005 |
| Bỏ ảnh | Chỉ làm rỗng khoá ảnh ĐÃ có; không thêm khoá mới | Như trên |
| Màu có số đuôi | `FgFillStopColor0/1`… cũng phải là COLORREF. `setk` đã nhận `...Color\d*` | File chứa `#D32F2F` dạng chuỗi |
| Viền hình 10.2 | Nét viền vẽ bằng `FontColor` của State, không phải `BorderColor` | Viền giữ màu chữ cũ |
| Tô phẳng | `FgFillType=1`. Nhiều phần tử nguồn để 6 (chuyển sắc) | Mặt nút loang màu |
| Chữ đậm | Đậm thật ở cỡ 16/18/24/28/32. Cỡ 22 ra nét thường. `UseBMPText=1` trên chữ chép làm mất đậm. Số chạy runtime cỡ 18 đậm ra font khác | Tiêu đề mảnh, số lệch font |
| `set_text` nhiều State | Không truyền `state` thì MỌI State nhận cùng chữ. Đèn Invalid/Valid phải truyền `state=k` | Mất chữ của State còn lại |
| Chữ dài hơn khung | Delta tự xuống dòng tại dấu cách; lint báo X1 tràn dọc | Nhãn 1 dòng thành 2 dòng, lệch khung |
| Dấu khoá liên động | Vẽ ở GIỮA nút, đè chữ căn giữa. Nút có khoá: thụt nút trong giếng, chữ căn trái | Biển cấm đè lên chữ |
| Đèn `Twinkles=1` | Nhấp nháy bằng ĐẢO MÀU phần không trong suốt. Phải đặt `TransEffect=1` + `TransColor` = nền, nếu không cả khung ảnh đảo thành ô đen. Ảnh chụp 1 khung có thể trúng pha đảo: chụp nhiều khung trước khi kết luận lỗi màu | Kết luận sai là "màu bị đảo" |
| Biểu đồ 9.1 | Vùng vẽ cách khung: trên 15 px, dưới 28 px (+19 px khi `ShowDTBar=1`), không đổi theo kích thước. Thang rời 10.7 phải phủ đúng vùng vẽ | Vạch thang lệch dần (v26 lệch tới 24 px) |
| Chữ trục | Trục của 9.1 tự vẽ, đổi `FontSize` State không ăn. Thang 10.7 rộng 23 px chỉ vừa cỡ 12 | Vạch đè số |
| Bảng 9.2 / 9.5 | 9.2: `FontSize`, `TimeFieldWidth`, `DateFieldWidth`, `ColumnWidthN` ở phần tử. 9.5: `ColWidthN` ở phần tử, `FontSize0/1` ở State. Chừa ~22 px cho thanh cuộn | Cột tràn, chữ bị cắt |
| Vùng chạm | Nhiều nút liền nhau cùng địa chỉ ghi (hoặc cùng màn đích) là MỘT vùng chạm. `dpa_exact_lint` X6 đã gộp (khe ≤ 4 px) | Báo sai nút nhãn 92×28 |
| Khoá `GoToScreen` | Trong .dpa là `GoToScreenID`, trong bản biên dịch (cin) là `GoToScreen` | Lint không nhận ra nút chuyển màn |

## Bẫy khi viết script

- **Không viết dấu `\` trong Python chạy qua heredoc của Bash.** `\\r\\n` trong chuỗi bị nuốt thành xuống dòng thật,
  hỏng file đích. Mã có `\r\n`, regex, đường dẫn Windows: ghi ra file `.py` bằng Write rồi chạy.
- `k.layer()` và xoá phần tử làm lệch chỉ số: làm cuối cùng của mỗi màn, tra theo `nPartsID`.
- Một `set_icon` cho nút vốn không có ảnh phải qua `ensure_pic_keys`.
- In log gọn. Một lần `-v` của trình biên dịch lúc DIAScreen sập in hàng trăm dòng lặp.
