# -*- coding: utf-8 -*-
"""Rev 2 -> Rev 3 cho KE-HOACH-v28.md (theo SOAT-KE-HOACH-Rev2.md). Chay 1 lan tren ban Rev 2."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))

# ---------------------------------------------------------------- dau trang
d.thay_dong('| **Trạng thái** |', r'''| **Trạng thái** | **Rev 3 — ĐÃ SOÁT LẠI, 20 QUYẾT ĐỊNH ĐÃ CHỐT VÀ ĐƯỢC CHỦ MÁY DUYỆT (04/10/2026).** Rev 3 sửa 26 điểm theo [biên bản soát](SOAT-KE-HOACH-Rev2.md). Chưa sửa file `.dpa` thật nào. Chỉ thi công khi chủ máy ra lệnh "làm <gói>". |''')
d.thay_dong('| Ngày lập |', '| Ngày lập | 03/10/2026 · Rev 3: 04/10/2026 |')
d.thay_dong('| Phụ lục |', r'''| Phụ lục | [A — Phân tích giao diện tham chiếu của Sáng](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [B — Năng lực Delta ở cấp binary và runtime](PHU-LUC-B_nang-luc-Delta-binary.md) · [C — Nguyên lý chế độ rang trong firmware và màn vận hành chung](PHU-LUC-C_che-do-rang-man-chung.md) · [D — Ý kiến Codex và cách tiếp nhận](PHU-LUC-D_y-kien-Codex.md) · [Biên bản soát Rev 2 + sổ quyết định](SOAT-KE-HOACH-Rev2.md) |''')

# ---------------------------------------------------------------- 0. tom tat
d.thay_dong('6. **Đề xuất 8 gói việc, 6 cổng duyệt (G0–G5).**', r'''6. **11 gói việc, 8 cổng duyệt** (G0, G0-P, G0b, G1–G5) và 2 gói firmware tách riêng (FW-01 khẩn, FW-02 đi cùng v28). Thứ tự: AP0 song song AP0b → AP1 → AP2 → AP3 → AP4 → AP6 → AP7. Không đụng file thật cho tới khi qua G1.''')
d.thay_khoi('7. **Cần chủ máy quyết 17 điểm**', '8. **Rev 2 — đã tham khảo Codex**', r'''7. **20 quyết định đã chốt** (mục 10). Chủ máy uỷ quyền cho Claude quyết ("quyết giùm luôn đi") rồi duyệt ("bắt tay vào sửa đi, duyệt") ngày 04/10/2026. Quyết định không thay cho lệnh "làm".''')
d.chen_sau('   Claude đã tự kiểm lại các phát hiện firmware của Codex:', r'''9. **Rev 3 — soát lại theo chuẩn Đức** ([biên bản](SOAT-KE-HOACH-Rev2.md)): 26 điểm, trong đó 5 điểm nặng đã sửa trong bản này:
   - ô chạm nâng lên ≥ 15 mm, khe ≥ 3 mm theo VDI/VDE 3850 Blatt 3 (R-NAV-04, lưới 5.4);
   - ô ± khoá theo từng cơ cấu, không dùng nguồn gas để khoá trống/gió (R-MOD-06);
   - macro nền không còn tự tắt mẻ đang chạy (R-MOD-07);
   - khoá đổi chế độ bằng coil riêng, không phụ thuộc chiều khoá của firmware (R-MOD-04);
   - thêm yêu cầu báo "mất kết nối board" (R-SEM-07).

   **v28 chỉ phát hành được khi firmware đã có gói FW-01** (mục 7.2).''')

# ---------------------------------------------------------------- 1. pham vi
d.thay_chuoi('- 22 màn → bản `v28`.', '- 22 màn nguồn → bản `v28` còn **21 màn** (màn 3 xoá sau khi gộp — D4).')
d.thay_dong('- Sửa firmware.', '- Sửa firmware. Tách thành hai gói riêng, mỗi gói cần lệnh riêng: **FW-01** (khẩn — D16) và **FW-02** (đi cùng v28 — D11); nội dung ở mục 7.2. AP5 (đồ thị nâng cao) vẫn để sau v28.')

# ---------------------------------------------------------------- 5.4 (lam truoc de tien to "| Đồ thị |" con 1 dong)
d.thay_khoi('### 5.4 Lưới màn vận hành chung 1024×600', '### 5.5 Icon', r'''### 5.4 Lưới màn vận hành chung 1024×600

Rev 3 — dựng lại theo ô chạm 70 px / khe 14 px (R-NAV-04) và dải trạng thái ở góc trên phải (D14). Chốt bằng mockup ở G1.

| Vùng | Toạ độ | Nội dung | Nhận chạm |
|---|---|---|---|
| Khung đồ thị | x 8–718, y 8–508 | Hàng mốc y 8–40: tên hồ sơ · mẻ x/y · Charge · TP · DE · FCs · DEV · DROP (nhiệt và giờ ghi "Đã ghi nhận"; ngưỡng DE/FCs ghi "Ngưỡng"). Vùng vẽ y 48–508. | Chỉ con trỏ đồ thị, nếu T-CURSOR đạt |
| Dải trạng thái | x 732–1016, y 8–48 | Chip chế độ (RANG THƯỜNG / RANG TỰ ĐỘNG) · huy hiệu cảnh báo. Cùng vị trí trên mọi màn. | Không |
| BT · ET | x 732–1016, y 56–140 | Hai ô 138 px: số cỡ 48 + nhãn + RoR | Không |
| Gas ± | y 154–224 | [−] 70 · ô giá trị 116 (cài · thực · nguồn điều khiển) · [+] 70 | Có |
| Gió ± | y 238–308 | Như trên (% hoặc áp hút) | Có |
| Trống ± | y 322–392 | Như trên | Có |
| Chế độ · START/STOP | y 406–476 | Nút chế độ 100 × 70 (khoá khi đang có mẻ) · khe 14 · START/STOP 170 × 70 | Có |
| Nhiệt nạp | y 476–508 | Chỉ hiển thị. Vị trí ô nhập (trên màn này hay ở màn hồ sơ) chốt ở G1. | Không |
| Thanh dưới | y 522–592 | Trái: 3 mục điều hướng 84 px (Cài đặt · Hồ sơ · Cảnh báo/Nhật ký). Vạch chia. Phải: dock 7 lệnh máy 88 px xếp theo trình tự mẻ và dòng vật liệu (Mồi lửa · Nạp · Xả · Thoát khay · Làm nguội · Đảo · Buồng đốt khói); mỗi ô có đèn trạng thái + chữ. | Có |

Kiểm ngân sách:

- Chiều dọc: 8 + 500 (thân) + 14 + 70 (thanh dưới) + 8 = 600 ✓.
- Cột phải: 48 → 56 → 140 → 154 → 224 → 238 → 308 → 322 → 392 → 406 → 476 ≤ 508 ✓.
- Bề ngang cột phải: 70 + 14 + 116 + 14 + 70 = 284 ✓; hàng dưới cùng 100 + 14 + 170 = 284 ✓.
- Thanh dưới: 3 × 84 + 2 × 14 = 280; vạch chia 20; 7 × 88 + 6 × 14 = 700; tổng 1.000 ≤ 1.008 ✓.
- Số BT/ET: "215.0" cỡ 48 đậm rộng khoảng 120 px trong ô 138 px → lề 9 px ≥ 8 px. Phải xác nhận bằng T-FONT; không vừa thì lùi cỡ 40 (D13).
- Ô ± nằm dưới khối BT/ET → bàn tay không che số đang đọc (R-NAV-07).

**Diện tích vùng vẽ đồ thị (D10):**

| Phương án | Vùng vẽ | Diện tích | So với v27 |
|---|---|---|---|
| v26 | 825×480 | 396.000 px² | +21 % |
| v27 | 768×426 | 327.168 px² | — |
| Rev 2 (header ngang 40 px, ô chạm 44–64 px) | 736×416 | 306.176 px² | −6,4 % — **loại**: ô chạm dưới chuẩn |
| **Rev 3 (dải trạng thái góc phải, ô chạm 70 px)** | 710×460 | 326.600 px² | **−0,2 %** |
| Rev 3 nếu thợ cần sửa ngưỡng DE/FCs giữa mẻ (hàng mốc cao 70 px để chạm được) | 710×422 | 299.620 px² | −8,4 % |

Ngưỡng DE/FCs hiện trong hàng mốc. Có cho sửa ngay trên màn vận hành hay không tuỳ câu trả lời của thợ ở AP0b §7: không sửa giữa mẻ thì sửa ở màn hồ sơ; có sửa giữa mẻ thì dùng dòng cuối bảng.
''')

# ---------------------------------------------------------------- 2. hien trang
d.thay_chuoi('Số trung tính; màu chỉ ở chấm chú giải và đường đồ thị', 'BT/ET giữ màu kênh tông đậm đạt ≥ 4,5:1 (R-COL-05); các số khác trung tính')
d.thay_chuoi('| Có, 62 px (≈ 48) | Có, 40 px |', '| Có, 62 px (≈ 48) | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị (D14) |')
d.thay_chuoi('Tách vùng + khác hình dạng (D3) |', 'Tách vùng + khác hình dạng; dock cố định (D3); ô chạm ≥ 15 mm (R-NAV-04) |')
d.thay_chuoi('**1 màn**; chế độ trên header; khoá đổi giữa mẻ', '**1 màn**; chế độ trên dải trạng thái; khoá đổi giữa mẻ')
d.thay_chuoi('~69 % cao; nền trắng; lưới nhạt; mốc/đường nền nếu làm AP5 |', 'Vùng vẽ 710×460, bằng v27 trong 0,2 % (lưới 5.4); nền trắng; lưới nhạt; mốc/đường nền nếu làm AP5 |')
d.thay_chuoi('3 mức theo EN 62682 (D5) |', 'v28: đủ chữ cho mọi mã firmware (R-ALM-04). 3 mức theo EN 62682 ở v28.1 (D5) |')

# ---------------------------------------------------------------- 3. co so chuan
d.thay_dong('| Chỉ thị Máy 2006/42/EC;', r'''| Chỉ thị Máy 2006/42/EC; từ **20/01/2027** thay bằng Quy định (EU) 2023/1230 | Phụ lục I §1.2.1 (lỗi thao tác); §1.2.2 (thiết bị điều khiển); §1.2.4.1 (dừng bình thường); §1.7.1, §1.7.1.1 (thông tin, thiết bị hiển thị, ngôn ngữ) | Nút rõ ràng, nhận biết được, có ký hiệu. Nút nhiều chức năng phải hiển thị rõ tác dụng và có xác nhận khi cần. **Lệnh dừng ưu tiên hơn lệnh chạy** (R-SAF-04). Thông tin "rõ ràng, dễ hiểu, không quá tải". Màn hiển thị "dễ hiểu, dễ dùng". **Thông tin và cảnh báo bằng chữ theo ngôn ngữ do nước dùng máy quy định** (D7). | Bắt buộc với máy bán vào EU |''')
d.thay_dong('| EN 60204-1 (IEC 60204-1) |', r'''| EN 60204-1 (IEC 60204-1) | §7.5 (mất và có lại nguồn); §10.2.1 màu nút bấm; §10.3 đèn và màn hiển thị, Bảng 4; §10.3.3 nhấp nháy | Đỏ = khẩn cấp/nguy hiểm · vàng = bất thường · xanh dương = bắt buộc thao tác · xanh lá = bình thường · trắng/xám/đen = trung tính. Nút START/ON **không được đỏ**. Nút bật/tắt luân phiên dùng trắng/xám/đen. Nhấp nháy dùng cho: thu hút chú ý, yêu cầu thao tác ngay, lệnh khác trạng thái thực, đang chuyển trạng thái. Có lại nguồn không được tự khởi động lại. | Bắt buộc với nút/đèn. Áp dụng tương ứng cho phần tử trên màn hình (§10.3 bao gồm màn hiển thị) |''')
d.thay_dong('| VDI/VDE 3850 Blatt 1, Blatt 3 |', r'''| VDI/VDE 3850 Blatt 1:2014, Blatt 2:2017, **Blatt 3:2015** | Blatt 1 §5.1.4 (phần tử không dùng được phải đánh dấu) · Blatt 2 §9.6 (cùng chức năng cùng vị trí) · **Blatt 3 §6.2 (kích thước và khe ô chạm), §6.4 (phản hồi ngay khi chạm), §6.5 (không che thông tin quan trọng)** | Ô chạm > 15 × 15 mm (ô tròn > 20 mm), khe không nhạy ≥ 3 mm → R-NAV-04. Phản hồi nhìn/nghe ngay khi chạm → R-NAV-05. Cửa sổ và bàn tay không che số quan trọng → R-NAV-07. | Hướng dẫn kỹ thuật Đức — **dùng làm tiêu chí đo** (Rev 3) |
| DIN EN ISO 9241-410:2012 | Phụ lục J.2.2.1, J.2.2.2 (màn cảm ứng) | Cùng số đo ô chạm và khe với VDI/VDE 3850 Blatt 3 | Tiêu chí đo (Rev 3) |
| EN ISO 9241-210 | Thiết kế lấy người dùng làm trung tâm | Phải đánh giá thiết kế với người vận hành thật → P14, P17 thuộc v28 (D2) | Khuyến nghị (Rev 3) |''')
d.thay_dong('| VDI 2519 Blatt 1, V-Modell XT, FMEA (AIAG-VDA) |', r'''| VDI 2519 Blatt 1, V-Modell XT, FMEA (AIAG-VDA 2019) | Quy trình | Lasten-/Pflichtenheft, cổng nghiệm thu, truy vết yêu cầu ↔ ca kiểm (mục 8.1), phân tích rủi ro xếp ưu tiên bằng **AP (H/M/L)** thay cho RPN | Khung quy trình của tài liệu này |''')
d.thay_dong('**Phiên bản chuẩn (Rev 2):**', r'''**Phiên bản chuẩn:** Claude đã tự tra 3 mục ngày 04/10/2026 (nguồn ở [biên bản soát §6](SOAT-KE-HOACH-Rev2.md)): DIN EN 60204-1 (VDE 0113-1):2026-06 có thật; DIN EN ISO 13577-2 thay DIN EN 746-2 từ 09/2024; VDI/VDE 3850 Blatt 3 bản hiện hành là 2015-11. Các dòng còn lại theo Codex (dẫn DIN Media / EUR-Lex), Claude chưa tự tra. **Số điều khoản EN 60204-1 trong tài liệu này dẫn theo bản 2018 (DIN 2019-06)**; khi lập hồ sơ CE phải đối chiếu lại với bản áp dụng.''')
d.chen_sau('| DIN EN ISO 13577-2 |', '| VDI/VDE 3850 Blatt 3 | 2015-11 |\n| DIN EN ISO 9241-410 | 2012 |')

# ---------------------------------------------------------------- 4. yeu cau
d.thay_dong('| R-MOD-01 |', r'''| R-MOD-01 | Một màn vận hành duy nhất (SID 2) cho rang thường và rang tự động. Màn 3 không còn đường vào và **bị xoá khỏi v28** (D4); lùi phiên bản bằng v27. | Quy tắc chủ máy; ISO 9241-110 (đúng kỳ vọng, nhất quán) | `dpa_screen_refs(3)` = 0 tham chiếu trước khi xoá; sau khi xoá lint điều hướng treo = 0; chạm thử mọi đường vào | A, T |''')
d.thay_chuoi('Chế độ hiện thường trực trên header bằng chữ', 'Chế độ hiện thường trực trên dải trạng thái (góc trên phải) bằng chữ')
d.thay_dong('| R-MOD-04 |', r'''| R-MOD-04 | **Khoá đổi chế độ khi đang có mẻ** (`W40001` = 1), có biển cấm và lý do bằng chữ. Nguồn khoá là **coil riêng do macro HMI tính từ `W40001`** — không dùng B2 (do firmware ghi; chiều khoá phụ thuộc bản firmware) và không dùng B3 (khoá theo cửa xả). Mọi phần tử ghi `W40023` (màn 1 phần tử 35, nút chế độ màn 2) dùng chung coil này. Khoá này không ảnh hưởng tới dừng khẩn cấp phần cứng. (Rev 3, S-04, D18) | Chỉ thị Máy §1.2.2; ISO 9241-110 chịu lỗi; phát hiện F-05 | `W40001` = 1 → chạm nút chế độ thì `W40023` không đổi, trên cả firmware 02/10 lẫn firmware đã sửa chiều khoá | T |''')
d.thay_dong('| R-MOD-06 |', r'''| R-MOD-06 | Ô ± khoá **theo từng cơ cấu**, không dùng chung một thanh ghi. **Gas:** khoá (biển cấm + nhãn "TỰ ĐỘNG") khi `W40015` = 2, mở khi = 0. **Trống, gió, chân không:** `W40015` chỉ là nguồn gas nên **không được dùng để khoá** ba ô này; chỉ khoá khi firmware báo nguồn riêng (FW-02). Trước FW-02: để mở, và ghi nguồn bằng chữ theo quy tắc AP0b lập từ mã. Giá trị thực (%) luôn hiện cạnh giá trị cài. (Rev 3, S-02) | `AnalogConfig.h:313-374`; `Program.h:1845-1947`; `Modbus_Master.h:663-665` | Ma trận nguồn 0/1/2 × 2 chế độ × 3 giai đoạn (trước nạp · đang rang · sau xả): trước nạp, ô ± trống/gió vẫn chỉnh được | T |''')
d.thay_dong('| R-MOD-07 |', r'''| R-MOD-07 | Viết lại logic khoá START theo **chế độ + `W40119`** thay cho số màn (`W40022 == 2`). (1) **Macro nền chỉ tính khoá, không bao giờ ghi `W40001`** — không tự tắt mẻ đang chạy khi `W40119` về 0. (2) Điều kiện "AUTO mà hồ sơ chưa nạp thành công" kiểm **lúc bấm START** (macro nút START từ chối bật) và giữ khoá B3 khi chưa có mẻ. (3) Áp ở mọi màn. Khác v27 ở điểm (1) — đã duyệt (D18). (Rev 3, S-03) | Macro nền v27 dòng 7–30; `Program.h:474-482, 691, 802, 815-818, 2316-2351` | Kịch bản C.6 #3 và #10 trên mô phỏng có board ảo | T |''')
d.thay_dong('| R-SEM-06 |', r'''| R-SEM-06 | **Quyền điều khiển từng cơ cấu** hiện bằng chữ ngay tại ô của cơ cấu đó: Gas (Thợ · PC · Hồ sơ + bù BT · Làm nóng), Gió (% · Áp hút), Trống. Nguồn gas lấy từ `W40015`. Nguồn trống/gió: trước FW-02 chỉ ghi khi quy tắc AP0b xác định chắc chắn, còn lại ghi "theo firmware" — không suy từ nguồn gas. **Không hiện "Điều khiển RoR"** (firmware không có vòng RoR đang chạy). (Rev 3, S-02) | `AnalogConfig.h:313-374`; `Program.h:1845-1947`; hồ sơ 02 §4, §9 | Soát; thử nguồn 0/1/2 ở 3 giai đoạn | T |
| R-SEM-07 | **Dữ liệu đứng hình phải lộ ra.** Khi board ngừng gửi (treo, đứt cáp, mất nguồn board), trong ≤ 3 s HMI phải báo "MẤT KẾT NỐI BOARD" và đánh dấu mọi số đo là không còn hiệu lực (làm mờ + chữ). Cần nhịp tim board → HMI (FW-02). Trước FW-02: dùng giây rang làm nhịp tạm khi đồng hồ rang đang chạy, và ghi rõ giới hạn trong ghi chú phát hành. (Rev 3, S-05) | `Modbus_Master.h:683-688, 755-891` (firmware chỉ ghi khi giá trị đổi); EN ISO 9241-110 tự mô tả; hồ sơ Codex 04 FAT 3, SAT-12 | Dừng board ảo → lớp báo hiện trong ≤ 3 s; chạy lại → tự hết | T |''')
d.thay_dong('| R-COL-01 |', r'''| R-COL-01 | Màu trạng thái theo Bảng 4: đỏ = lỗi/nguy hiểm/dừng · vàng = bất thường · xanh lá = đang chạy bình thường · xanh dương = cần thao tác · trắng/xám/đen = trung tính. **Không dùng đỏ cho "đang bật".** Đỏ thương hiệu chỉ ở logo và màn 1, không nằm trong vùng trạng thái hay vùng lệnh (Rev 3, D1). | EN 60204-1 §10.3.2; EN 60073 | Bảng ánh xạ trạng thái → màu; soát 100 % đèn/nút trạng thái | I, A |''')
d.thay_dong('| R-COL-07 |', r'''| R-COL-07 | Nhấp nháy chỉ dùng cho 4 việc: thu hút chú ý · yêu cầu thao tác ngay · **lệnh khác trạng thái thực** · đang chuyển trạng thái. Nhấp nháy cùng một màu (không đảo sang màu khác nghĩa như đỏ ↔ xanh lơ hiện nay), 1–2 lần/giây, không quá 3 lần/giây. (Rev 3: thêm §10.3.3, D10) | EN 60204-1 §10.3.3; EN 60073; EN 61310-1; WCAG 2.3.1 | Đo trên runtime nhiều khung | T |''')
d.thay_dong('| R-TXT-01 |', r'''| R-TXT-01 | Cỡ chữ theo góc nhìn (bảng 5.3): nhãn/nút ≥ cỡ 16; **BT, ET cỡ 48 đậm** (lùi về 40 nếu lề chữ < 8 px; không dưới 40 — D13); **đồng hồ mẻ cỡ 32**. Ngoại lệ duy nhất: chữ trục đồ thị cỡ 12 (giới hạn phần tử), ghi thành biên bản lệch chuẩn ABW-01. (Rev 3, S-20, S-26) | EN ISO 9241-303 | Quét `FontSize` theo vai trò | A |''')
d.thay_dong('| R-TXT-04 |', r'''| R-TXT-04 | Nhãn EN/VI rõ nghĩa, đơn vị trong ngoặc; ô nhập ghi khoảng cho phép. Nghĩa thanh ghi tra nguồn, không đoán. **Một dấu thập phân thống nhất** cho phần tử số và chữ tĩnh trên cùng màn (xác nhận khả năng của phần tử số Delta ở T-FONT). (Rev 3, S-24) | Quy tắc chủ máy 01/10; ISO 80000-1 | Lint ngôn ngữ; bảng nguồn nhãn | A |''')
d.thay_dong('| R-NAV-01 |', r'''| R-NAV-01 | Khung cố định trên mọi màn chính: **dải trạng thái 40 px ở góc trên phải** (chế độ + huy hiệu cảnh báo, chỉ hiển thị), thân màn, thanh dưới (điều hướng + lệnh máy). Cùng chức năng thì cùng vị trí trên mọi màn. (Rev 3, D14) | VDI/VDE 3850 Blatt 2 §9.6; ISO 9241-110 | Soát lưới | A |''')
d.thay_dong('| R-NAV-04 |', r'''| R-NAV-04 | **Ô chạm ≥ 70 × 70 px (15,1 mm); khe không nhạy giữa hai ô chạm ≥ 14 px (3,0 mm)** trên màn vận hành và mọi hộp chứa lệnh máy. Không dùng nút tròn (chuẩn đòi > 20 mm = 93 px). Phần tử nhỏ hơn 70 px (dải trạng thái, hàng mốc) chỉ hiển thị, không nhận chạm. Màn cài đặt/dịch vụ dày ô nhập được ngoại lệ ≥ 56 px (12,1 mm) và khe ≥ 10 px, mỗi màn một biên bản lệch chuẩn ABW; không nơi nào dưới 44 px. (Rev 3, S-01, D19) | VDI/VDE 3850 Blatt 3:2015 §6.2; DIN EN ISO 9241-410:2012 J.2.2.1, J.2.2.2 | `dpa_exact_lint` X6 đặt ngưỡng 70/14 + thử đeo găng ở G5 | A, T |''')
d.chen_sau('| R-NAV-06 |', r'''| R-NAV-07 | **Không che thông tin quan trọng.** Hộp xác nhận, bàn phím số và popup không phủ lên BT, ET, đồng hồ mẻ, chế độ và huy hiệu cảnh báo; nếu buộc phải phủ thì hộp đó lặp lại BT và đồng hồ mẻ. Ô ± đặt dưới khối BT/ET để bàn tay (trái hoặc phải) không che số đang đọc. (Rev 3, S-10) | VDI/VDE 3850 Blatt 3:2015 §6.5 | Chụp từng popup/bàn phím trên màn vận hành | T |''')
d.chen_sau('| R-SAF-03 |', r'''| R-SAF-04 | **Lệnh dừng mẻ luôn bấm được khi mẻ đang chạy.** Khoá B3 chỉ chặn chiều bật (`W40001` = 0); khi `W40001` = 1 nút START/STOP không bị khoá bởi trạng thái cửa xả. Ngoại lệ chỉ khi AP0b tìm ra lý do firmware buộc phải khoá — khi đó ghi lý do lên màn (R-SEM-04). (Rev 3, S-07, D18) | Chỉ thị Máy Phụ lục I §1.2.4.1; ISO 9241-110 kiểm soát được | C.6 #12 | T |
| R-SAF-05 | **Panel khởi động lại hoặc mất truyền thông giữa mẻ:** HMI không tự phát lại lệnh nào; không cơ cấu nào tự chạy lại; sau khi nối lại, trạng thái trên màn khớp firmware. Hành vi firmware khi thanh ghi HMI về mặc định (START, chế độ) phải được ghi lại và đánh giá; nếu không chấp nhận được thì đưa vào FW-02. (Rev 3, S-06) | EN ISO 14118; EN 60204-1 §7.5; `Modbus_Master.h:28-66, 550-552, 671-679`; hồ sơ Codex 04 FAT 3 | C.6 #9 trên mô phỏng; lặp lại trên máy ở FAT/SAT | T |''')
d.thay_dong('### 4.8 Cảnh báo (tuỳ chọn, AP4b)', '### 4.8 Cảnh báo (R-ALM-01/02: AP4b, v28.1 · R-ALM-03/04: v28)')
d.chen_sau('| R-ALM-03 |', r'''| R-ALM-04 | **Mỗi mã firmware có thể phát đều có chữ EN và VI trên HMI.** Đối chiếu bằng script: danh sách mã trong `MachineStatus.h` và các chỗ gọi `setMachineStatus`/`reportModbusStatus` ↔ bảng chữ trạng thái/cảnh báo của HMI. (Rev 3, S-16, D5) | EN 62682; R-ALM-03 | 0 mã thiếu chữ | A |''')
d.thay_dong('| R-QA-03 |', r'''| R-QA-03 | Khe 0 = EN, khe 1 = VI, cùng phiên bản; nhãn mới đủ hai ngôn ngữ. Khe 3 để trống cho **ngôn ngữ nước dùng máy** (khách hiện tại: tiếng Ba Lan), dịch khi giao bản cho khách (D7). | Chỉ thị Máy Phụ lục I §1.7.1 | Lint ngôn ngữ | A |''')
d.chen_sau('| R-QA-04 |', r'''| R-QA-05 | **Ma trận tương thích HMI ↔ firmware và gói phát hành đồng bộ.** Ghi phiên bản firmware tối thiểu cho v28 (mục 7.2); bản phát hành kèm danh sách file + SHA-256; hoàn tác theo bộ (HMI + firmware + tham số). (Rev 3, S-13, S-14) | Hồ sơ Codex 04 §16–§19 | P22 | I, T |''')
d.thay_chuoi('Phạm vi đưa vào v28 chờ D15.', 'Phạm vi theo D15 (đã quyết).')

# ---------------------------------------------------------------- 5.2 / 5.3 / 5.6
d.thay_dong('| `brand` |', '| `brand` | Đỏ logo OTL | Chỉ ở logo và màn 1 (D1). Không dùng làm vạch nhấn trên màn vận hành; không mang nghĩa trạng thái | — |')
d.thay_dong('Giữ tinh thần XÁM–ĐỎ–ĐEN', 'Giữ tinh thần XÁM–ĐỎ–ĐEN chủ máy đã duyệt: xám là nền, đen là chữ, đỏ là lỗi/dừng và logo. Bỏ hai điều (D1): "đỏ = đang bật", và vạch nhấn đỏ trên màn vận hành.')
d.thay_dong('Giả định khoảng cách:', 'Khoảng cách thiết kế (D9, D13): thao tác ở 0,5 m; đứng nạp/xả nhìn số ở 1,5 m — AP0b hỏi thợ để xác nhận. Đã chốt: BT/ET cỡ 48 (17,0′ ở 1,5 m, đạt mức tối thiểu 16′). Cỡ 28 chỉ đạt 9,9′ ở 1,5 m nên loại.')
d.thay_dong('Header bar · chip chế độ', 'Dải trạng thái · chip chế độ (chỉ hiển thị) · nút chế độ (có khoá) · huy hiệu cảnh báo · tab điều hướng · ô lệnh máy (đèn + nhãn + icon + khoá liên động) · thẻ (tiêu đề + icon góc phải) · khối PV (PV / RoR) · bộ ± (giá trị cài, giá trị thực, nguồn điều khiển, khoá theo từng cơ cấu) · công tắc phân đoạn · công tắc gạt · hộp xác nhận 3 phần · viên trạng thái · mục chú giải · ô mốc rang · lớp báo mất kết nối board.')

# ---------------------------------------------------------------- 7. goi viec
d.thay_khoi('## 7. Gói việc và cổng duyệt (theo V-Modell)', '## 8. Kế hoạch kiểm và nghiệm thu', r'''## 7. Gói việc và cổng duyệt (theo V-Modell)

Rev 3: thêm AP0-P, FW-01, FW-02; AP0 lên 15 thử nghiệm; AP0b thêm 6 việc; AP7 thêm đầu ra phát hành. Mọi gói đều cần lệnh "làm <gói>" của chủ máy.

| Gói | Nội dung | Đầu ra | Phụ thuộc | Cổng | Quy mô |
|---|---|---|---|---|---|
| **AP0** Thử khả thi | Trên bản sao, 15 thử nghiệm: **T-SVG** (SVG trong Picture Bank có vẽ vector không) · **T-DASH** (nét đứt `LineStyle`) · **T-FONT** (nhúng TTF; dấu tiếng Việt; đậm ở cỡ 40/48; Rev 3: đủ ký tự Ba Lan, dấu thập phân của phần tử số, bề rộng "215.0" cỡ 48 trong ô 138 px) · **T-SCRIM** (màn phụ toàn màn + khung bán trong suốt làm mờ nền) · **T-POS** (toạ độ động theo địa chỉ) · **T-ARC** (Pie/Meter làm vòng đếm ngược) · **T-CURVE** (ẩn/hiện kênh `CtrlCurve`, đường nền) · **T-ALM** (cảnh báo nâng cao, mức ưu tiên) · **T-MODE** (Rev 3: khoá đổi chế độ bằng **coil riêng tính từ `W40001`**; ẩn/hiện theo B5/B8; khoá ô gas theo `W40015`; Đảo/Làm nguội khi AUTO) · **T-USER** (địa chỉ tên người đăng nhập) · **T-BTN** (chữ nút nền đen) · **T-PERF** (thời gian đổi màn v27 so với bản bật mượt, trên mô phỏng — chỉ tham khảo) · **T-CURSOR** (con trỏ đồ thị native, 20 bước CURSOR-PROOF của Codex) · **T-HB** (Rev 3: HMI có tự biết board ngừng gửi không; dùng giây rang làm nhịp tạm) · **T-KPD** (Rev 3: vị trí và cỡ bàn phím số/popup — đặt được để không che BT/ET không) | Biên bản từng thử nghiệm: mục tiêu, cách làm, ảnh runtime, kết luận | — | **G0** | M |
| **AP0-P** Thử sớm trên panel thật (Rev 3, D20) | Nạp bản thử làm mượt lên một panel DOP-110CS không đang chạy sản xuất (hoặc sao lưu rồi khôi phục): đo thời gian vẽ và đổi màn khi bật ↔ tắt làm mượt; xem sọc màu 65k; xem độ chói nền sáng | Biên bản đo mức E4 | AP0 + **lệnh riêng** | **G0-P** | S |
| **AP0b** Đặc tả ngữ nghĩa và hợp đồng HMI–firmware | Từ firmware + hồ sơ Codex 01–04: (1) bảng nghĩa **mọi lệnh** — R-SEM-01/02; (2) từ điển **mọi số liệu** — R-SEM-03; (3) bảng lý do khoá — R-SEM-04; (4) nguồn tín hiệu tiến trình — R-SEM-05; (5) nhãn song ngữ dựa từ điển LBL của Codex; (6) truy vết yêu cầu khách B4–B10; (7) hỏi thợ: có sửa ngưỡng DE/FCs giữa mẻ không, đứng đọc số từ bao xa. **Rev 3 thêm:** (8) quy tắc nguồn điều khiển **từng cơ cấu theo giai đoạn** (S-02); (9) firmware phản ứng thế nào khi thanh ghi HMI về mặc định sau khi panel khởi động lại (S-06); (10) firmware làm gì khi đổi ô hồ sơ lúc mẻ đang chạy, và có lý do nào buộc khoá nút dừng khi cửa xả mở không (S-03, S-07); (11) danh sách mã firmware có thể phát ↔ bảng chữ HMI (S-16); (12) kiểm kê tham số nhóm bảo vệ (S-18); (13) đối chiếu ca thử FAT 3 / SAT-12 của hồ sơ Codex 04 | `thiet-ke\NGU-NGHIA.md` + bảng truy vết | AP0 (song song) | **G0b** — chủ máy duyệt | M |
| **AP1** Styleguide + mockup | Qua UI/UX Pro Max: token, thang chữ, lưới 5.4, bộ icon. 6 mockup PIL tỉ lệ 1:1: màn vận hành chung (2 chế độ × nguồn thợ/tự động), cài đặt (màn 5), hồ sơ (màn 6), hộp xác nhận, cảnh báo. Kèm bảng kiểm Pre-Delivery §1–§3, bảng đo tương phản, bảng đo ô chạm. **Mọi chữ trên mockup lấy từ bảng AP0b.** | Styleguide + ảnh mockup | AP0, AP0b | **G1** — chủ máy duyệt hình | M |
| **AP2** Thư viện thành phần | `ui_kit`/`ui_parts` v2. `ui_guard` v2 có **danh sách đổi chức năng được phép** (R-MOD-01…08, R-SAF-04), khai báo trước theo `sid:nPartsID` + khoá/macro. Mọi thay đổi chức năng ngoài danh sách đều bị chặn. Guard v2 kiểm thêm: `BgColor` chữ mượt khớp nền, `FontSize` theo vai trò, màu trạng thái đúng bảng ánh xạ, khoá đổi chế độ, **ô chạm ≥ 70 px và khe ≥ 14 px**. Có test. | Mã + test | AP1 | **G2** — Codex review | M |
| **AP3** Màn vận hành chung | Gộp màn 2+3 theo R-MOD-01…08 và R-SAF-04 (macro nền, macro START, nút chế độ, điều hướng 1 → 2, xoá màn 3) và dựng màn 2 mới. Thử 13 kịch bản C.6 trên mô phỏng có board ảo. | Bản v28 đợt 1 + biên bản thử | AP2 | **G3** | L |
| **AP4** 20 màn còn lại | Theo đợt: cấu hình (5/24/25/9/30) · hồ sơ (6/12/13/19) · nhật ký (10/23) · popup (8/11/14/15/16/17/18/20) · màn 1. Kèm R-ALM-04: đủ chữ cho mọi mã firmware. | Bản v28 đầy đủ (21 màn) | AP3 | **G4** | L |
| AP4b (v28.1 — D5) | Cảnh báo theo EN 62682: phân mức, câu 3 phần, trạng thái chưa/đã xác nhận. Đọc nguồn firmware cho từng alarm. | Danh sách alarm mới | v28 xong + lệnh | Riêng | M |
| AP5 (sau v28 — D6) | Đồ thị nâng cao: đường nền hồ sơ, chú thích mốc, dải pha. Cần firmware. | Đề xuất + bản thử | v28 xong + lệnh sửa firmware | Riêng | L |
| **AP6** Kiểm chứng + thẩm định | P01–P24 (mục 8). Thử với 1–2 thợ rang (P14) và 3–5 người mới (P17) — D2. | Biên bản kiểm | AP4 | **G5** | M |
| **AP7** Phát hành | Gói phát hành đồng bộ: file `.dpa` + SHA-256 + phiên bản firmware tối thiểu (mục 7.2) · `v28_THAY-DOI.md` · styleguide · **trang manual đổi theo màn mới** · **tờ hướng dẫn 1 trang cho thợ** (màu "đang chạy" đổi, hai màn gộp một) · **hướng dẫn hoàn tác theo bộ** (HMI + firmware + tham số) · **mục cập nhật đánh giá rủi ro** · cập nhật skill `dopsoft-dpa`. Nạp panel thật chỉ khi có lệnh. | Bộ phát hành | AP6 | **Nghiệm thu** | S |

**Các cổng:**

| Cổng | Nội dung duyệt |
|---|---|
| G0 | 15 biên bản khả thi; chọn phương án cho các mục 🔷 |
| G0-P | Chỉ khi có lệnh AP0-P: số đo trên panel thật; quyết bật/tắt nhóm làm mượt |
| G0b | Bảng nghĩa lệnh, từ điển số liệu, quy tắc nguồn từng cơ cấu, nhãn song ngữ, truy vết yêu cầu khách |
| G1 | Mockup + token — chỗ chủ máy chốt "nhìn" |
| G2 | Codex review thư viện + bộ gác |
| G3 | Màn vận hành chung trên mô phỏng (EN/VI, hai chế độ, 13 kịch bản) |
| G4 | Đủ 21 màn trên mô phỏng |
| G5 | Panel thật, chỉ khi có lệnh: hiệu năng, màu 65k, đọc dưới ánh xưởng, thao tác đeo găng; thử với thợ và người mới |
| Nghiệm thu | Gói phát hành đủ thành phần; biên bản chủ máy ký |

### 7.1 Nối với kế hoạch FAT/SAT/phát hành của Codex (Rev 3, S-14)

Hồ sơ Codex `04_KeHoach_FAT_SAT_Va_PhatHanh.md` là kế hoạch giao máy cho khách Ba Lan. Kế hoạch v28 chỉ lo phần HMI và cấp đầu vào cho hồ sơ đó:

| Hồ sơ Codex 04 | Trong kế hoạch v28 |
|---|---|
| FAT 0 — kiểm soát tài liệu, đóng mốc gốc | Bước B0 + mốc gốc mã băm; R-QA-05 |
| FAT 3 — thử điện và điều khiển: chuyển trạng thái bằng mô phỏng, mất truyền thông, bật lại nguồn, quyền truy cập, đối chiếu nhãn HMI với thanh ghi | P09, P12, P16, P19, P20 ở mức E3; lặp lại trên máy là E5 |
| FAT 4 — tích hợp nguội: Charge/Drop/Cooling/Escape, tự xả khay, phát lại hồ sơ bằng mô phỏng | P12 + ca thử của FW-01 |
| HP-03 đóng băng thiết kế · HP-06 thử điện điều khiển · HP-09 bản ứng viên phát hành | G1 · G4/G5 · Nghiệm thu |
| §17 R0 chỉ trên bàn thử · R1 mẫu nội bộ · R2 thí điểm một máy | G0–G4 (mô phỏng) · G5 (panel/máy xưởng) · giao khách |
| §18 chuyển đổi tham số (`autoEscape` cho HMI cũ không có ô) | FW-01 mục 2; ghi chú phát hành AP7 |
| §19 hoàn tác: giao diện hoàn tác phải khớp nghĩa thanh ghi | Hướng dẫn hoàn tác theo bộ (AP7); ma trận 7.2 |
| SAT-12 (cảnh báo, mất truyền thông, bật lại nguồn) · SAT-13 (thợ của khách dùng thử) | P19–P21 · P14/P17 lặp tại chỗ khách |

### 7.2 Gói firmware và ma trận tương thích (Rev 3, S-13)

Hai gói firmware tách khỏi v28. Mỗi gói cần lệnh riêng; nạp board chỉ khi có lệnh.

| Gói | Nội dung | Điều kiện và cách kiểm |
|---|---|---|
| **FW-01** — khẩn (D16) | 1. Bộ lọc `sttIsOperatorVisible`: cho mã 413–421 lên HMI; kiểm thêm dải 45–50; soát hàng đợi 10 mã để mã ưu tiên không bị rơi (F-01). 2. Công tắc tự xả khay `$M53`: cờ `MACHINE_HAS_AUTO_ESCAPE_SWITCH` theo cấu hình máy có ô gạt; quy tắc cho HMI cũ (F-03). 3. Đưa bản sửa chiều khoá B2/B6 ngày 03/10 (đã có trong mã, chưa nạp) vào bản phát hành. 4. `enDebug = 0`. | Vào: lệnh "làm FW-01"; commit mốc gốc trước khi sửa (cần chủ máy đồng ý vì cây mã đang có thay đổi chưa commit). Kiểm: build + `/memory-check` + phát từng mã trên board ảo + HMIApp. |
| **FW-02** — đi cùng v28 (D11) | 1. Từ chối đổi chế độ khi `progStep > 0`, ghi trả `W40023`. 2. Nhịp tim board → HMI 1 Hz (R-SEM-07). 3. Báo nguồn trống và gió riêng (R-MOD-06). 4. Không huỷ mẻ/đổi chế độ chỉ vì thanh ghi HMI về mặc định sau khi panel khởi động lại (R-SAF-05). 5. Bỏ qua đổi ô hồ sơ khi mẻ đang chạy. 6. Sửa chú thích `CONTROL_NAVI_W`. | Vào: qua G0b + lệnh "làm FW-02". Thiết kế chi tiết viết sau AP0b. Kiểm như FW-01. |

| HMI | Firmware đang trên máy (bản 02/10, khoá B2/B6 sai chiều) | Firmware có FW-01 | Firmware có FW-01 + FW-02 |
|---|---|---|---|
| v26 / v27 | Hiện trạng | Dùng được; mã 413–421 hiện khi HMI có chữ cho mã đó | — |
| **v28** | **Không phát hành** — các nút khoá bằng B2 (lưu/chọn hồ sơ) chạy ngược | **Phát hành được**, kèm giới hạn ghi rõ: máy rảnh mà mất board thì chưa báo; chưa khoá ô ± trống/gió theo nguồn | Đầy đủ |

---
''')

# ---------------------------------------------------------------- 8. kiem
d.thay_khoi('## 8. Kế hoạch kiểm và nghiệm thu', '## 9. Rủi ro (FMEA rút gọn)', r'''## 8. Kế hoạch kiểm và nghiệm thu

| Mã | Kiểm gì | Công cụ | Đạt khi | Yêu cầu |
|---|---|---|---|---|
| P01 | Vân tay chức năng | `ui_guard2.py` | 0 vi phạm ngoài danh sách đổi chức năng đã duyệt | R-FN-01, R-SAF-02 |
| P02 | Cấu trúc file | `dpa_validate` | ok + đóng gói lại trùng byte | R-QA-01 |
| P03 | Biên dịch | `dia_compile_check.py` | 0 lỗi, không sập khi đóng | R-QA-01 |
| P04 | Tràn/đè/cắt chữ; đủ ngôn ngữ | `dpa_exact_lint` lang 0 + 1; lint ngôn ngữ | 0 lỗi X1–X10; 0 nhãn thiếu EN/VI | R-QA-02, R-QA-03, R-TXT-04 |
| P05 | Tương phản; phân biệt khi mù màu đỏ–lục | `ui_measure.py` trên ảnh runtime + mô phỏng mù màu | 100 % cặp đạt R-COL-04, ngoại lệ ghi rõ; đường đồ thị và đèn vẫn phân biệt được | R-COL-04, R-COL-05, R-COL-06 |
| P06 | Khử răng cưa; chữ đậm thật; nét icon | Đếm màu vùng chữ/góc; đo nét | ≥ 10 màu; 0 ô nền lệch; nét 2 ± 0,5 px | R-TXT-02, R-TXT-05, R-SHP-01, R-ICO-01 |
| P07 | Cỡ chữ theo vai trò | Quét `FontSize` | Đúng bảng 5.3; ngoại lệ có ABW | R-TXT-01 |
| P08 | Vùng chạm | Lint X6 ngưỡng 70/14 | ≥ 70 px, khe ≥ 14 px; ngoại lệ có ABW; không nơi nào < 44 px | R-NAV-04 |
| P09 | Chạm thử | `emu_tap` + đọc lại địa chỉ | 100 % nút ghi đúng địa chỉ; Nạp/Xả/Thoát khay đúng W40007/8/9 | R-FN-01, R-NAV-06, R-SAF-02, R-MOD-02 |
| P10 | Ma trận trạng thái | Chụp mọi State, EN + VI; đo nhấp nháy | Soát đạt; phần tử bị khoá có lý do bằng chữ; nhấp nháy cùng màu, ≤ 3 lần/giây | R-COL-03, R-COL-07, R-ICO-03, R-SEM-04, R-MOD-03 |
| P11 | Màu theo EN 60204-1 | Script đọc màu đèn/nút trạng thái + soát | Đúng bảng ánh xạ; không có đỏ ngoài lỗi/dừng/logo | R-COL-01, R-COL-02 |
| P12 | Kịch bản chế độ (C.6) | HMIApp + board ảo | 13/13 kịch bản đạt; kịch bản phụ thuộc FW-02 ghi "chờ FW-02" | R-MOD-01…08, R-SAF-04, R-SEM-01, R-SEM-06 |
| P13 | Hiệu năng và phản hồi chạm | Mô phỏng (tham khảo) + panel thật (G0-P, G5) | ≤ +20 % so với v27; mặt nút đổi ≤ 100 ms | R-FN-02, R-NAV-05 |
| P14 | Thử với thợ rang | 5 nhiệm vụ: đọc BT/ET trong 5 s từ 1,5 m · đổi gas · xả mẻ · xác nhận cảnh báo · mở hồ sơ. Thêm: đeo găng đang dùng ở xưởng, chạm mỗi ô dock 20 lần | Ghi thời gian và lỗi; 0 lần chạm nhầm ô khi đeo găng; chưa có người thử thì ghi "chưa xác nhận" | ISO 9241-11; R-NAV-04, R-TXT-01 |
| P15 | Review độc lập | Codex | Không còn lỗi chặn | Toàn bộ |
| P16 | Ngữ nghĩa | Đối chiếu bảng nghĩa lệnh/số liệu với mã firmware (có dẫn dòng) | 100 % nút/ô có nghĩa đã đối chiếu; ô chưa rõ ghi "chờ xác minh" | R-SEM-01…06, R-CUS-B6, R-CUS-Q01 |
| P17 | Người mới nhận đúng | 3–5 người chưa học máy chỉ ra hành động/trạng thái trên ảnh runtime | Nhận đúng ≥ 90 % | R-ICO-02, R-SEM-02, R-CUS-B5 |
| P18 | Mức bằng chứng | Soát báo cáo | Mọi kết quả ghi E0–E5; không gọi E3 là "đã kiểm trên panel" | R-QA-04 |
| P19 | Panel khởi động lại, mất truyền thông, bật lại nguồn | Tắt/bật HMIApp giữa mẻ với board ảo; tắt/bật board ảo; ghi W/B trước và sau | HMI không tự phát lệnh; không cơ cấu nào tự chạy lại; trạng thái màn khớp firmware; hành vi ghi thành bảng | R-SAF-05 |
| P20 | Dữ liệu đứng hình | Dừng board ảo khi máy rảnh và khi đang rang | Lớp "MẤT KẾT NỐI BOARD" hiện ≤ 3 s. Trước FW-02: chỉ kiểm lúc đồng hồ rang chạy, phần còn lại ghi "chờ FW-02" | R-SEM-07 |
| P21 | Đủ chữ cho mọi mã | Script đối chiếu mã firmware ↔ bảng chữ HMI; sau FW-01 phát từng mã ưu tiên trên board ảo | 0 mã thiếu chữ EN/VI; mã 413, 414, 417 hiện đúng | R-ALM-03, R-ALM-04, R-CUS-B4 |
| P22 | Tương thích và gói phát hành | Chạy v28 với firmware đã có FW-01; soát danh sách file + SHA-256 + hướng dẫn hoàn tác | Đúng ma trận 7.2; gói đủ thành phần | R-QA-05 |
| P23 | Không che thông tin quan trọng | Chụp mọi popup, hộp xác nhận, bàn phím số trên màn vận hành | BT, ET, đồng hồ mẻ, chế độ, huy hiệu cảnh báo còn thấy hoặc được lặp trong hộp | R-NAV-07 |
| P24 | Soát theo bảng kiểm (bốn mắt: Claude lập, Codex soát) | Bảng kiểm từng màn cho các yêu cầu kiểm bằng soát | Mọi dòng "đạt" hoặc có ABW | R-MOD-05, R-MOD-08, R-TXT-03, R-TXT-04, R-ICO-02, R-NAV-01…03, R-SAF-01, R-SAF-03, R-CHT-01, R-CUS-B6, R-CUS-B8, R-CUS-B10 |

### 8.1 Bảng truy vết yêu cầu → ca kiểm → cổng (Rev 3, S-08)

Mỗi yêu cầu phải có ít nhất một ca kiểm và một cổng nơi nó được kiểm lần đầu.

| Yêu cầu | Ca kiểm | Cổng đầu tiên |
|---|---|---|
| R-MOD-01 | P12 | G3 |
| R-MOD-02 | P12, P09 | G3 |
| R-MOD-03 | P10 | G3 |
| R-MOD-04 | P12 | G3 |
| R-MOD-05 | P24 | G3 |
| R-MOD-06 | P12 | G3 |
| R-MOD-07 | P12 | G3 |
| R-MOD-08 | P24, P12 | G3 |
| R-SEM-01 | P16, P12 | G0b |
| R-SEM-02 | P16, P17 | G0b |
| R-SEM-03 | P16 | G0b |
| R-SEM-04 | P10 | G3 |
| R-SEM-05 | P16 | G0b |
| R-SEM-06 | P16, P12 | G0b |
| R-SEM-07 | P20 | G3 (đủ sau FW-02) |
| R-COL-01 | P11 | G1 |
| R-COL-02 | P11 | G1 |
| R-COL-03 | P10 | G3 |
| R-COL-04 | P05 | G1 |
| R-COL-05 | P05 | G1 |
| R-COL-06 | P05 | G1 |
| R-COL-07 | P10 | G3 |
| R-TXT-01 | P07, P14 | G1 |
| R-TXT-02 | P06 | G3 |
| R-TXT-03 | P24 | G1 |
| R-TXT-04 | P24, P04 | G0b |
| R-TXT-05 | P06 | G0 (T-FONT) |
| R-SHP-01 | P06 | G3 |
| R-ICO-01 | P06 | G1 |
| R-ICO-02 | P24, P17 | G1 |
| R-ICO-03 | P10 | G3 |
| R-NAV-01 | P24 | G1 |
| R-NAV-02 | P24 | G1 |
| R-NAV-03 | P24 | G1 |
| R-NAV-04 | P08, P14 | G1 |
| R-NAV-05 | P13 | G3 |
| R-NAV-06 | P09 | G3 |
| R-NAV-07 | P23 | G3 |
| R-SAF-01 | P24 | G1 |
| R-SAF-02 | P01, P09 | G3 |
| R-SAF-03 | P24 | G0b |
| R-SAF-04 | P12 | G3 |
| R-SAF-05 | P19 | G3 |
| R-CHT-01 | P24 | G3 |
| R-CHT-02 | Ngoài v28 (AP5) | — |
| R-ALM-01, R-ALM-02 | Ngoài v28 (AP4b, v28.1) | — |
| R-ALM-03 | P21 | Sau FW-01 |
| R-ALM-04 | P21 | G4 |
| R-FN-01 | P01, P09 | G3 |
| R-FN-02 | P13 | G0-P, G5 |
| R-QA-01 | P02, P03 | G3 |
| R-QA-02 | P04 | G3 |
| R-QA-03 | P04 | G3 |
| R-QA-04 | P18 | Mọi cổng |
| R-QA-05 | P22 | G5 |
| R-CUS-B5 | P17 | G5 |
| R-CUS-B6 | P16, P24 | G0b |
| R-CUS-B7 | P09 | G3 |
| R-CUS-B8 | T-CURSOR, P24 | G0 |
| R-CUS-B10 | P24 | G4 |
| R-CUS-B4 | P21 | Sau FW-01 |
| R-CUS-B9 | Ngoài v28 (AP5) | — |
| R-CUS-Q01 | P16 | G0b |

---
''')

# ---------------------------------------------------------------- 9. FMEA
d.thay_khoi('## 9. Rủi ro (FMEA rút gọn)', '## 10. Việc chủ máy cần quyết', r'''## 9. Rủi ro (FMEA rút gọn)

S = mức nghiêm trọng, O = khả năng xảy ra, D = khả năng không phát hiện; thang 1–10. **AP** = mức ưu tiên hành động theo bảng AIAG-VDA 2019 (H cao · M vừa · L thấp), dùng để xếp thứ tự xử lý. RPN = S × O × D chỉ giữ để tham khảo (Rev 3, S-09). Bảng AP ghi theo trí nhớ của Claude; phải đối chiếu sổ tay trước khi đưa vào hồ sơ gửi khách.

| # | Rủi ro | Hậu quả | S | O | D | RPN | AP | Biện pháp |
|---|---|---|---|---|---|---|---|---|
| F1 | Panel thật (CPU ARM) vẽ chậm khi bật khử răng cưa/làm mượt/bóng trên ~1.200 phần tử | Số cập nhật trễ, chạm trễ | 7 | 4 | 6 | 168 | **M** | Thử sớm trên panel (AP0-P, D20) trước AP2; đo lại ở G5. Bật/tắt theo nhóm khoá để lùi nhanh. Không bật bóng đổ hàng loạt. |
| F2 | Màn 65.536 màu làm sọc dải chuyển sắc/độ trong/viền mượt | Xấu, khó đọc | 4 | 5 | 5 | 100 | L | Không dùng chuyển sắc; ít bậc màu; kiểm ảnh trên panel thật |
| F3 | Gộp màn 2/3 làm đổi hành vi START/khoá (macro nền đang dựa số màn) | AUTO không chạy được, hoặc chạy khi chưa nạp hồ sơ | 8 | 4 | 3 | 96 | **M** | Viết lại theo chế độ (C.5); thử 13 kịch bản C.6 với board ảo; Codex review |
| F4 | Đổi chế độ giữa mẻ (đang xảy ra được ở v27) | Hành vi xả/ghi log sai cho mẻ đang rang | 8 | 3 | 4 | 96 | L | R-MOD-04 khoá ở HMI bằng coil riêng, không phụ thuộc B2. FW-02 từ chối thêm ở firmware. |
| F5 | Mô phỏng khác panel (emulator báo DOP-110WS) | Lệch hiển thị | 5 | 3 | 5 | 75 | L | AP0-P và G5 trên panel thật |
| F6 | Trôi phạm vi sang firmware | Trễ tiến độ, rủi ro khi nạp | 6 | 4 | 3 | 72 | L | FW-01, FW-02, AP5 tách riêng, mỗi gói một lệnh |
| F7 | Chữ mượt sai `BgColor` (đã thấy ô màu lạ ở T1/T2) | Nhãn có hộp màu lạ | 5 | 6 | 2 | 60 | **M** | Kit tự tính nền theo thẻ bên dưới; `ui_guard2` chặn; lint ảnh |
| F8 | Đổi "ON đỏ" sang xanh lá làm thợ quen tay bỡ ngỡ | Nhầm trạng thái thời gian đầu | 4 | 5 | 3 | 60 | L | Tờ hướng dẫn 1 trang cho thợ (AP7); chữ ON/OFF luôn đi kèm |
| F9 | Font nhúng thiếu dấu tiếng Việt hoặc không chạy trên panel | Mất chữ | 6 | 3 | 3 | 54 | L | T-FONT kiểm đủ bộ ký tự VI (và Ba Lan) trên mô phỏng và panel |
| F10 | Khoá đặt sai vị trí làm DIAScreen sập (bài học khoá ảnh) | Mất phiên dựng | 5 | 3 | 2 | 30 | L | Chèn khoá đúng chỗ như cách Delta tự lưu (đã làm ở T1); `dia_compile_check` |
| F11 | Giao diện đẹp nhưng **sai nghĩa lệnh** (ví dụ gọi huỷ chương trình là "Dừng máy" trong khi gas có thể vẫn cháy) | Thợ hiểu sai hậu quả | 9 | 4 | 5 | 180 | **H** | AP0b + R-SEM-01; chưa chốt nghĩa thì chưa đổi nhãn |
| F12 | **Cảnh báo quan trọng không lên HMI** vì firmware lọc mã 413–421 (F-01, đã kiểm mã nguồn) | Không thấy báo cháy / cắt gas / kẹt cửa xả | 9 | 8 | 7 | 504 | **H** | FW-01 (D16, cần lệnh). R-ALM-04 bảo đảm HMI có chữ cho từng mã. v28 không tuyên bố hiển thị đủ cảnh báo khi chưa có FW-01. |
| F13 | Panel khởi động lại hoặc mất truyền thông giữa mẻ: firmware đọc START = 0 và chế độ = 0 (Rev 3, S-06) | Mẻ bị huỷ, chế độ đổi, gas bị cắt giữa chừng | 7 | 3 | 7 | 147 | **M** | R-SAF-05; P19; C.6 #9; FW-02 mục 4 |
| F14 | Board ngừng gửi mà HMI vẫn hiện số cũ (Rev 3, S-05) | Thợ tin vào nhiệt độ sai | 9 | 3 | 8 | 216 | **H** | R-SEM-07; T-HB; P20; nhịp tim ở FW-02 |
| F15 | Ô chạm nhỏ hoặc khít làm bấm nhầm lệnh kề nhau (Xả ↔ Thoát khay) (Rev 3, S-01) | Xả sai lúc, mất mẻ | 7 | 4 | 4 | 112 | **M** | R-NAV-04 (70/14 px); giữ cơ chế xác nhận/giữ (R-SAF-02); P14 thử đeo găng |
| F16 | Tham số bảo vệ bị người không có quyền sửa (Rev 3, S-18) | Mất tác dụng ngưỡng bảo vệ | 8 | 3 | 6 | 144 | **M** | Kiểm kê ở AP0b; v28 ghi chú "Cần quyền dịch vụ"; gói quyền sau v28 làm nhóm bảo vệ trước (D17) |
| F17 | Hồ sơ mất hiệu lực giữa mẻ tự động (đổi ô hồ sơ, lỗi thẻ SD) (Rev 3, S-03) | v27: macro tự huỷ mẻ. v28: mẻ chạy tiếp theo dữ liệu đã nạp | 8 | 3 | 6 | 144 | **M** | R-MOD-07; C.6 #10; khoá chọn hồ sơ khi đang có mẻ (B2, cần FW-01); FW-02 mục 5; AP0b đọc `sdRead` |

---
''')

# ---------------------------------------------------------------- 10. quyet dinh
d.thay_khoi('## 10. Việc chủ máy cần quyết', '## 11. Hồ sơ và truy vết', r'''## 10. Sổ quyết định — đã chốt (Rev 3)

Chủ máy uỷ quyền cho Claude quyết ngày 04/10/2026 ("quyết giùm luôn đi") và duyệt cùng ngày ("bắt tay vào sửa đi, duyệt"). Lý do từng quyết định: [biên bản soát §3](SOAT-KE-HOACH-Rev2.md). Chủ máy đổi được bất kỳ quyết định nào trước cổng liên quan; sau cổng thì qua ĐNTĐ. **Quyết định không thay cho lệnh "làm".**

| # | Câu hỏi | Đã quyết |
|---|---|---|
| D1 | Màu "đang bật" | Xanh lá cho "đang chạy". Đỏ chỉ cho lỗi/nguy hiểm và lệnh dừng. Đỏ thương hiệu chỉ ở logo và màn 1 |
| D2 | Mức chuẩn cho v28 | Mức lõi + thử với người (P14, P17). Chỉ AP4b sang v28.1 |
| D3 | Lệnh máy ở đâu | Dock cố định ở thanh dưới; không dùng ngăn kéo |
| D4 | Chi tiết gộp màn | Xoá màn 3 ngay ở v28 (lùi bằng v27). Khoá "AUTO chưa nạp hồ sơ" ở mọi màn, kiểm lúc bấm START. Đảo/Làm nguội hiện ở cả hai chế độ, chỉ khoá kèm lý do nếu T-MODE cho thấy firmware ghi đè |
| D5 | Cảnh báo EN 62682 | AP4b để v28.1. Trong v28 bắt buộc R-ALM-04 |
| D6 | Đồ thị nâng cao | AP5 làm sau v28 |
| D7 | Ngôn ngữ thứ 3 | Không làm tiếng Đức. Khe 3 dành cho ngôn ngữ nước dùng máy (khách hiện tại: tiếng Ba Lan), dịch khi giao bản cho khách |
| D8 | Nền | `#DADDE1` + thẻ trắng; kiểm chói trên panel thật |
| D9 | Khoảng cách đọc | Đóng — gộp vào D13 (0,5 m thao tác; 1,5 m đứng nạp/xả; AP0b hỏi thợ để xác nhận) |
| D10 | 4 việc treo từ v27 | Nhấp nháy cùng màu, 1–2 lần/giây · vùng vẽ đồ thị bằng v27 (±1 %) · chữ trục cỡ 12 có biên bản ABW-01 · nghĩa nhãn tra firmware ở AP0b |
| D11 | Sửa firmware đi cùng v28 | Mở gói FW-02 (mục 7.2) |
| D12 | Thứ tự làm | Ngữ nghĩa trước: AP0b → G0b → AP1 |
| D13 | Cỡ số BT/ET | 48 đậm; lùi về 40 nếu lề chữ < 8 px; không dưới 40. Đồng hồ mẻ 32 |
| D14 | Header màn rang | Dải trạng thái 40 px ở góc trên phải, chỉ hiển thị, cùng vị trí trên mọi màn; không có header ngang toàn màn |
| D15 | Yêu cầu khách Ba Lan trong v28 | B5, B6, B7, B10; B8 nếu T-CURSOR đạt; B4 phần hiển thị; Q01 phần giải thích quyền điều khiển. B9 theo AP5 |
| D16 | Gói firmware khẩn | Mở gói FW-01 (mục 7.2). Ưu tiên cao nhất |
| D17 | Phân quyền | v28 chỉ ghi chú + kiểm kê tham số nhóm bảo vệ; gói quyền riêng sau v28 |
| D18 | Luật macro (mới) | Macro nền không tự ghi `W40001` · nút dừng mẻ luôn bấm được khi mẻ đang chạy · khoá đổi chế độ bằng coil riêng tính từ `W40001` |
| D19 | Ô chạm (mới) | ≥ 70 × 70 px, khe ≥ 14 px; ngoại lệ màn cài đặt/dịch vụ ≥ 56 px, khe ≥ 10 px, có biên bản ABW; không nơi nào < 44 px; không nút tròn |
| D20 | Thử sớm trên panel (mới) | Gói AP0-P sau G0, trước AP2; cần lệnh riêng |

---
''')

# ---------------------------------------------------------------- 11. ho so
d.chen_sau('  PHU-LUC-D_y-kien-Codex.md', '  SOAT-KE-HOACH-Rev2.md                 ← Rev 3: biên bản soát 26 điểm + sổ quyết định D1–D20')
d.chen_sau('| `codex_trich.py` |', '| `rev3_lib.py`, `sua_rev3_kehoach.py`, `sua_rev3_hoso_plc.py` | Các phép sửa Rev 2 → Rev 3 (mỗi phép sửa phải khớp đúng một vị trí) |')

d.luu()
