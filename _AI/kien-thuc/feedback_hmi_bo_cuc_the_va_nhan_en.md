---
name: feedback-hmi-bo-cuc-the-va-nhan-en
description: Màn HMI phải dựng kiểu THẺ có tiêu đề (không rải ô trên nền trơn); nhãn tham số phải tiếng Anh rõ nghĩa + đơn vị
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-01T09:16:51.378Z
---

**01/10/2026 — chủ máy bác bố cục 3 trang CÀI ĐẶT đầu tiên:** *"i dont like it, not modern,
ugly, look cheap, and the name of parameter must be in english, and clearly, easy to understand"*.

**Why:** bản bị chê là **lưới 3 cột rải ô trắng trên nền xám trơn** — nhãn trôi nổi, không có
vật chứa, không phân nhóm, nên nhìn như bảng tính chứ không như thiết bị. Trong khi **chính
file đó đã có sẵn ngôn ngữ thiết kế**: màn 9/30 dùng **khung nhóm có tiêu đề**. Tôi chép khung
của màn 5 cũ nên lạc kiểu. Lỗi là **không đọc ngôn ngữ thiết kế đang có trước khi vẽ thêm**.

⛔ **KHÔNG phải Claude Design làm bố cục này** — design system `OTL Serial Terminal` rỗng 0 file,
canvas HMI không đồng bộ được. Claude Design chỉ cho *màu* (token app Roast Lab). Đừng đổ cho nó.

**How to apply — dựng màn HMI OTL:**

1. **Luôn gói vào THẺ có tiêu đề nhóm.** Thẻ = `Type 10 / SubType 2`, nền `#FFFFFF`, viền
   `#D7DADE`; tiêu đề nhóm chữ 13 đậm `#14161A` kèm **vạch nhấn ember `#F2761A` 4×18 px** bên
   trái. Nền trang `#ECEDEF`. Nhãn phụ `#6E7378`.
2. **Đầu trang**: vạch ember 6×40 + tên trang cỡ 20 đậm + dòng "PAGE n OF m" cỡ 12 xám.
   **Nút điều hướng để trên đầu trang bên phải** (`Back · Next · Exit`, mỗi nút 136×76) —
   trả lại chiều cao cho nội dung, và đủ chuẩn chạm 136×76.
3. **Nhãn tham số: tiếng Anh ĐỦ NGHĨA + đơn vị trong ngoặc.** Cấm viết tắt dính liền kiểu
   `ChTolerance (C)`, `ABNext (s)`, `PreCool(C)`, `TempReg`, `Reg`, `BT limit`, `Phase 1/2/3`.
   Viết `Charge temp tolerance (°C)`, `Afterburner restart delay (s)`,
   `Early cooling offset (0.1°C)`, `BT / ET read register`, `BT setpoint (°C)`,
   `Before DE - max step (%)`.
4. **Hai ô ngôn ngữ phải ĐÚNG ô**: `wTextLen0` = tiếng Anh, `wTextLen1` = **tiếng Việt CÓ DẤU**.
   Bẫy đã mắc: nhét tiếng Việt vào cả hai ô → chọn English trên HMI vẫn ra tiếng Việt.
5. **Tra ý nghĩa thanh ghi trước khi đặt tên** — skill `rang-ca-phe/references/registers-M.md`.
   Nhãn cũ sai thật: `$M27` là *trễ BẬT LẠI* đốt khói (nhãn ghi "tắt"), `$M30` thang **0,1 °C**
   (nhãn ghi °C), `$M24` là *nhiệt đặt BT* (nhãn ghi "BT limit"), `$M4/5/31` là **trần bậc tăng
   gas AUTO** theo 3 đoạn rang (nhãn ghi "Pha 1/2/3").
6. **Nút mang ảnh**: đặt đúng icon theo nghĩa (chevron-left cho *Trang trước*), và **công tắc
   thì `PictureStretch=0`** kẻo kéo giãn méo.

Bộ sinh dùng lại được: `scratchpad/gen_cfg.py` (harvest ô nhập cũ theo `ReadVar` rồi xếp lại —
giữ nguyên định dạng số, giới hạn, bàn phím).

Liên quan: [[project-hmi-dpa-ghi-duoc]] · [[project-design-tokens]] · [[project-skill-rang-ca-phe]]

## ⛔ 01/10/2026 — CỠ MÀN: `dpa_preview` NÓI DỐI, phải đọc `dpa_screens`

**Chủ máy bắt lỗi:** *"cái gì đây?"* — bố cục tôi dựng cho màn 1 bị DIAScreen cắt mất header,
đẩy lệch hết. Nguyên nhân: tôi tin dòng `"size": "1024x600"` mà `dpa_preview` trả về.

**Dòng đó là cỡ NỀN của panel (DOP-110CS), KHÔNG phải cỡ khai báo của màn.** Bộ vẽ luôn
dựng canvas 1024×600 cho mọi màn. Cỡ thật nằm ở `dpa_screens` → `size` + `is_sub`, và ở ô
**Properties → Width / Height** trong DIAScreen.

Màn 1 SELECT thật ra là **700×510, `is_sub: true`** — màn PHỤ (popup) phủ lên màn nền.
Bố cục gốc gói trong 687×505 **không hề hỏng**: nó vừa khít 700×510. Tôi đã "sửa" thứ không
hỏng, rồi tràn ra ngoài khung.

**Why:** mất 4 lượt ghi + 1 lần chủ máy phải mở DIAScreen chụp màn mới lộ ra. Preview xanh
mướt 0 lỗi mà máy thật vẫn vỡ, vì preview không biết biên của màn.

**How to apply — BẮT BUỘC trước khi đụng bố cục bất kỳ màn nào:**

1. Gọi `dpa_screens(path)` TRƯỚC, lấy `size` + `is_sub` của ĐÚNG màn sắp sửa. Không được
   lấy cỡ từ `dpa_preview`, cũng không suy từ màn khác.
2. Cỡ màn trong file này rất tạp: 1024×600, 974×510, 960×600, **700×510**, 700×550,
   575×550, 560×490, 440×330, 400×220, 325×200, 325×165. Mỗi màn một khác.
3. `is_sub: true` = popup phủ lên màn nền → nhỏ hơn panel là CỐ Ý, đừng phóng to nó.
4. Soát xong vẫn phải đối chiếu biên: nội dung phải nằm trong `size` của màn, không phải
   trong 1024×600.

## 01/10/2026 — dựng lại màn 1 (SELECT) 700×510: ĐẠT

`OTL-30A-AI-1001-v10.dpa`. 5 dải trong 700×510: header (vạch ember 7×38 + tên trang **22 đậm
đen** + dòng phụ 11) · thẻ cảnh báo 672×64 · 5 nút chế độ 128×56 chữ 14 đậm · 3 thẻ
(NẠP LIỆU & CÂN 400 / HỒ SƠ 130 / LÀM NGUỘI 130, cao 150) · 6 ô thiết bị 106×140.
Nội dung kết ở 683×486. `dpa_validate` ok + `dpa_soat_nhanh` 0 lỗi.

**Chủ máy chốt về chữ (01/10):** *"tiêu đề rõ ràng cho người 70 tuổi vẫn xem được"*,
*"chữ đen to rõ ràng"*. → Nhãn tham số tối thiểu **12**, tiêu đề thẻ **14 đậm**, tên trang
**22 đậm**, nhãn ô thiết bị **13 đậm**; màu chữ **`#14161A`**, KHÔNG dùng xám `#6E7378` cho
chữ cần đọc. Xám chỉ để cho dòng phụ dưới tên trang.

**Cách làm nhanh (gộp ~100 thao tác / 1 lượt ghi):** `dpa_copy_element` nhân bản 1 rect +
1 text sẵn có ra đủ thành phần mới → `dpa_batch` gộp `el_resize` / `el_move_to` / `set_text` /
`el_set_font` / `el_set_colors` / `el_set_border` / `el_round` / `delete_element`. Các op
`el_*` DÙNG ĐƯỢC trong `dpa_batch` dù mô tả `steps` không liệt kê chúng.

⛔ **BẪY THỨ TỰ INDEX:** bộ vẽ son theo index, element chép thêm (index cao) sẽ **phủ kín**
thứ cần nằm dưới. Dùng lại rect sẵn có (index thấp hơn nội dung) làm nền; element mới chỉ
dành cho lớp TRÊN (vạch nhấn, tiêu đề, đường kẻ).

⛔ **Nền ô icon ngả xanh KHÔNG sửa được bằng màu.** Đã thử `FgFillColor`, `BgColor`, cả
`state:0` — báo "changed" nhưng ảnh y nguyên. Gốc là **chính file PNG trong Picture Bank có
nền trắng ngả xanh**; muốn hết phải thay ảnh (`dpa_pic_*`), đừng tốn lượt chỉnh thuộc tính màu.


## Dòng chỉ mục đầy đủ (dồn từ MEMORY.md 02/10/2026)

[⛔ Bố cục HMI = THẺ có tiêu đề + nhãn EN rõ nghĩa](feedback_hmi_bo_cuc_the_va_nhan_en.md) — ⛔ CỠ MÀN: `dpa_preview` luôn báo 1024×600 (cỡ panel), cỡ THẬT phải lấy từ `dpa_screens` — màn 1 SELECT = **700×510 is_sub**; chữ đen `#14161A`, nhãn ≥12 / tiêu đề thẻ 14 đậm / tên trang 22 đậm (người 70 tuổi phải đọc được); bẫy thứ tự index + nền PNG icon ngả xanh
