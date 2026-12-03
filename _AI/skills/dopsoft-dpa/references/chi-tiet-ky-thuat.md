# Chi tiết kỹ thuật tách khỏi SKILL.md

> Tách ra 02/10/2026 để SKILL.md nhẹ và đọc nhanh hơn. Nội dung GIỮ NGUYÊN,
> không cắt chữ nào. Mở khi cần tra sâu.

### ⛔ `FgFillType` — đã mổ mã máy, VẪN chưa đủ chứng minh số của Gradient

Đã mổ `ScrEditApp/Emulator/100_Series/100/HMIApp.exe` (bộ vẽ thật của HMI, 32-bit, Qt5)
bằng `pefile` + `capstone` ngày 01/10/2026. **Những điều sau là chắc chắn:**

| Thấy được | Địa chỉ | Ý nghĩa |
|---|---|---|
| Bộ đọc khoá INI | `0x445374` | `FgFillType` cất vào **1 BYTE** `[this+0x10]` |
| Bản đồ ô nhớ | — | `+0x10` Type · `+0x14` Color · `+0x1c` EndColor · `+0x58` AngleArg · `+0x70` XArg · `+0x78` YArg · `+0x80` Style |
| Hàm dựng gradient | `0x5b3fe0` | nơi **duy nhất** gọi `QRadialGradient()`; cũng gọi `QLinearGradient`, `QBrush(QGradient)`, `QGradient::setColorAt` |
| Bảng rẽ nhánh tô nền | `0x5b53c0` | giá trị `0` = không tô · `1` · `2` · `3` · **`4` → gọi hàm gradient** · `5` |
| Trong hàm gradient | `0x5b44aa` | `FgFillStyle` mới là ô chọn **kiểu** gradient (thẳng 4 toạ độ / theo góc / toả), không phải `FgFillType` |
| Bảng tên khoá | `0x5f1344` | có cả `FgFillAngle`, `FgFillX`, `FgFillY` (bản số cố định, không có đuôi `Arg`) |

**Vì sao vẫn CHƯA kết luận:** giá trị vào bảng rẽ nhánh `0x5b53c0` là **tham số truyền
vào**, chưa chứng minh được nó chính là `FgFillType` thô. Bằng chứng ngược: file thật có
`FgFillType=6` trên **thanh bar `type 3.1`** và bàn phím `type 12.x` — mà bảng chỉ có
0–5, nghĩa là mấy đối tượng đó vẽ bằng mạch khác. Cũng đã loại trừ giả thuyết
"chỉ số combo của hộp thoại" (bảng chuỗi `English.dll` xếp *Gradient Fill · Solid Color ·
Fill Pattern Style · Glass*) vì có số 6.

**Chắc chắn:** `FgFillType=1` = tô đặc (18.773 state).
**Nghi mạnh, CHƯA đủ chứng minh:** Gradient = **4**.

→ Vẫn **đừng ghi số đoán vào file giao khách**. Cách dứt điểm rẻ nhất vẫn là bật
Gradient Fill cho 1 nút trong DIAScreen, lưu ra file, rồi `dpa_diff`. Đã quét: **không
file .dpa nào trên máy từng dùng gradient** (toàn bộ `113_HMI` chỉ có `FgFillType` ∈ {1,6};
demo chính hãng `DOP100_FullDemo.dpa` của DOPSoft 4 còn chưa có nhóm khoá `FgFill*`).

**Làm nút đẹp KHÔNG cần gradient:** `Style=2` (Round) + tô đặc ember + viền ember đậm +
chữ đen 14 đậm — toàn khoá đã chứng minh, ra đúng kiểu phẳng hiện đại.

### 8 tab của một element — tôi mới dùng 2

`Main` · `Style` · `Text` · `Picture` · `Operating conds.` · `User Security Level` ·
`Macro` · `Coord.`

| Tab | Dùng để | Đã khai thác? |
|---|---|---|
| Main | địa chỉ đọc/ghi, Goto Screen, **Close Subscreen** | một phần |
| **Style** | kiểu nút, gradient, bóng, trong suốt, nháy | ⛔ CHƯA |
| Text | nhãn 2 ngôn ngữ, cỡ, màu, `FontAlign` | rồi |
| Picture | Picture Bank, Alignment, Stretch, Transparent Color | một phần |
| **Operating conds.** | **Interlock** (khoá thao tác + hiện biển cấm), **Invisible Address** (ẩn/hiện theo bit), **Min. Press Time** (chống bấm nhầm) | ⛔ CHƯA |
| **User Security Level** | cấp bảo mật 0–10 cho từng nút | ⛔ CHƯA |
| **Macro** | Before/After Exec, On/Off Macro | ⛔ CHƯA |
| Coord. | toạ độ, **toạ độ động theo địa chỉ** | một phần |

✅ **ĐÃ GIẢI (01/10/2026):** mâu thuẫn "nút không ảnh luôn xám" đã truy xong — nguyên nhân là `Style=3` (**Invisible**, không sơn mặt), không liên quan tới ảnh. Bảng `Style` 0/1/2/3 + căn cứ nằm ở **Lỗi 2** đầu file.

⛔ **CÒN LẠI:** số của `Gradient Fill` trong `FgFillType` vẫn **chưa có căn cứ** — xem mục "CHƯA BIẾT" đầu file, cần một file mẫu do DIAScreen tự lưu rồi `dpa_diff`.

### Giao diện công nghiệp, không phải iPhone

Người dùng là **thợ vận hành, màn 10 inch, đeo găng**. Học tinh thần iPhone
(thứ bậc rõ, bỏ trang trí, thoáng) chứ đừng bê giao diện điện thoại nền đen vào.
Đã thử tông tối: hỏng, vì đồ thị nền trắng chọi hẳn và xưởng sáng thì khó đọc.
**Nền sáng tương phản cao**, nút tối thiểu ~136×76 để bấm bằng găng, số quan
trọng nhất (nhiệt độ hạt) cỡ ~64px. Tông `industrial-light` trong `dpa_writer.py`
là bộ màu đã chốt.

### Section có trong file (đo trên `CMS_30_0825.dpa`)

`State` 778 · `Element` 700 · `Screen` 11 · `AuxKeyElement` 11 · rồi mỗi thứ 1 khối:
`Application` `Alarm` `Tag` `Recipe` `Recipe32` `EnhanceRcp` `SubMacro` `TextBank`
`Ethernet` `Modbus_TCP_Server` `History` `LOG` `FTP` `RTC` `VNCCtrl` `LuaData`
`DeviceTable` `Picture` `Background`…

Dùng `dpa_sections` để biết file cụ thể còn phần nào chưa đọc tới.

