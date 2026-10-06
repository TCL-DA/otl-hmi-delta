# Kế hoạch nâng cấp giao diện HMI OTL-30A v27 → v28 — theo chuẩn Đức

| | |
|---|---|
| **Trạng thái** | **DỰ THẢO Rev 2 — CHỜ CHỦ MÁY DUYỆT.** Rev 2 đã tích hợp ý kiến Codex ([Phụ lục D](PHU-LUC-D_y-kien-Codex.md)). Chưa sửa file `.dpa` thật nào. Chỉ bắt tay nâng cấp khi chủ máy ra lệnh. |
| Ngày lập | 03/10/2026 |
| Vai trò | Lập: Claude · Soát độc lập (đề nghị): Codex · Duyệt: Thành |
| Nguồn đã đọc | Nguồn chức năng `OTL-30A-AI-1002-v26.dpa` (SHA-256 `7351ef51786ad029…`) · hiện trạng giao diện `OTL-30A-AI-1002-v27.dpa` (SHA-256 `801db5371e62a714…`) · firmware nhánh `feat/roast-lab-datasource` (`include/Modbus_Master.h`, `Program.h`, `AnalogConfig.h`, `Define.h`, `PC_Link.h`) · runtime `HMIApp.exe` DIAScreen 1.8 dòng 100 (SHA-256 `b13ad61ead3f9fec…`) · 49 ảnh tham chiếu `F:\Kho-anh\images-giao diện 30kg hiện đại` |
| Phụ lục | [A — Phân tích giao diện tham chiếu của Sáng](PHU-LUC-A_phan-tich-giao-dien-Sang.md) · [B — Năng lực Delta ở cấp binary và runtime](PHU-LUC-B_nang-luc-Delta-binary.md) · [C — Nguyên lý chế độ rang trong firmware và màn vận hành chung](PHU-LUC-C_che-do-rang-man-chung.md) · [D — Ý kiến Codex và cách tiếp nhận](PHU-LUC-D_y-kien-Codex.md) |
| Công cụ thiết kế | Skill **UI/UX Pro Max**, bắt buộc ở mọi bước thiết kế (lệnh chủ máy 03/10/2026) |

---

## 0. Tóm tắt điều hành

1. **v27 trông "thô" hơn bản của Sáng vì cài đặt, không phải vì Delta yếu.** Đo trên ảnh runtime:
   - chữ và số chỉ có **2 màu** (không khử răng cưa);
   - góc thẻ là bậc thang.

   Nguyên nhân là cả 225 khung thẻ đặt `antialiasing=0`, cả 393 chữ tĩnh đặt `SmoothFont=0`, và cấp project đặt `ElementSmoothFont=0`. Đã biên dịch thử bằng DIAScreen rồi chạy trên HMIApp thật: bật lên thì chữ/số đạt 17–46 màu, góc thẻ từ 4 lên 22 màu ([Phụ lục B](PHU-LUC-B_nang-luc-Delta-binary.md)).
2. **Số quan trọng quá nhỏ.** BT/ET đang ở cỡ 24 (chữ cao 3,7 mm), chỉ đạt ngưỡng đọc 16′ của EN ISO 9241-303 trong vòng 0,8 m. Đích: cỡ 48, đọc được tới 1,6 m.
3. **Bản của Sáng là Siemens WinCC Unified 1280×800, không phải Delta.** Trong 51 kỹ thuật giao diện của bản đó:

   | Delta làm được | Số kỹ thuật |
   |---|---|
   | Ngay bằng phần tử gốc, đã chứng minh | **31** |
   | Có sẵn trong binary, chưa chạy thử | **10** |
   | Làm bằng cách khác (ảnh, macro) | **7** |
   | Không làm được | **3** |

   Ba kỹ thuật không làm được là xuất Excel, hiệu ứng trượt/chuyển cảnh, và nền mờ kiểu kính.
4. **Đối chiếu chuẩn Đức lộ ra 5 điểm phải sửa** (có cả trong bộ màu đã duyệt lẫn trong bản của Sáng):
   - "ON = đỏ" trái EN 60204-1 §10.2.1/§10.3.2 và EN 60073, vì đỏ có nghĩa là nguy hiểm/khẩn cấp.
   - Nhiều cặp chữ/nền thấp hơn 4,5:1. Bản Sáng: chữ "KẾT THÚC MẺ" 2,31:1, dòng trạng thái đỏ trên header 1,47:1.
   - Cảnh báo không phân mức ưu tiên (EN 62682).
   - Có chỗ truyền thông tin chỉ bằng màu (EN 60073).
   - **Nút MANUAL/AUTO trên màn 2 không có khoá liên động**: đang rang vẫn đổi chế độ được, và firmware đổi `progStatus` ngay lập tức.
5. **Quy tắc mới của chủ máy: một màn vận hành chung cho rang thường và rang tự động.** Firmware chỉ có một trình tự mẻ; chế độ chỉ đổi người cầm gas/gió/trống. Kế hoạch:
   - gộp màn 2 và 3;
   - nút chế độ chỉ ghi W40023;
   - khác biệt hiển thị/khoá lấy từ trạng thái firmware báo về ([Phụ lục C](PHU-LUC-C_che-do-rang-man-chung.md)).
6. **Đề xuất 8 gói việc, 6 cổng duyệt (G0–G5).** AP0 (thử khả thi phần còn lại) và AP1 (mockup + bộ token qua UI/UX Pro Max) làm trước. Không đụng file thật cho tới khi qua G1.
7. **Cần chủ máy quyết 17 điểm** (mục 10). Quan trọng nhất:
   - D1: màu "đang bật";
   - D2: mức chuẩn cho v28;
   - D3: lệnh máy để ở dock hay ngăn kéo;
   - D4: chi tiết gộp màn;
   - D16: mở gói firmware khẩn — mã 413 "báo cháy" và các mã 414–421 đang bị firmware lọc, không lên HMI.
8. **Rev 2 — đã tham khảo Codex** ([Phụ lục D](PHU-LUC-D_y-kien-Codex.md)). Codex phản biện bản phân tích đầu của Claude và đã lập hồ sơ phản hồi khách Ba Lan. Những điểm tiếp nhận:
   - đổi thứ tự: **ngữ nghĩa trước, hình thức sau** (thêm gói AP0b);
   - nhóm yêu cầu R-SEM: nghĩa thật của nút dừng; lệnh khác phản hồi; mỗi số có tên, đơn vị, nguồn, quyền sửa;
   - đưa yêu cầu khách Ba Lan B5, B6, B7, B10 vào v28;
   - giữ màu kênh cho số BT/ET, với điều kiện đạt 4,5:1;
   - giữ ô ngưỡng DE/FCs tại chỗ;
   - header gọn;
   - thang bằng chứng E0–E5;
   - cập nhật phiên bản chuẩn.

   Claude đã tự kiểm lại các phát hiện firmware của Codex: **F-01** — bộ lọc `MachineStatus.h` chặn mã 413 "BÁO CHÁY", 414, 417 và các mã khác; **F-03** — công tắc `$M53` vô tác dụng do cờ ở `Config.h:610`.

---

## 1. Mục tiêu và phạm vi

### 1.1 Mục tiêu

Giao diện vận hành máy rang mà:

- đọc được số quan trọng từ chỗ đứng vận hành — kiểm bằng góc nhìn theo EN ISO 9241-303;
- mã màu và mã hình theo EN 60204-1 / EN 60073: mỗi màu một nghĩa cố định, không dùng màu đơn độc;
- **một màn vận hành cho cả hai chế độ**, chế độ luôn hiển thị, không đổi chế độ được giữa mẻ;
- một họ icon, một thang chữ, một lưới cho cả 22 màn; chữ và hình khử răng cưa;
- không đổi chức năng, ngoại trừ các điểm gộp màn đã liệt kê và được duyệt (mục 4.1).

### 1.2 Trong phạm vi

- 22 màn → bản `v28`. Dựng lại bằng chuỗi script `_script\ui_*.py` từ **nguồn chức năng v26** (`OTL-30A-AI-1002-v26.dpa`, SHA-256 `7351ef51786ad029…`), không sửa tay. Đây cũng là chuỗi đã sinh ra v27 (`ui_g1` + `ui_g2` đợt A–E); v27 chỉ dùng làm mốc so sánh hiện trạng.
- Bộ token, thang chữ, lưới, bộ icon, thư viện thành phần (`_script\ui_*.py`).
- Gộp màn 2/3: thay đổi chức năng HMI **có kiểm soát** (macro nền, macro START, nút chế độ, nút điều hướng).
- Tài liệu: styleguide, biên bản thử, `v28_THAY-DOI.md`, cập nhật skill `dopsoft-dpa`.

### 1.3 Ngoài phạm vi — cần lệnh riêng

- Sửa firmware. Chỉ đề xuất, ở AP5 và mục C.7 của Phụ lục C.
- Nạp panel thật, nạp board thật.
- Nội dung câu cảnh báo (nguồn nằm ở firmware/alarm list): chỉ làm trong AP4b nếu chủ máy chọn.
- HMI WinCC của Sáng.

### 1.4 Nguyên tắc làm

- Thiết kế qua UI/UX Pro Max. Khi gợi ý của skill xung đột chuẩn máy công nghiệp thì **chuẩn máy thắng**, và ghi rõ lý do.
- **Một nguồn toạ độ/token** sinh cả mockup lẫn `.dpa` (cách đã làm khớp 56/56 khung ở màn 1 v19).
- Mỗi lần dựng lại đều đi từ nguồn v26, không chồng lên bản đã sửa. `ui_guard` (so v26 với bản ra) phải 0 vi phạm, ngoài **danh sách đổi chức năng đã duyệt** (R-MOD), khai báo trước trong bộ gác v2.
- Mọi con số trong bộ tài liệu này sinh từ script trong `script\`, chạy lại được (mục 11).

---

## 2. Hiện trạng đo được

Chi tiết và cách đo: Phụ lục A, Phụ lục B. Cột "Sáng" là số đo trên 1280×800; số trong ngoặc là quy về 1024×600 theo hệ số ×0,78.

| Hạng mục | v27 (ảnh runtime HMIApp) | Sáng (WinCC) | Đích v28 |
|---|---|---|---|
| Khử răng cưa chữ/số | **Không** (2 màu/vùng chữ) | Có (ClearType) | Có — ≥ 10 màu/vùng chữ |
| Góc thẻ | Bo 3–10 px, răng cưa (4 màu ở góc) | Bo ~6 px, mịn | Bo 8 px, mịn |
| Số BT/ET | Cỡ 24 → chữ cao 3,7 mm | ~56 px (≈ 44) | **Cỡ 48** → 7,4 mm, đọc 16′ tới 1,6 m |
| Nhãn | Cỡ 14 → 14,9′ ở 0,5 m (dưới 16′) | ~15 (≈ 12) | ≥ cỡ 16 → 17′ ở 0,5 m |
| Icon | 31–84 px; nét 1–8 px lẫn lộn; đen đặc; phủ mực 0,20–0,33; 3 họ | 22–28 px; nét 1–2 px; xám; phủ mực 0,09–0,21; 1 họ + icon thiết bị | 24/28/40 px, nét 2 px, 1 họ |
| Chữ chính | #141414 (15,8:1); nhãn #4A4F55 (7,1:1) | Một màu xám #5A656B cho cả nhãn lẫn số (6,0:1) | Số #1B1F24 (16,6:1), nhãn #474D55 (8,5:1) |
| Màu gắn vào con số | BT #0000FF, ET #FF0000 (3,44:1), trống xanh lá, gas #FF0080 (3,77:1) | Số trung tính; màu chỉ ở đường đồ thị | Số trung tính; màu chỉ ở chấm chú giải và đường đồ thị |
| Nền / thẻ | #C9CCD0 / #ECEEEF, viền #6E7378 1–2 px | #F5F6F8 / #FFFFFF, viền #E1E3E6 1 px | Đề xuất #DADDE1 / #FFFFFF (D8) |
| Dải đầu trang | Không có | Có, 62 px (≈ 48) | Có, 40 px |
| Điều hướng và lệnh máy | Chung 1 hàng 10 nút 91×88, cùng kiểu | Tách: 4 tab trái / 3 tác vụ phải / lệnh máy trong ngăn kéo | Tách vùng + khác hình dạng (D3) |
| Chế độ rang | 2 màn (2 = MANUAL, 3 = AUTO); nút chế độ màn 2 không khoá giữa mẻ | Chế độ ghi trên header | **1 màn**; chế độ trên header; khoá đổi giữa mẻ |
| Đồ thị | 768×426 (71 % cao); nền xám chuyển sắc; không chú thích mốc | 46 % cao; nền trắng; có chú thích mốc + đường nền | ~69 % cao; nền trắng; lưới nhạt; mốc/đường nền nếu làm AP5 |
| Cảnh báo | Bảng 11.1, chưa phân mức | Tô đỏ cả hàng, không phân mức (2,6:1) | 3 mức theo EN 62682 (D5) |

---

## 3. Cơ sở chuẩn

| Chuẩn | Điều khoản dùng | Áp vào HMI này | Tính chất |
|---|---|---|---|
| Chỉ thị Máy 2006/42/EC; từ **20/01/2027** thay bằng Quy định (EU) 2023/1230 | Phụ lục I §1.2.2 (thiết bị điều khiển); §1.7.1, §1.7.1.1 (thông tin, thiết bị hiển thị) | Nút rõ ràng, nhận biết được, có ký hiệu. Nút nhiều chức năng phải hiển thị rõ tác dụng và có xác nhận khi cần. Thông tin "rõ ràng, dễ hiểu, không quá tải". Màn hiển thị "dễ hiểu, dễ dùng". | Bắt buộc với máy bán vào EU |
| EN 60204-1 (IEC 60204-1) | §10.2.1 màu nút bấm; §10.3 đèn và màn hiển thị, Bảng 4 | Đỏ = khẩn cấp/nguy hiểm · vàng = bất thường · xanh dương = bắt buộc thao tác · xanh lá = bình thường · trắng/xám/đen = trung tính. Nút START/ON **không được đỏ**. Nút bật/tắt luân phiên dùng trắng/xám/đen. | Bắt buộc với nút/đèn. Áp dụng tương ứng cho phần tử trên màn hình (§10.3 bao gồm màn hiển thị) |
| EN 60073 (IEC 60073) | Nguyên tắc mã hoá | Không truyền nghĩa chỉ bằng màu; thêm hình, chữ hoặc vị trí. Nhấp nháy dùng để thu hút chú ý. | Viện dẫn từ EN 60204-1 |
| EN 61310-1 | Tín hiệu nhìn, nghe | Thứ bậc tín hiệu, nhấp nháy, âm báo | Tham chiếu |
| EN ISO 9241-110 | 7 nguyên tắc tương tác | Phù hợp nhiệm vụ · tự mô tả · đúng kỳ vọng · dễ học · kiểm soát được · chịu lỗi thao tác · gắn kết người dùng | Chuẩn công thái học (khuyến nghị) |
| EN ISO 9241-112 / -125 | Trình bày thông tin; trình bày trực quan | Dễ phát hiện, không phân tâm, phân biệt được, súc tích, nhất quán; màu, tương phản, cỡ chữ | Khuyến nghị |
| EN ISO 9241-303 | Yêu cầu màn hình điện tử | Chữ cao tối thiểu **16′** góc nhìn, nên **20′–22′** | Dùng làm tiêu chí đo (mục 5.3) |
| VDI/VDE 3850 Blatt 1, Blatt 3 | Giao diện máy dễ dùng; hội thoại trên màn cảm ứng | Vùng chạm, phản hồi khi chạm, cấu trúc điều hướng | Hướng dẫn kỹ thuật Đức |
| VDI 3699 Blatt 3 / 4 / 5 | Sơ đồ quy trình / đồ thị / thông báo | Sơ đồ máy, đồ thị rang, cảnh báo | Hướng dẫn kỹ thuật Đức |
| EN 62682 (IEC 62682) | Quản lý cảnh báo | Ít mức ưu tiên; trạng thái chưa/đã xác nhận; câu cảnh báo nêu nguyên nhân – hậu quả – cách xử lý | Khuyến nghị |
| ISO 3864-2, EN ISO 7010 | Nhãn và ký hiệu cảnh báo | Câu 3 phần (nguy hiểm → hậu quả → cách tránh) như manual đã duyệt; tam giác vàng-đen | Thống nhất với manual |
| EN ISO 13850, EN ISO 13849-1, EN ISO 13577-2 (thay EN 746-2) | Dừng khẩn cấp; an toàn chức năng; hệ đốt | **HMI không phải chức năng an toàn.** Không nút nào trên màn hình mang hình thức dừng khẩn cấp. Giám sát lửa nằm ở bộ điều khiển đốt. | Ranh giới bắt buộc |
| EN ISO 12100; EN ISO 14118 | Đánh giá rủi ro; ngăn khởi động bất ngờ | Lời nhắc trên màn không thay biện pháp thiết kế. Khôi phục điện/truyền thông không được tự phát lại lệnh mở cửa đang treo. | Cơ sở đánh giá rủi ro (Rev 2, theo Codex) |
| NAMUR NE 107 | Trạng thái thiết bị | 4 trạng thái (hỏng / kiểm tra chức năng / ngoài thông số / cần bảo trì) cho màn bảo trì sau này | Tuỳ chọn |
| VDI 2519 Blatt 1, V-Modell XT, FMEA (AIAG-VDA) | Quy trình | Lasten-/Pflichtenheft, cổng nghiệm thu, phân tích rủi ro | Khung quy trình của tài liệu này |
| Thước đối chiếu (không bắt buộc) | WCAG 2.2 AA (qua EN 301 549); ISA-101.01 | 4,5:1 cho chữ thường; 3:1 cho chữ lớn và viền phần tử thao tác. HMI nền xám, màu chỉ cho bất thường. | Thước đo tương phản |

**Phiên bản chuẩn (Rev 2):** theo Codex dẫn nguồn DIN Media / EUR-Lex; Claude chưa tự mở các trang nguồn.

| Chuẩn | Phiên bản |
|---|---|
| DIN EN 60204-1 | 2026-06 (thay 2019-06) |
| DIN EN ISO 13849-1 | 2023-12 |
| DIN EN ISO 9241-110 | 2020-10 |
| DIN EN IEC 62682 | 2023-12 |
| DIN EN ISO 13850 | 2016-05 |
| DIN EN ISO 14118 | 2018-07 |
| DIN EN ISO 12100 | 2011-03 |
| DIN EN ISO 13577-2 | 2024-09 (thay DIN EN 746-2:2011-02) |

Phải kiểm lại phiên bản được áp dụng hài hoà vào ngày đưa máy ra thị trường khi lập hồ sơ CE. Hồ sơ này không phải chứng nhận.

---

## 4. Bảng yêu cầu (Pflichtenheft)

Cách kiểm: **I** soát · **A** phân tích/đo bằng script · **T** chạy thử trên mô phỏng HMIApp (có board ảo khi cần) · **D** trình diễn cho chủ máy.

### 4.1 Chế độ rang và màn vận hành chung

Quy tắc chủ máy 03/10/2026; nguyên lý ở Phụ lục C.

| Mã | Yêu cầu | Căn cứ | Tiêu chí nghiệm thu | Kiểm |
|---|---|---|---|---|
| R-MOD-01 | Một màn vận hành duy nhất (SID 2) cho rang thường và rang tự động. Màn 3 không còn đường vào. | Quy tắc chủ máy; ISO 9241-110 (đúng kỳ vọng, nhất quán) | `dpa_screen_refs(3)` = 0 tham chiếu; chạm thử mọi đường vào | A, T |
| R-MOD-02 | Nút chế độ chỉ ghi `W40023` (0/1). Không mở màn khác. Phản hồi tại chỗ (chip chế độ đổi, popup 17/18 giữ nguyên). | `Modbus_Master.h:671-679` | Chạm → đọc lại `W40023` và `progStatus` trên board ảo | T |
| R-MOD-03 | Chế độ hiện thường trực trên header bằng chữ + ký hiệu + hình dạng chip, không chỉ bằng màu: "RANG THƯỜNG" / "RANG TỰ ĐỘNG". | EN 60073; ISO 9241-110 tự mô tả | Ảnh runtime ở cả 2 giá trị W40023, EN và VI | T |
| R-MOD-04 | **Khoá đổi chế độ khi đang có mẻ** (START = 1), hiện biển cấm như nút màn 1 (bit B2). Khoá này không được ảnh hưởng tới dừng khẩn cấp phần cứng. | Chỉ thị Máy §1.2.2; ISO 9241-110 chịu lỗi; phát hiện F-05 | START = 1 → chạm nút chế độ thì `W40023` không đổi | T |
| R-MOD-05 | Phần tử phụ thuộc chế độ dùng **trạng thái** (bit B5/B8 = AUTO; nguồn điều khiển `W40015`), không dùng số màn. | Nguyên lý firmware | Soát `InterLockVar`/`VisibleVar` toàn màn 2 | A |
| R-MOD-06 | Ô ± gas/gió/trống/chân không: khi nguồn = tự động (`W40015` = 2) thì khoá có biển cấm và hiện nhãn "TỰ ĐỘNG"; khi nguồn = thợ thì mở. Giá trị thực (%) luôn hiện cạnh giá trị cài. | `AnalogConfig.h:313-374` | Ma trận nguồn 0/1/2 × 2 chế độ | T |
| R-MOD-07 | Viết lại macro nền: logic khoá START hiện dựa `W40022 == 2` (số màn) → chuyển sang dựa chế độ + `W40119` (`FA_SUC`). **Giữ nguyên hành vi:** AUTO mà hồ sơ chưa nạp thành công thì START tắt và bị khoá. | Macro nền v27 dòng 7–30 | Kịch bản C.6 trên mô phỏng có board ảo | T |
| R-MOD-08 | Không đổi số các màn hồ sơ 6/12/13 (firmware đọc SD theo `SCRNUM`). | `Program.h:487` | `dpa_screens` | A |

### 4.1b Ngữ nghĩa lệnh, trạng thái và số liệu

Thêm ở Rev 2 theo Codex; Claude đã kiểm lại phần firmware.

| Mã | Yêu cầu | Căn cứ | Tiêu chí nghiệm thu | Kiểm |
|---|---|---|---|---|
| R-SEM-01 | Nút dừng/huỷ/kết thúc ghi **đúng tác dụng firmware**: huỷ chương trình chỉ cắt gas khi bật Auto-off (`autoOff_R`), rồi trả quyền gas/gió/trống về thủ công. Hộp xác nhận nêu hậu quả thật. Chưa chốt nghĩa thì chưa đổi nhãn. | `Program.h:2316-2351`; Chỉ thị Máy §1.2.2 | Bảng nghĩa lệnh có dẫn dòng mã; thử `autoOff` = 0 và 1 trên board ảo | A, T |
| R-SEM-02 | **Lệnh ≠ phản hồi.** Nút theo bit lệnh ghi "Lệnh bật / Lệnh mở". Chỉ ghi "Có lửa", "Đã mở", "Đã đóng" khi có tín hiệu phản hồi đã xác minh (lửa: `gasSignal`; cửa: hiện chưa có cảm biến). | `IOConfig.h` | Bảng lệnh/phản hồi; soát chữ mọi State | I |
| R-SEM-03 | Mỗi số trên màn có **tên, đơn vị, nguồn, quyền sửa**. Cặp giá trị dùng nhãn Thực tế · Cài đặt · Ngưỡng · Đã ghi nhận. %, Hz, Pa, rpm không dùng lẫn nhau. | Codex C6; hồ sơ Codex 02 §7 | Từ điển số liệu (AP0b) | I |
| R-SEM-04 | Phần tử bị khoá/làm mờ phải nêu **lý do bằng chữ**: chưa tới · không áp dụng · bị khoá · mất dữ liệu · cần quyền dịch vụ · firmware không hỗ trợ. | Codex C13; hồ sơ 03 UI-P-09 | Ma trận trạng thái | T |
| R-SEM-05 | Tiến trình chỉ dựng từ **trạng thái bền vững** do firmware báo (`progStep`, `coolStep`, `abStep`, loader). Tách luồng "Trong trống / Khay nguội / Tách đá". Không suy từ luồng mã `STT_W`. TP ước lượng phải khác TP phát hiện. | `MachineStatus.h` (hàng đợi 10, lọc mã); hồ sơ 02 §10 | Soát nguồn tín hiệu từng ô tiến trình | A |
| R-SEM-06 | **Quyền điều khiển từng cơ cấu** hiện bằng chữ: Gas (Thợ · PC · Hồ sơ + bù BT · Làm nóng), Gió (% · Áp hút), Trống. **Không hiện "Điều khiển RoR"** (firmware không có vòng RoR đang chạy). | `AnalogConfig.h:313-374`; hồ sơ 02 §4, §9 | Soát; thử nguồn 0/1/2 | T |

### 4.2 Màu và mã hoá

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-COL-01 | Màu trạng thái theo Bảng 4: đỏ = lỗi/nguy hiểm/dừng · vàng = bất thường · xanh lá = đang chạy bình thường · xanh dương = cần thao tác · trắng/xám/đen = trung tính. **Không dùng đỏ cho "đang bật".** | EN 60204-1 §10.3.2 | Bảng ánh xạ trạng thái → màu; soát 100 % đèn/nút trạng thái | I, A |
| R-COL-02 | Mặt nút START/ON không đỏ. Nút bật/tắt luân phiên màu trung tính. Trạng thái hiện bằng đèn/viên màu + chữ trên nút. | EN 60204-1 §10.2.1 | Soát | I |
| R-COL-03 | Mỗi trạng thái có chữ hoặc ký hiệu khác hình đi kèm màu. | EN 60073; UI/UX Pro Max `color-not-only` | Ma trận State | I, T |
| R-COL-04 | Tương phản chữ thường ≥ 4,5:1; chữ lớn (≥ cỡ 24, hoặc ≥ 19 đậm) ≥ 3:1; viền phần tử thao tác ≥ 3:1 với nền. | ISO 9241-125; đối chiếu WCAG 1.4.3 / 1.4.11 | Script đo trên ảnh runtime, 100 % cặp | A |
| R-COL-05 | Số BT/ET **được mang màu kênh** để nối với đường đồ thị, với điều kiện có nhãn chữ và đạt ≥ 4,5:1 (dùng tông đậm, ví dụ đỏ `#C62828`, xanh `#1565C0`). Các số khác màu trung tính. (Rev 2, Codex C8) | EN 60073; Codex C8 | Đo tương phản | A |
| R-COL-06 | Đường đồ thị phân biệt được với người mù màu đỏ–lục (khác cả độ sáng/kiểu nét). Đường nền vẽ nhạt hoặc nét đứt. | VDI 3699-4; UI/UX Pro Max `color-guidance` | Mô phỏng mù màu trên ảnh | A |
| R-COL-07 | Nhấp nháy chỉ cho tình trạng cần chú ý. Không đảo sang màu khác nghĩa (hiện đang đỏ ↔ xanh lơ). Tối đa 3 lần/giây. | EN 60073 / 61310-1; WCAG 2.3.1 | Đo trên runtime nhiều khung | T |

### 4.3 Chữ và số

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-TXT-01 | Cỡ chữ theo góc nhìn (bảng 5.3): nhãn/nút ≥ cỡ 16; **BT, ET, thời gian rang ≥ cỡ 48**. Ngoại lệ duy nhất: chữ trục đồ thị cỡ 12 (giới hạn phần tử). | EN ISO 9241-303 | Quét `FontSize` theo vai trò | A |
| R-TXT-02 | Khử răng cưa: `ElementSmoothFont=1`; mọi Text 10.6 `SmoothFont=1` với `BgColor` = đúng màu nền ngay dưới. | Thử T2/T3 (Phụ lục B) | ≥ 10 màu/vùng chữ; 0 ô nền lệch màu | A, T |
| R-TXT-03 | Thứ bậc: giá trị thực > giá trị cài > nhãn. Mỗi giá trị có nhãn riêng (Thực tế / Cài đặt / Ngưỡng / Đã ghi nhận) — **không dùng dạng "/ 215,0" không chú thích** (Rev 2, Codex C6). | ISO 9241-112; Codex C6 | Soát | I |
| R-TXT-04 | Nhãn EN/VI rõ nghĩa, đơn vị trong ngoặc; ô nhập ghi khoảng cho phép. Nghĩa thanh ghi tra nguồn, không đoán. | Quy tắc chủ máy 01/10 | Lint ngôn ngữ; bảng nguồn nhãn | A |
| R-TXT-05 | Chữ đậm chỉ dùng các cỡ đã đo là đậm thật (16/18/24/28/32). Cỡ 40/48 phải thử ở AP0. | Luật đo v27 | Ảnh runtime | T |

### 4.4 Hình và icon

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-SHP-01 | Thẻ bo 8 px, nút bo 6 px, `antialiasing=1`. | Thử T1 | Đếm màu ở góc ≥ 10 | A |
| R-ICO-01 | Một họ icon nét: lưới 24, nét 2 px đầu tròn, một màu mực. Cỡ 24 (thẻ), 28 (điều hướng), 40 (ô thiết bị). Icon thiết bị tự vẽ cùng nét. | UI/UX Pro Max `icon-style-consistent`; Sáng | Đo nét 2 ± 0,5 px; phủ mực 0,12–0,25 | A |
| R-ICO-02 | Điều hướng và lệnh máy luôn có nhãn chữ đi kèm icon. | UI/UX Pro Max `nav-label-icon`; Chỉ thị Máy §1.2.2 | Soát | I |
| R-ICO-03 | Trạng thái thể hiện bằng nền ô/viền/đèn, không đổi hình icon giữa các State (trừ ngọn lửa tắt/cháy). | Nhất quán | So ảnh các State | T |

### 4.5 Điều hướng và lệnh máy

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-NAV-01 | Khung 3 tầng cố định trên mọi màn chính: header trạng thái 40 px, thân màn, thanh dưới. | Sáng; ISO 9241-110 | Soát lưới | A |
| R-NAV-02 | Tách điều hướng và lệnh máy: khác vùng, khác hình dạng (tab viền ↔ ô lệnh có đèn), khe ≥ 16 px hoặc có vạch chia. | VDI/VDE 3850; UI/UX Pro Max `destructive-nav-separation`, `nav-hierarchy` | Soát | I |
| R-NAV-03 | Điều hướng cấp 1 tối đa 5 mục; mục đang mở được đánh dấu (nền + chữ đậm). | UI/UX Pro Max `bottom-nav-limit`, `nav-state-active` | Soát | I |
| R-NAV-04 | Vùng chạm ≥ 44×44 px (9,5 mm), khe ≥ 8 px (1,7 mm). Ô lệnh máy cao ≥ 64 px (13,8 mm) để thao tác đeo găng. Các số px này là **mục tiêu thiết kế của dự án**, không phải tuyên bố đạt chuẩn; kích thước thật thử đeo găng ở G5. (Rev 2, Codex C10) | VDI/VDE 3850-3; UI/UX Pro Max | `dpa_exact_lint` X6 + thử găng ở G5 | A, T |
| R-NAV-05 | Mặt nút đổi ngay khi nhấn (≤ 100 ms). | ISO 9241-110 | Quan sát mô phỏng; đo ở G5 | T |
| R-NAV-06 | **Lệnh xếp theo dòng vật liệu** (khách Ba Lan B7): Nạp → Mở cửa trống (Drop) → Mở cửa xả khay (Escape). Giữ nguyên W40007/W40008/W40009; ảnh và State đi cùng đúng nút. (Rev 2) | Hồ sơ Codex 03 REQ-04 | Chạm + đọc lại địa chỉ từng nút | T |

### 4.6 An toàn và xác nhận

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-SAF-01 | Không phần tử màn hình nào trông giống dừng khẩn cấp (đỏ trên nền vàng, hình nấm). "Kết thúc mẻ"/"Dừng" là dừng vận hành. | EN ISO 13850; EN 60204-1 | Soát | I |
| R-SAF-02 | Lệnh có hậu quả (xả, nạp, dừng mẻ, xoá hồ sơ, dò PID) **giữ nguyên** cơ chế xác nhận/giữ hiện có; chỉ đồng bộ hình thức. Hộp xác nhận: tiêu đề là câu hỏi → hậu quả → nút phụ bên trái, nút chính bên phải. | Chỉ thị Máy §1.2.2; ISO 9241-110 | Chạm thử; `ui_guard` | T |
| R-SAF-03 | Chữ cảnh báo/xác nhận viết 3 phần: tình trạng → hậu quả → cách xử lý (như manual đã duyệt). Nội dung lấy từ nguồn chứng minh, không đoán. | ISO 3864-2; EN 62682 | Soát chữ | I |

### 4.7 Đồ thị

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-CHT-01 | Nền trắng, lưới nhạt, trục có đơn vị, chú giải sát đồ thị, BT/ET nét đậm. | VDI 3699-4 | Ảnh runtime | T |
| R-CHT-02 | (Tuỳ chọn, AP5) Đường nền hồ sơ, chú thích mốc, dải pha rang. | Sáng; UI/UX Pro Max chart | Qua AP0 trước | T |

### 4.8 Cảnh báo (tuỳ chọn, AP4b)

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-ALM-01 | 3 mức ưu tiên, mỗi mức một ký hiệu khác hình. Không tô đỏ kín cả hàng. Cảnh báo chưa xác nhận: chỉ biểu tượng nhấp nháy. | EN 62682 | Soát | I, T |
| R-ALM-02 | Huy hiệu số cảnh báo đang có trên header/điều hướng. | Sáng | Chạy thử | T |
| R-ALM-03 | **Phụ thuộc firmware F-01:** mã 413–421 (gồm 413 báo cháy) đang bị bộ lọc `MachineStatus.h` chặn. Thiết kế đèn/huy hiệu/thông báo cảnh báo chỉ hoàn tất sau khi firmware được sửa (gói riêng, D16). v28 ghi rõ giới hạn này. (Rev 2) | `MachineStatus.h`; Codex C4 | Phát từng mã ưu tiên trên board ảo | T |

### 4.9 Chức năng và chất lượng

| Mã | Yêu cầu | Căn cứ | Tiêu chí | Kiểm |
|---|---|---|---|---|
| R-FN-01 | 0 thay đổi chức năng ngoài danh sách được duyệt (R-MOD-01…08). | `ui_guard` | 0 vi phạm | A |
| R-FN-02 | Thời gian vẽ màn và cập nhật số trên **panel thật** không tệ hơn v27 quá 20 %. Đo baseline v27 trước. | Rủi ro F1 | Đo ở G5 | T |
| R-QA-01 | DIAScreen biên dịch 0 lỗi, không sập khi đóng; `dpa_validate` ok; đóng gói lại trùng byte. | — | Log | A |
| R-QA-02 | `dpa_exact_lint` cả EN và VI: 0 lỗi X1–X10. | — | Log | A |
| R-QA-03 | VI và EN cùng phiên bản; nhãn mới đủ hai ngôn ngữ (D7: thêm tiếng Đức?). | — | Lint ngôn ngữ | A |
| R-QA-04 | Mọi kết quả ghi **mức bằng chứng E0–E5** (Phụ lục D). Chữ cách biên khung ≥ 8 px ngang, ≥ 4 px dọc. Kiểm chữ ở **mọi State**, không chỉ State 0 (giới hạn của `dpa_exact_lint`). (Rev 2) | Codex C16; hồ sơ 03 MEAS-005; reviewer Russell | Báo cáo + script | A |

### 4.10 Yêu cầu khách hàng — Lastenheft (khách Ba Lan)

Thêm ở Rev 2. Nguồn và phân tích: [Phụ lục D.3](PHU-LUC-D_y-kien-Codex.md) và hồ sơ Codex `03_DacTa_HMI_Va_TuongTac.md`. Phạm vi đưa vào v28 chờ D15.

| Mã | Nhu cầu khách | Yêu cầu v28 | Trong v28? |
|---|---|---|---|
| R-CUS-B5 | Người mới không hiểu icon | R-ICO-02, R-SEM-02, R-COL-04; kiểm bằng P17 | Có |
| R-CUS-B6 | Tên cài đặt khó hiểu | R-TXT-04 + dòng trợ giúp "tác động khi tăng/giảm"; nhãn chưa rõ nghĩa để "chờ xác minh" | Có |
| R-CUS-B7 | Drop/Escape ngược thứ tự | R-NAV-06 | Có |
| R-CUS-B8 | Giá trị con trỏ đồ thị đè số | Thử native T-CURSOR (AP0) → thẻ đọc riêng | Có nếu T-CURSOR đạt |
| R-CUS-B10 | Giới hạn thời gian khó hiểu | Tên "Thời gian mở cửa …", hiện dải min–max, trợ giúp hậu quả; không bỏ giới hạn | Có |
| R-CUS-B4 | Không tắt được tự xả khay | Ô "Chế độ xả khay" hiện trên màn vận hành; nếu firmware bỏ qua `$M53` thì ghi "Firmware không hỗ trợ" | Phần hiển thị: có. Chức năng: chờ firmware (F-03, D16) |
| R-CUS-B9 | Hồ sơ tham chiếu trên nền | Đường REF nét đứt, bật/tắt, căn tại Charge | Chờ AP5 (D6) |
| R-CUS-Q01 | Auto dùng gì, ai được chỉnh | R-SEM-06 + trang giải thích quyền điều khiển | Một phần |

---

## 5. Khái niệm thiết kế — qua UI/UX Pro Max (nháp, chốt ở G1)

### 5.1 UI/UX Pro Max đã chạy (03/10/2026) và cách dùng tiếp

| Lệnh | Kết quả | Dùng / không dùng |
|---|---|---|
| `--design-system "industrial HMI machine control panel touchscreen monitoring" --density 8` | Mẫu "Real-Time Monitoring". Bảng slate công nghiệp: primary `#334155`, secondary `#475569`, accent `#059669`, destructive `#DC2626`, nền `#F8FAFC`, viền `#E6E8EA`. Font Inter. Style gợi ý **Dark Mode (OLED)**. | **Dùng** hướng slate (khớp xám của Sáng). **Không dùng** nền tối: xưởng sáng; tông tối đã thử và hỏng (`dopsoft-dpa/references/chi-tiet-ky-thuat.md`); HP-HMI dùng nền sáng xám. |
| `--domain typography` | Cặp "Dashboard Data": Fira Sans (nhãn) + Fira Code (số) | Delta chắc chắn có Arial/Tahoma/Verdana/DeltaSans. Nhúng font riêng: thử ở AP0 (T-FONT). Không được thì dùng Arial (chữ số đều rộng). |
| `--domain color` | Slate + xanh kho; hoặc xám + cam an toàn `#EA580C` | Màu trạng thái theo EN 60204-1 (mục 5.2) |
| `--domain style` | Flat design (không bóng, viền 0–4 px, nét icon 1–2 px) + Executive dashboard (KPI 24–48 px, viền trái màu cho trạng thái) | Dùng |
| `--domain ux` | Vùng chạm 44 + khe 8 (High); không dùng màu đơn độc (High); tương phản 4,5:1 (High) | Thành R-NAV-04, R-COL-03, R-COL-04 |
| `--domain chart` | Giá trị hiện tại thành KPI lớn; lịch sử nhạt dần; điểm bất thường đánh dấu bằng hình + chữ | Thành R-CHT, R-TXT-01 |

**Ở AP1:** mỗi thành phần và mỗi mockup chạy `--domain` tương ứng trước khi vẽ. Trước G1 và trước phát hành, chạy checklist Pre-Delivery §1–§3 của skill (bảng kiểm nằm trong biên bản).

### 5.2 Bộ token màu đề xuất

Tương phản đo bằng công thức WCAG.

| Token | Hex | Vai trò | Tương phản |
|---|---|---|---|
| `page` | `#DADDE1` | Nền trang | Thẻ/nền 1,36:1 — phân vùng bằng viền + khoảng trống |
| `card` | `#FFFFFF` | Thẻ | — |
| `well` | `#EEF0F2` | Giếng số cài | `ink-2` trên `well`: 7,47:1 |
| `line-card` | `#B9BEC4` | Viền thẻ 1 px | Trang trí |
| `line-ctrl` | `#6E757D` | Viền nút, ô nhập | 4,66:1 với thẻ (≥ 3:1 ✓) |
| `ink` | `#1B1F24` | Số, tiêu đề | 16,56:1 |
| `ink-2` | `#474D55` | Nhãn | 8,53:1 |
| `muted` | `#6B7178` | Đơn vị, phụ chú | 4,93:1 trên thẻ ✓ · 3,62:1 trên nền trang (chỉ cho chữ lớn) |
| `header` | `#23272C` | Dải đầu trang | Chữ trắng 15,02:1 · phụ `#C9CED4` 9,49:1 |
| `state-fault` (đỏ) | `#C62828` | Lỗi / nguy hiểm / dừng | Chữ trắng 5,62:1 · đỏ trên thẻ 5,62:1 |
| `state-warn` (vàng) | `#F9A825` | Bất thường / cảnh báo | Chữ `ink` 8,40:1 |
| `state-run` (xanh lá) | `#2E7D32` | Đang chạy bình thường | Chữ trắng 5,13:1 |
| `state-act` (xanh dương) | `#1565C0` | Cần thao tác | Chữ trắng 5,75:1 |
| `brand` | Đỏ logo OTL | Chỉ cho vạch nhấn tiêu đề và logo; không mang nghĩa trạng thái | — |

Giữ tinh thần XÁM–ĐỎ–ĐEN chủ máy đã duyệt: xám là nền, đen là chữ và header, đỏ là nhấn thương hiệu và lỗi. Chỉ bỏ một điều: "đỏ = đang bật" (D1).

### 5.3 Thang chữ theo góc nhìn

Panel DOP-110CS 10,1″, 0,2162 mm/px; chiều cao chữ hoa Arial = 0,716 cỡ chữ.

| Cỡ | Cao chữ hoa | Góc nhìn ở 0,5 m | Góc nhìn ở 1,5 m | Đọc tới (16′ / 20′) | Dùng cho |
|---|---|---|---|---|---|
| 12 | 1,86 mm | 12,8′ | 4,3′ | 0,40 / 0,32 m | Trục đồ thị (ngoại lệ) |
| 16 | 2,48 mm | 17,0′ | 5,7′ | 0,53 / 0,43 m | Nhãn, đơn vị — **tối thiểu** |
| 18 | 2,79 mm | 19,2′ | 6,4′ | 0,60 / 0,48 m | Chữ trên nút |
| 24 | 3,71 mm | 25,5′ | 8,5′ | 0,80 / 0,64 m | Tiêu đề trang, số phụ |
| 32 | 4,95 mm | 34,1′ | 11,4′ | 1,06 / 0,85 m | Số trong thẻ, đồng hồ mẻ |
| 48 | 7,43 mm | 51,1′ | 17,0′ | 1,60 / 1,28 m | **BT, ET** — đọc từ chỗ đứng |
| 56 | 8,67 mm | 59,6′ | 19,9′ | 1,86 / 1,49 m | Tuỳ chọn cho BT nếu đủ chỗ |

Giả định khoảng cách: thao tác ở 0,5 m; đứng nạp/xả nhìn số ở 1,5 m. **Chủ máy xác nhận khoảng cách thực tế (D9).**

### 5.4 Lưới màn vận hành chung 1024×600

Đề xuất; chốt bằng mockup ở G1.

| Vùng | Toạ độ | Nội dung |
|---|---|---|
| Header | y 0–40 | **Rev 2 — bản gọn (D14):** chip chế độ (RANG THƯỜNG / RANG TỰ ĐỘNG) · nguồn điều khiển gas/gió · hồ sơ + mẻ x/y · huy hiệu cảnh báo. Ngày giờ và người dùng chuyển vào menu. |
| Dải mốc rang | y 48–96 | Charge · TP · DE · FCs · DEV · DROP. **Rev 2 (Codex C7):** ô ngưỡng DE/FCs **giữ tại chỗ**, gắn nhãn "Ngưỡng", hình ô nhập khác ô chỉ đọc; nhiệt và giờ khi sự kiện xảy ra ghi "Đã ghi nhận". |
| Đồ thị | x 8–744, y 104–520 | 736×416 ≈ 69 % chiều cao — đồ thị là trung tâm (VDI 3699-4) |
| Cột phải | x 752–1016 | Thẻ BT (PV cỡ 48 + RoR) · thẻ ET · thẻ trống/gió/gas (± 56×56, khoá khi nguồn tự động, % thực cạnh giá trị cài) · nhiệt nạp + START/STOP |
| Thanh dưới | y 528–592 | Trái: điều hướng 3–4 mục (Cài đặt · Hồ sơ · Cảnh báo/Nhật ký). Phải: **dock lệnh máy** xếp theo trình tự mẻ (Mồi lửa · Nạp · Xả · Thoát khay · Làm nguội · Đảo · Buồng đốt khói). Mỗi ô có đèn trạng thái + chữ. |

Kiểm chiều cao: 40 + 8 + 48 + 8 + 416 + 8 + 64 + 8 = 600 ✓. Kiểm chiều ngang thanh dưới: 3 × 96 + khe 16 + 7 × 88 + 9 khe × 8 = 992 ≤ 1008 ✓.

**Diện tích đồ thị (Rev 2, Codex C9):**

| Phương án | Kích thước | Diện tích | So với v27 |
|---|---|---|---|
| v26 | 825×480 | 396.000 px² | +21 % |
| v27 | 768×426 | 327.168 px² | — |
| Đề xuất có header gọn | 736×416 | 306.176 px² | −6,4 % |
| Đề xuất bỏ header | 736×464 | 341.504 px² | +4,4 % |

Chốt bằng mockup ở G1 (D14).

### 5.5 Icon

Theo R-ICO-01.

- **Nguồn:** Lucide (52 icon có sẵn ở `F:\Project\112_Quanly\mcp-dpa\assets\lucide`) cho icon chung. Icon thiết bị (lồng rang, phễu nạp, cửa xả, khay làm nguội, tay đảo, tách đá, buồng đốt khói, cyclone) vẽ lại trên cùng lưới và cùng nét.
- **Cách vẽ:** PIL ở 4×, thu nhỏ về cỡ đích. Mỗi icon có 2 bản màu: mực trung tính, và trắng trên nền trạng thái.
- **SVG:** dùng SVG gốc nếu thử T-SVG đạt.

### 5.6 Thành phần (ui_parts v2)

Header bar · chip chế độ · huy hiệu cảnh báo · tab điều hướng · ô lệnh máy (đèn + nhãn + icon + khoá liên động) · thẻ (tiêu đề + icon góc phải) · khối PV (PV / SP / RoR) · bộ ± (giá trị, bước, khoá khi tự động) · công tắc phân đoạn · công tắc gạt · hộp xác nhận 3 phần · viên trạng thái · mục chú giải · ô mốc rang.

---

## 6. Năng lực Delta

Tóm tắt; chi tiết và bằng chứng ở Phụ lục B.

- **Bằng chứng nhị phân** (HMIApp.exe, Qt 5.5.1 32-bit), trích từ bảng import và chỗ gọi hàm:
  - bo góc (`drawRoundedRect` 13 chỗ gọi, khoá `RoundRadius` và 4 khoá bo từng góc có bản động);
  - khử răng cưa (`setRenderHint(Antialiasing)` 59 chỗ gọi);
  - làm mượt chữ (`setStyleStrategy` NoAntialias/PreferAntialias);
  - độ trong (`setOpacity` 20 chỗ gọi);
  - bóng đổ (`QGraphicsDropShadowEffect`);
  - xoay (`rotate`);
  - chuyển sắc thẳng/toả/nón;
  - nét đứt và đầu nét tròn;
  - cung/quạt (`drawArc`/`drawPie`);
  - GIF (`QMovie`), SVG (`QSvgRenderer`), PDF (pdfium/poppler), Lua 5.3.6.
- **Không có** trong binary: làm mờ (blur), hiệu ứng chuyển màn, QtCharts, xuất .xlsx.
- **Đã chạy thử trên runtime thật** (bản sao v27, DIAScreen biên dịch, HMIApp chạy):
  - bo góc mịn ✓; chữ mượt ✓ (chữ tĩnh cần `BgColor` đúng nền); số/nút/trục mượt bằng một khoá project ✓;
  - bán trong suốt đúng phép trộn ✓; bóng đổ ✓; xoay 90° ✓ (bị cắt theo khung phần tử).
- **51 kỹ thuật của Sáng:** 31 làm ngay · 10 có trong binary chờ thử · 7 cách khác · 3 không làm được.

---

## 7. Gói việc và cổng duyệt (theo V-Modell)

| Gói | Nội dung | Đầu ra | Phụ thuộc | Cổng | Quy mô |
|---|---|---|---|---|---|
| **AP0** Thử khả thi | Trên bản sao: **T-SVG** (SVG trong Picture Bank có vẽ vector không) · **T-DASH** (nét đứt `LineStyle`) · **T-FONT** (nhúng TTF; dấu tiếng Việt; đậm ở cỡ 40/48) · **T-SCRIM** (màn phụ toàn màn + khung bán trong suốt làm mờ nền) · **T-POS** (toạ độ động theo địa chỉ) · **T-ARC** (Pie/Meter làm vòng đếm ngược) · **T-CURVE** (ẩn/hiện kênh `CtrlCurve`, đường nền) · **T-ALM** (cảnh báo nâng cao, mức ưu tiên) · **T-MODE** (khoá đổi chế độ khi START = 1; ẩn/hiện theo B5/B8; khoá theo `W40015`) · **T-USER** (địa chỉ tên người đăng nhập) · **T-PERF** (thời gian đổi màn v27 vs bản bật mượt, trên mô phỏng — chỉ tham khảo) · **T-CURSOR** (Rev 2: con trỏ đồ thị native — Monitoring Line / Write Address, theo quy trình 20 bước CURSOR-PROOF của Codex) | Biên bản từng thử nghiệm: mục tiêu, cách làm, ảnh runtime, kết luận | — | **G0** | M |
| **AP0b** Đặc tả ngữ nghĩa và hợp đồng HMI–firmware (Rev 2, theo Codex) | Từ firmware + hồ sơ Codex 01–03: (1) bảng nghĩa **mọi lệnh** (tác dụng thật, có/không phản hồi, xác nhận) — R-SEM-01/02; (2) từ điển **mọi số liệu** (tên, đơn vị, thang, nguồn, quyền sửa, hiệu lực ngay hay mẻ sau) — R-SEM-03; (3) bảng lý do khoá — R-SEM-04; (4) nguồn tín hiệu tiến trình — R-SEM-05; (5) nhãn song ngữ dựa từ điển LBL của Codex, nhãn chưa rõ để "chờ xác minh"; (6) truy vết yêu cầu khách B4–B10; (7) hỏi thợ có sửa ngưỡng DE/FCs giữa mẻ không | `thiet-ke\NGU-NGHIA.md` + bảng truy vết | AP0 (song song) | **G0b** — chủ máy duyệt | M |
| **AP1** Styleguide + mockup | Qua UI/UX Pro Max: token, thang chữ, lưới, bộ icon. 6 mockup PIL tỉ lệ 1:1: màn vận hành chung (2 chế độ × nguồn thợ/tự động), cài đặt (màn 5), hồ sơ (màn 6), hộp xác nhận, cảnh báo. Kèm bảng kiểm Pre-Delivery §1–§3 và bảng đo tương phản. **Mọi chữ trên mockup lấy từ bảng AP0b.** | Styleguide + ảnh mockup | AP0, AP0b | **G1** — chủ máy duyệt hình | M |
| **AP2** Thư viện thành phần | `ui_kit`/`ui_parts` v2. `ui_guard` v2 có **danh sách đổi chức năng được phép**: chỉ các mục R-MOD-01…08, khai báo trước theo `sid:nPartsID` + khoá/macro. Mọi thay đổi chức năng ngoài danh sách đều bị chặn. Guard v2 kiểm thêm: `BgColor` chữ mượt khớp nền, `FontSize` theo vai trò, màu trạng thái đúng bảng ánh xạ, khoá đổi chế độ. Có test. | Mã + test | AP1 | **G2** — Codex review | M |
| **AP3** Màn vận hành chung | Gộp màn 2+3 theo R-MOD-01…08 (macro nền, macro START, nút chế độ, điều hướng 1 → 3) và dựng màn 2 mới. Thử kịch bản C.6 trên mô phỏng có board ảo. | Bản v28 đợt 1 + biên bản thử | AP2 | **G3** | L |
| **AP4** 20 màn còn lại | Theo đợt: cấu hình (5/24/25/9/30) · hồ sơ (6/12/13/19) · nhật ký (10/23) · popup (8/11/14/15/16/17/18/20) · màn 1 | Bản v28 đầy đủ | AP3 | **G4** | L |
| AP4b (tuỳ chọn, D5) | Cảnh báo theo EN 62682: phân mức, câu 3 phần. Đọc nguồn firmware cho từng alarm. | Danh sách alarm mới | AP4 | G4 | M |
| AP5 (tuỳ chọn, D6, cần sửa firmware) | Đồ thị nâng cao: đường nền hồ sơ, chú thích mốc, dải pha. Firmware báo riêng nguồn trống/gió. Firmware từ chối đổi chế độ khi đang có mẻ. | Đề xuất + bản thử | AP3 + lệnh sửa firmware | Riêng | L |
| **AP6** Kiểm chứng + thẩm định | Kế hoạch kiểm ở mục 8. Thử với 1–2 thợ rang (5 nhiệm vụ). | Biên bản kiểm | AP4 | **G5** | M |
| **AP7** Phát hành | `v28_THAY-DOI.md`, styleguide, cập nhật skill `dopsoft-dpa` (các luật mới đo được). Nạp panel thật chỉ khi có lệnh. | Bộ phát hành | AP6 | **Nghiệm thu** | S |

**Các cổng:**

| Cổng | Nội dung duyệt |
|---|---|
| G0 | Biên bản khả thi; chọn phương án cho các mục 🔷 |
| G0b | Bảng nghĩa lệnh, từ điển số liệu, nhãn song ngữ, truy vết yêu cầu khách (AP0b) — Rev 2 |
| G1 | Mockup + token — chỗ chủ máy chốt "nhìn" |
| G2 | Codex review thư viện + bộ gác |
| G3 | Màn vận hành chung trên mô phỏng (EN/VI, hai chế độ) |
| G4 | Đủ 22 màn trên mô phỏng |
| G5 | Panel thật, chỉ khi có lệnh: hiệu năng, màu 65k, đọc dưới ánh xưởng, thao tác đeo găng |
| Nghiệm thu | Biên bản chủ máy ký |

---

## 8. Kế hoạch kiểm và nghiệm thu

| Mã | Kiểm gì | Công cụ | Đạt khi | Yêu cầu |
|---|---|---|---|---|
| P01 | Vân tay chức năng | `ui_guard.py` | 0 vi phạm ngoài danh sách R-MOD | R-FN-01 |
| P02 | Cấu trúc file | `dpa_validate` | ok + đóng gói lại trùng byte | R-QA-01 |
| P03 | Biên dịch | `dia_compile_check.py` | 0 lỗi, không sập khi đóng | R-QA-01 |
| P04 | Tràn/đè/cắt chữ | `dpa_exact_lint` lang 0 + 1 | 0 lỗi X1–X10 | R-QA-02 |
| P05 | Tương phản | `ui_measure.py` trên ảnh runtime | 100 % cặp đạt R-COL-04, ngoại lệ ghi rõ | R-COL-04 |
| P06 | Khử răng cưa | Đếm màu vùng chữ/góc | ≥ 10 màu; 0 ô nền lệch | R-TXT-02, R-SHP-01 |
| P07 | Cỡ chữ theo vai trò | Quét `FontSize` | Đúng bảng 5.3 | R-TXT-01 |
| P08 | Vùng chạm | Lint X6 | ≥ 44 px, khe ≥ 8 | R-NAV-04 |
| P09 | Chạm thử | `emu_tap` + đọc lại địa chỉ | 100 % nút đổi toạ độ ghi đúng địa chỉ | R-FN-01 |
| P10 | Ma trận trạng thái | Chụp mọi State, EN + VI | Soát đạt | R-COL-03, R-ICO-03 |
| P11 | Màu theo EN 60204-1 | Script đọc màu đèn/nút trạng thái + soát | Đúng bảng ánh xạ | R-COL-01, R-COL-02 |
| P12 | Kịch bản chế độ (C.6) | HMIApp + board ảo | 8/8 kịch bản đạt | R-MOD |
| P13 | Hiệu năng | Mô phỏng (tham khảo) + panel thật (G5) | ≤ +20 % so với v27 | R-FN-02 |
| P14 | Thử với thợ rang | 5 nhiệm vụ: đọc BT/ET trong 5 s từ 1,5 m · đổi gas · xả mẻ · xác nhận cảnh báo · mở hồ sơ | Ghi thời gian và lỗi; chưa có người thử thì ghi "chưa xác nhận" | ISO 9241-11 |
| P15 | Review độc lập | Codex | Không còn lỗi chặn | Toàn bộ |
| P16 | Ngữ nghĩa | Đối chiếu bảng nghĩa lệnh/số liệu với mã firmware (có dẫn dòng) | 100 % nút/ô có nghĩa đã đối chiếu; ô chưa rõ ghi "chờ xác minh" | R-SEM |
| P17 | Người mới nhận đúng | 3–5 người chưa học máy chỉ ra hành động/trạng thái trên ảnh runtime | Nhận đúng ≥ 90 % (mục tiêu đề xuất, chủ máy chốt; dùng để đóng B5 của khách) | R-ICO-02, R-SEM-02 |
| P18 | Mức bằng chứng | Soát báo cáo | Mọi kết quả ghi E0–E5; không gọi E3 là "đã kiểm trên panel" | R-QA-04 |

---

## 9. Rủi ro (FMEA rút gọn)

S = mức nghiêm trọng, O = khả năng xảy ra, D = khả năng không phát hiện; thang 1–10. RPN = S × O × D.

| # | Rủi ro | Hậu quả | S | O | D | RPN | Biện pháp |
|---|---|---|---|---|---|---|---|
| F1 | Panel thật (CPU ARM) vẽ chậm khi bật khử răng cưa/làm mượt/bóng trên ~1.200 phần tử | Số cập nhật trễ, chạm trễ | 7 | 4 | 6 | **168** | Đo baseline v27 + bản thử ở G5 trước khi chốt. Bật/tắt theo nhóm khoá để lùi nhanh. Không bật bóng đổ hàng loạt. |
| F2 | Màn 65.536 màu làm sọc dải chuyển sắc/độ trong/viền mượt | Xấu, khó đọc | 4 | 5 | 5 | 100 | Không dùng chuyển sắc; ít bậc màu; kiểm ảnh trên panel thật |
| F3 | Gộp màn 2/3 làm đổi hành vi START/khoá (macro nền đang dựa số màn) | AUTO không chạy được, hoặc chạy khi chưa nạp hồ sơ | 8 | 4 | 3 | 96 | Viết lại theo chế độ; thử kịch bản C.6 với board ảo; Codex review |
| F4 | Đổi chế độ giữa mẻ (đang xảy ra được ở v27) | Hành vi xả/ghi log sai cho mẻ đang rang | 8 | 3 | 4 | 96 | R-MOD-04 khoá ở HMI. Đề xuất firmware cũng từ chối (AP5, cần lệnh). |
| F5 | Mô phỏng khác panel (emulator báo DOP-110WS) | Lệch hiển thị | 5 | 3 | 5 | 75 | G5 trên máy thật |
| F6 | Trôi phạm vi sang firmware | Trễ tiến độ, rủi ro khi nạp | 6 | 4 | 3 | 72 | AP5 tách riêng, chỉ làm khi có lệnh |
| F7 | Chữ mượt sai `BgColor` (đã thấy ô màu lạ ở T1/T2) | Nhãn có hộp màu lạ | 5 | 6 | 2 | 60 | Kit tự tính nền theo thẻ bên dưới; `ui_guard` chặn; lint ảnh |
| F8 | Đổi "ON đỏ" sang xanh lá làm thợ quen tay bỡ ngỡ | Nhầm trạng thái thời gian đầu | 4 | 5 | 3 | 60 | Ghi chú phát hành + 1 trang hướng dẫn; chữ ON/OFF luôn đi kèm |
| F9 | Font nhúng thiếu dấu tiếng Việt hoặc không chạy trên panel | Mất chữ | 6 | 3 | 3 | 54 | T-FONT kiểm đủ bộ ký tự VI trên mô phỏng và panel |
| F10 | Khoá đặt sai vị trí làm DIAScreen sập (bài học khoá ảnh) | Mất phiên dựng | 5 | 3 | 2 | 30 | Chèn khoá đúng chỗ như cách Delta tự lưu (đã làm ở T1); `dia_compile_check` |
| F11 | Giao diện đẹp nhưng **sai nghĩa lệnh** (ví dụ gọi huỷ chương trình là "Dừng máy" trong khi gas có thể vẫn cháy) | Thợ hiểu sai hậu quả | 9 | 4 | 5 | **180** | AP0b + R-SEM-01; chưa chốt nghĩa thì chưa đổi nhãn (Rev 2) |
| F12 | **Cảnh báo quan trọng không lên HMI** vì firmware lọc mã 413–421 (F-01, đã kiểm mã nguồn) | Không thấy báo cháy / cắt gas / kẹt cửa xả | 9 | 8 | 7 | **504** | Gói firmware khẩn D16 (cần lệnh). v28 không tuyên bố hiển thị đủ cảnh báo khi chưa sửa (Rev 2) |

---

## 10. Việc chủ máy cần quyết

| # | Câu hỏi | Đề xuất |
|---|---|---|
| **D1** | Màu "đang bật": giữ đỏ (bộ v17) hay theo EN 60204-1? | **Đổi sang xanh lá cho "đang chạy"**; đỏ chỉ cho lỗi/dừng và nhấn thương hiệu |
| **D2** | Mức chuẩn cho v28: (a) cốt lõi — EN 60204-1/60073 + ISO 9241-303 + ranh giới an toàn + gộp màn; (b) đầy đủ — thêm EN 62682 (AP4b) + thử với thợ | **(a) cho v28; (b) cho v28.1** |
| **D3** | Lệnh máy: dock riêng ở thanh dưới, hay ngăn kéo trượt như Sáng? | **Dock** — Nạp/Xả dùng liên tục khi rang, không nên giấu |
| **D4** | Gộp màn: SID 2 làm màn chung. Màn 3 giữ lại trong file một bản phát hành (không còn đường vào) hay xoá ngay? Nút Đảo/Làm nguội có xuất hiện ở chế độ tự động không (hiện chỉ có ở màn thường)? | Giữ màn 3 một bản rồi xoá. Đảo/Làm nguội **thử ở T-MODE** xem firmware xử lý gì khi đang AUTO rồi mới quyết. |
| D5 | Làm AP4b (cảnh báo EN 62682) trong v28? | Để v28.1 |
| D6 | Làm AP5 (đồ thị nâng cao, cần sửa firmware)? | Sau v28, có lệnh riêng |
| D7 | Thêm tiếng Đức làm ngôn ngữ thứ 3? | Chuẩn bị sẵn khe; dịch khi có khách Đức |
| D8 | Nền sáng hơn (`#DADDE1` + thẻ trắng) hay giữ `#C9CCD0` + `#ECEEEF`? | Sáng hơn — chốt bằng mockup ở G1 |
| D9 | Khoảng cách đọc thực tế (0,5 m thao tác / 1,5 m đứng nạp-xả) | Gộp vào D13 (Rev 2) |
| D10 | 4 việc còn treo từ v27: (1) đèn nhấp nháy đỏ ↔ xanh lơ · (2) biểu đồ nhỏ đi · (3) chữ trục cỡ 12 · (4) nghĩa các nhãn `Loop.`, `W ThresHigh`, `DifHigh`, `MinPT` | (1) nhấp nháy cùng một màu theo EN 60073 · (2) v28 lấy lại ~69 % chiều cao · (3) giữ cỡ 12 (giới hạn phần tử) · (4) tra firmware ở AP4, không đoán |
| D11 | Cho phép đề xuất sửa firmware: từ chối đổi chế độ khi `progStep > 0`; báo nguồn trống/gió riêng lên HMI? | Có. Làm thành gói riêng sau v28; cần lệnh nạp board. |
| **D12** | Thứ tự làm: ngữ nghĩa trước (AP0b) hay thiết kế trước? (Rev 2) | **Ngữ nghĩa trước**, theo Codex |
| **D13** | Cỡ số BT/ET: 48 (đọc từ 1,5 m theo EN ISO 9241-303) hay 28 (kế hoạch 261003, giữ diện tích đồ thị)? (Rev 2, thay D9) | Mockup 32/40/48, thợ đứng thử ở AP1; chọn cỡ nhỏ nhất đạt |
| **D14** | Header màn rang: gọn (chế độ · nguồn điều khiển · hồ sơ/mẻ · cảnh báo), hay bỏ hẳn để giữ đồ thị? (Rev 2) | Gọn 40 px; so cả hai phương án trên mockup |
| **D15** | Đưa yêu cầu khách Ba Lan nào vào v28? (Rev 2) | B5, B6, B7, B10 (chỉ HMI). B4, B9, Q01 chờ firmware |
| **D16** | Mở gói firmware khẩn: sửa bộ lọc mã 413–421 (có báo cháy) + đồng bộ cờ AutoEscape `$M53`? (Rev 2) | **Có, ưu tiên cao.** Tách khỏi v28; cần lệnh + build + thử board ảo |
| **D17** | Phân quyền theo vai trò (Vận hành / Dịch vụ / Quản trị) cho ô cài đặt? (Rev 2) | v28 chỉ ghi chú "Cần quyền dịch vụ"; áp quyền thật làm gói riêng |

---

## 11. Hồ sơ và truy vết

```
ke-hoach-ui-v28-chuan-duc\
  KE-HOACH-v28.md                       ← tài liệu này
  PHU-LUC-A_phan-tich-giao-dien-Sang.md
  PHU-LUC-B_nang-luc-Delta-binary.md
  PHU-LUC-C_che-do-rang-man-chung.md
  PHU-LUC-D_y-kien-Codex.md             ← Rev 2: ý kiến Codex + yêu cầu khách Ba Lan
  bang-chung\   ảnh runtime T1/T2/T3, ảnh phóng góc/chữ/bóng/xoay, bảng icon hai bên
  script\       script đã chạy (đường dẫn trong script trỏ scratchpad của phiên 03/10)
```

| Script | Sinh ra số liệu nào |
|---|---|
| `bin_hmiapp.py` | Import Qt, RTTI, khoá chuỗi, tham số tại chỗ gọi hàm của HMIApp.exe (Phụ lục B) |
| `ui_measure.py`, `ui_measure2.py` | Màu, tương phản, cỡ chữ, nét icon, lưới (Phụ lục A, mục 2) |
| `dpa_feature_stats.py` | Thống kê khoá hiển thị trong v27 và ví dụ chính hãng Delta (Phụ lục B) |
| `build_thu_hieu_ung.py`, `build_thu_T2.py`, `build_thu_T3.py` | Bản thử T1/T2/T3. Bản biên dịch nằm ở `F:\Project\112_Quanly\mcp-dpa\emu\builds\OTL30A-thu-*`, có thể xoá sau khi duyệt. |
| `codex_trich.py` | Trích lời chủ máy + câu trả lời Codex từ `~/.codex/sessions` (Phụ lục D, Rev 2) |

Chưa có thay đổi nào trên file thật. Mọi thử nghiệm làm trên bản sao, với bộ nhớ $M riêng `thu-hieu-ung`.
