# Báo cáo cổng G0 — kết quả thử khả thi AP0 (HMI OTL-30A v28)

| | |
|---|---|
| Gói · cổng | AP0 · G0 |
| Ngày | 04/10/2026 |
| Trạng thái | **Chờ chủ máy duyệt.** AP0 dừng ở đây. |
| Lệnh | L14 "làm hết, làm đi" (chạy 15 thử nghiệm) · L15 "làm tiếp đi" (viết biên bản và báo cáo này) |
| Nguồn | v26 `7351ef51786ad029` và v27 `801db5371e62a714` — kiểm lại lúc viết báo cáo: không đổi |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` (bộ mô phỏng `100_Series\100`) · bộ nhớ `$M` riêng `v28-thu` |
| Mức bằng chứng | E3 (HMIApp thật trên PC), vài chỗ E2 có ghi rõ. **Chưa có E4 (panel thật).** |
| Tiến trình còn chạy | Không có DIAScreen, HMIApp, board ảo |

---

## 1. Kết luận

1. Đủ 15 thử nghiệm, mỗi thử nghiệm một biên bản (`thu-nghiem\BB_T-*.md`).
2. Kết quả: **8 đạt** (FONT, ARC, ALM, MODE, USER, BTN, CURSOR, KPD) · **1 đạt một phần** (HB) · **5 không đạt** (SVG, DASH, SCRIM, POS, CURVE) · **1 chỉ đo tham khảo** (PERF).
3. **Không kết quả nào chặn v28.** Cả 5 mục không đạt đều đã có cách thay.
4. Các quyết định lớn giữ nguyên: D13 (BT, ET cỡ 48 đậm vừa ô 138 px, lề 10,5 px, 17,3′ ở 1,5 m); D18 và D4 (khoá đổi chế độ bằng coil riêng, macro C.5, Đảo / Làm nguội ở cả hai chế độ); D15 phần B8 (con trỏ đồ thị vào v28).
5. Thiết kế v28 đổi ở các điểm sau, gom thành **9 đề nghị thay đổi (ĐNTĐ-01…09) chờ chủ máy quyết** — mục 5:
   - không có nét đứt, không có icon vector, không có nền mờ sau hộp thoại;
   - không có nhãn mốc chạy theo đường rang; chú giải đồ thị không bấm được; đường nền hồ sơ (B9) không làm được trên đồ thị hiện tại;
   - font: bỏ DeltaSans; cỡ chữ lớn chỉ có 40 / 48 / 64 / 72 / 96;
   - thêm ba việc làm được ngay bằng HMI, không chờ firmware: báo mất nhịp board giữa nạp và xả, giữ cảnh báo nghiêm trọng tới khi xác nhận, con trỏ đồ thị.
6. Mọi con số ở đây đo trên bộ mô phỏng PC. Tốc độ, font, tiếng Việt lúc chạy và chu kỳ macro trên panel thật chưa đo — thuộc AP0-P.

---

## 2. Tự kiểm tiêu chí ra của cổng G0

Tiêu chí lấy từ `00_HO-SO-CHUAN-BI.md` §6.

| Tiêu chí | Kết quả | Căn cứ |
|---|---|---|
| Đủ 15 biên bản thử nghiệm | Đạt — 15 file | Mục 8 (tên file + mã băm) |
| Bảng 51 kỹ thuật cập nhật | Đạt — bảng ở mục 4. File `PHU-LUC-B` chưa sửa vì hồ sơ đóng băng ở Rev 3; sửa khi các ĐNTĐ được duyệt | Mục 4 |
| Có ĐNTĐ cho mọi kết quả ❌ làm đổi kế hoạch | Đạt — ĐNTĐ-01…09 đã ghi nhật ký | Mục 5 |

---

## 3. Bảng 15 thử nghiệm

| Mã | Hỏi gì | Kết luận | Số đo chính | Biên bản | ĐNTĐ · PH |
|---|---|---|---|---|---|
| T-SVG | Kho ảnh có vẽ vector không | ❌ vector · 🟨 PNG vẽ sẵn đúng cỡ | Tỉ lệ điểm trung gian ở ô 80 px: vẽ sẵn 0,178 · nguồn 192 thu nhỏ 0,181 · nguồn 48 kéo lên 0,376 | `BB_T-SVG.md` | ĐNTĐ-02 · PH-23 |
| T-DASH | Nét đứt, nét chấm | ❌ · 🟨 PNG tĩnh | 0 / 47 khung và 0 / 28 đường ra nét đứt (41 khung viền liền 1 px, 6 khung không viền) | `BB_T-DASH.md` | ĐNTĐ-01 · PH-29 |
| T-FONT | Nhúng TTF, dấu Việt và Ba Lan, đậm, "215.0" cỡ 48 trong ô 138 px | ✅ (trừ DeltaSans và cỡ 56) | "215.0" Arial đậm 48: rộng 117 px, cao 35 px → lề 10,5 px, 17,3′ ở 1,5 m | `BB_T-FONT.md` | ĐNTĐ-06 · PH-32 |
| T-SCRIM | Nền mờ sau hộp thoại | ❌ · 🟨 hộp nhỏ không nền mờ | 9 / 9 điểm mẫu về cùng màu (118, 119, 120); 99,6 % điểm đổi | `BB_T-SCRIM.md` | ĐNTĐ-03 |
| T-POS | Toạ độ phần tử theo địa chỉ | ❌ | Trình biên dịch: "This model doesn't support setting the Location address" | `BB_T-POS.md` | ĐNTĐ-04 · PH-25 |
| T-ARC | Vòng đếm ngược | ✅ | 0 / 25 / 50 / 75 / 100 % → 0 / 9 496 / 18 992 / 28 488 / 37 984 điểm, sai số 0 | `BB_T-ARC.md` | — |
| T-CURVE | Bật/tắt kênh; đường nền | ❌ cả hai trên đồ thị 9.1 · 🟨 hướng X-Y cho AP5, chưa chứng minh | Bốn cách bật/tắt kênh đều không tác dụng; đồ thị X-Y vẽ được mảng tham chiếu nhưng nền đặc che đường rang | `BB_T-CURVE.md` | ĐNTĐ-05 · PH-28, PH-29 |
| T-ALM | Màu theo mức, bảng nhiều dòng, cảnh báo bền | ✅ (lọc ngày, sắp xếp: không thử — AP4b) | Ô chốt `$990` giữ 410 qua 2 lần đổi mã, về 0 sau xác nhận | `BB_T-ALM.md` | ĐNTĐ-08 · PH-30 |
| T-MODE | Khoá đổi chế độ bằng coil riêng; ẩn/hiện; khoá ô gas; Đảo / Làm nguội khi tự động; macro C.5 | ✅ a, b, c2, d, e · ❌ c1 (đã có c2 thay) | Đang có mẻ: chạm nút chế độ, W40023 không đổi, kể cả khi đảo B2. Nguồn gas tự động: `$M36` giữ 40 sau 3 lần chạm | `BB_T-MODE.md` | — |
| T-USER | Tên, cấp người đăng nhập | ✅ nhánh mặc định E3 · nhánh tài khoản thật E2 | Ô `$960` = "Default user", hiện trên màn 2 | `BB_T-USER.md` | — |
| T-BTN | Chữ nút nền đen có mượt không | ✅ | `UseBMPText=0` + `ElementSmoothFont=1`: 23 và 45 màu (2 màu ở mọi tổ hợp khác) | `BB_T-BTN.md` | — |
| T-PERF | Đổi màn, bản thường so với bản bật mượt | Chỉ tham khảo; trên PC không khác | Chạm: trung vị 32 ms cả hai bản. Qua khối điều khiển: khoảng 2,3 s cả hai bản | `BB_T-PERF.md` | PH-28 |
| T-CURSOR | Con trỏ đồ thị native | ✅ không cần firmware; phải chừa 40 px trên cùng của đồ thị | Giá trị chép khớp 5 / 5 vị trí; lớp phủ gốc ở x tới 310, y 37…72 | `BB_T-CURSOR.md` | ĐNTĐ-09 · PH-33 |
| T-HB | HMI tự biết board ngừng gửi không | 🟨 chỉ giữa nạp và xả, bằng macro | Cờ bật trong khoảng 2,06–3,09 s sau khi giây rang đứng | `BB_T-HB.md` | ĐNTĐ-07 · PH-24, PH-27 |
| T-KPD | Đặt vị trí, cỡ bàn phím số | ✅ | Mặc định x 258…768, y 100…497; đặt lại (60, 120)–(420, 560) được | `BB_T-KPD.md` | PH-31, PH-35 |

Bản lưu phiên `AP0_SO-DO-VA-KET-LUAN.md` có hai con số được biên bản đính chính: T-DASH "42/42 khung viền liền" (đúng: 36 liền + 6 không viền ở bản DASH2); T-SCRIM "9 màu khác nhau" (đúng: 7). Hai chỗ này không đổi kết luận.

---

## 4. Bảng 51 kỹ thuật sau AP0

Ký hiệu như `PHU-LUC-B` B.8: ✅ làm bằng phần tử gốc · 🟨 làm bằng cách khác · ❌ không làm được · 🔷 có trong binary, chưa thử.

| # | Kỹ thuật | Trước | Sau AP0 | Ghi chú |
|---|---|---|---|---|
| K01 | Dải đầu trang cố định | ✅ | ✅ | |
| K02 | Tên người đăng nhập | 🔷 | **✅** | Biến macro `CurrentUserLevel`, `ACCOUNT` → ô chữ 5.2 (T-USER). Nhánh tài khoản thật mới E2 |
| K03 | Thanh điều hướng dưới | ✅ | ✅ | |
| K04 | Hàng tab con | ✅ | ✅ | |
| K05 | Huy hiệu đếm số cảnh báo | 🟨 | 🟨 | |
| K06 | Ngăn kéo điều khiển thủ công | 🟨 | 🟨 | |
| K07 | Đèn 3 màu trạng thái | ✅ | ✅ | |
| K08 | Popup có thanh tiêu đề + nút ✕ | ✅ | ✅ | |
| K09 | Nền mờ phía sau popup | 🔷 | **❌** | Màn phụ vẽ đặc (T-SCRIM). v28: hộp nhỏ, không nền mờ |
| K10 | Thông báo nổi tự ẩn | 🟨 | 🟨 | |
| K11 | Thẻ trắng bo góc mịn | ✅ | ✅ | |
| K12 | Lưới đều, khe cố định | ✅ | ✅ | |
| K13 | Xám đơn sắc + màu cho trạng thái | ✅ | ✅ | |
| K14 | Giếng nền xám cho số cài | ✅ | ✅ | |
| K15 | Làm mờ mục chưa tới | ✅ | ✅ | Độ mờ động: chưa thử, v28 không cần |
| K16 | Phần tử bán trong suốt | ✅ | ✅ | |
| K17 | Bóng đổ cho ô số | ✅ | ✅ | |
| K18 | Bóng đổ cho thẻ / popup | 🟨 | 🟨 | |
| K19 | Chuyển sắc | ✅ | ✅ | |
| K20 | PV rất lớn + SP nhỏ | ✅ | ✅ | Cỡ lớn chỉ có 40 / 48 / 64 / 72 / 96 (T-FONT) |
| K21 | Chữ khử răng cưa | ✅ | ✅ | Chữ nút cần `UseBMPText=0` (T-BTN) |
| K22 | Font nhúng vào panel | 🔷 | **✅** | DIAScreen tự đóng gói TTF. DeltaSans không có trên máy (T-FONT) |
| K23 | Nhãn kèm đơn vị + khoảng cho phép | ✅ | ✅ | |
| K24 | Song ngữ toàn phần | ✅ | ✅ | Tiếng Việt lúc chạy chưa kiểm được ở E3 (PH-33) |
| K25 | Icon nét mảnh một màu | 🟨 | 🟨 | SVG gốc: ❌ (T-SVG). PNG vẽ sẵn đúng cỡ |
| K26 | Icon/ô đổi màu theo trạng thái | ✅ | ✅ | |
| K27 | Hình thiết bị + đường ống mã màu | ✅ | ✅ | Đường đổi màu theo địa chỉ: chưa thử, v28 không cần |
| K28 | Đường nét đứt nối thẻ ↔ thiết bị | 🔷 | **🟨** | Nét đứt gốc ❌ (T-DASH). PNG tĩnh hoặc nét liền |
| K29 | Thiết bị đổi màu khi chạy | ✅ | ✅ | |
| K30 | Bộ − / giá trị / + | ✅ | ✅ | |
| K31 | Công tắc phân đoạn | ✅ | ✅ | |
| K32 | Công tắc gạt | ✅ | ✅ | Hiệu ứng trượt: chưa thử, v28 dùng ảnh |
| K33 | Nút tròn lớn START/DỪNG | ✅ | ✅ | |
| K34 | Ô chọn thả xuống | ✅ | ✅ | |
| K35 | Thẻ chọn chế độ | ✅ | ✅ | |
| K36 | Checkbox | ✅ | ✅ | |
| K37 | Danh sách hồ sơ: tìm, chọn nhiều | 🟨 | 🟨 | Tìm kiếm: chưa thử, ngoài v28 |
| K38 | Đồ thị nhiều kênh hai trục | ✅ | ✅ | |
| K39 | Đường nền hồ sơ cũ | 🔷 | **❌** | Không làm được trên đồ thị 9.1 (T-CURVE). Hướng X-Y 8.2 chưa chứng minh — AP5 |
| K40 | Chú thích mốc chạy theo đường | 🔷 | **❌** | Model không hỗ trợ đặt địa chỉ vị trí (T-POS). v28: hàng mốc cố định + thanh tiến trình |
| K41 | Dải pha phía trên đồ thị | 🔷 | 🔷 | `SizeVary` chưa thử. v28 dùng thanh 3 đoạn theo cờ W40094–96 |
| K42 | Bật/tắt từng đường trong chú giải | 🔷 | **❌** | (T-CURVE). v28: chú giải chỉ hiển thị |
| K43 | Vòng đếm ngược tròn | 🔷 | **✅** | Pie 13.2 (T-ARC) |
| K44 | Bảng cảnh báo lọc ngày, sắp xếp | 🔷 | 🔷 | Lọc, sắp xếp chưa thử (AP4b). Đã có: màu theo mức, nhiều dòng, cảnh báo bền (T-ALM) |
| K45 | Xuất báo cáo Excel theo job | ❌ | ❌ | PDF: chưa thử, ngoài v28 |
| K46 | Quản lý công thức | ✅ | ✅ | |
| K47 | Stepper quy trình nhiều bước | ✅ | ✅ | |
| K48 | Nút "BỎ QUA 3s" tự đếm ngược | 🟨 | 🟨 | |
| K49 | Hộp nhật ký trạng thái nhiều dòng | ✅ | ✅ | |
| K50 | Hiệu ứng trượt / chuyển cảnh | ❌ | ❌ | |
| K51 | Nền mờ kiểu kính | ❌ | ❌ | |

| Trạng thái | Trước AP0 | Sau AP0 |
|---|---|---|
| ✅ Phần tử gốc | 31 | 34 |
| 🟨 Cách khác | 7 | 8 |
| ❌ Không làm được | 3 | 7 |
| 🔷 Chưa thử | 10 | 2 |
| Tổng | 51 | 51 |

Đã chứng minh làm được 42 / 51 (82 %). Trước AP0 hồ sơ ước 48 / 51 với giả định cả 10 mục 🔷 đều đạt. Bốn mục mới chuyển sang ❌: K09, K40, K42 đã có cách thay trong v28; K39 thuộc AP5, ngoài v28.

Các chỗ trong `PHU-LUC-B` sai với runtime (PH-29), sửa khi ĐNTĐ được duyệt: `Style=770` không phải nét đứt; DeltaSans không có sẵn; toạ độ theo địa chỉ không dùng được trên model này; `CtrlCurve` là từ điều khiển của đồ thị 8.x, không bật/tắt kênh của 9.1. Các mục "chưa chứng minh" ở B.9 đã đóng: đậm thật ở cỡ 40 / 48; font nhúng có dấu tiếng Việt.

---

## 5. Đề nghị thay đổi kế hoạch — chờ chủ máy quyết

Đã ghi vào `NHAT-KY.md`, mục "Đề nghị thay đổi kế hoạch". Chưa sửa file hồ sơ nào.

| Số | Nội dung | Lý do | Phương án đề nghị | Chỗ phải sửa trong hồ sơ | Quyết định |
|---|---|---|---|---|---|
| ĐNTĐ-01 | Bỏ "nét đứt" khỏi R-COL-06, R-CUS-B9 và K28 | T-DASH ❌ | Đường nền và đường REF vẽ nét liền màu nhạt. Đường nối thẻ ↔ thiết bị dùng PNG hoặc nét liền. Phân biệt đường đồ thị bằng độ sáng và bề dày | KE-HOACH dòng 207, 291, 413; PHU-LUC-B B.4, K28 | ☐ |
| ĐNTĐ-02 | Bỏ dòng "SVG gốc" ở KE-HOACH §5.5 | T-SVG ❌ | Icon PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ. Cấm kéo giãn lên | KE-HOACH dòng 393; PHU-LUC-B B.4, K25 | ☐ |
| ĐNTĐ-03 | Hộp xác nhận không có nền mờ | T-SCRIM ❌ | Màn phụ nhỏ, đặt tránh BT, ET, đồng hồ mẻ, chế độ, huy hiệu cảnh báo | PHU-LUC-B K09 | ☐ |
| ĐNTĐ-04 | Không có nhãn mốc chạy theo đường (K40) | T-POS ❌ | Hàng mốc cố định + thanh tiến trình theo cờ W40094–96 | PHU-LUC-B B.4, K40 | ☐ |
| ĐNTĐ-05 | Chú giải đồ thị không bấm được (K42). Đường nền B9 phải thiết kế lại (K39) | T-CURVE ❌ | v28: chú giải chỉ hiển thị. AP5: thử riêng phương án đồ thị X-Y trước khi nhận lời với khách | KE-HOACH dòng 291; PHU-LUC-B B.4, K39, K42 | ☐ |
| ĐNTĐ-06 | Font và thang chữ | T-FONT | Bỏ DeltaSans. AP1 chọn Arial hoặc Noto Sans. Cỡ lớn chỉ dùng 40 / 48 / 64 / 72 / 96. Quét cỡ dưới 40 ngay đầu AP1 | KE-HOACH dòng 303; PHU-LUC-B K22 | ☐ |
| ĐNTĐ-07 | Báo mất nhịp board tạm bằng macro HMI | T-HB 🟨 | Đưa macro HB2 vào AP3, chỉ có hiệu lực giữa nạp và xả; đo lại để chắc ≤ 3 s. Phần còn lại chờ FW-02 | Sổ tay AP3 (bổ sung bước) | ☐ |
| ĐNTĐ-08 | Giữ cảnh báo nghiêm trọng tới khi thợ xác nhận, bằng macro HMI | T-ALM ✅; PH-05 | Đưa vào AP4, không chờ firmware. Thiết kế chi tiết (dòng cảnh báo nào, nút xác nhận ở đâu) làm ở AP4 | Sổ tay AP4 (bổ sung bước) | ☐ |
| ĐNTĐ-09 | Con trỏ đồ thị (B8) vào v28 | T-CURSOR ✅ | `EnableAnchorLine` + `ValueCopyAddr` + thẻ số riêng. Chừa 40 px trên cùng của đồ thị | KE-HOACH dòng 288 (bỏ chữ "nếu T-CURSOR đạt"); lưới bố cục ở AP1 | ☐ |

Hai điểm cần chủ máy cân nhắc khi quyết:

- **ĐNTĐ-05 đụng tới yêu cầu khách B9** (hồ sơ tham chiếu trên nền). B9 đã xếp sau v28 (D6), nhưng kết quả T-CURVE cho thấy nó không phải việc thêm một đường vào đồ thị hiện có: phải thay cả phần tử đồ thị, mất con trỏ và lịch sử native, và firmware phải gửi mảng hồ sơ. Chưa nên hẹn ngày với khách trước khi thử riêng.
- **ĐNTĐ-07 và ĐNTĐ-08 thêm việc vào AP3 và AP4.** Cả hai đều nhỏ: bản thử HB2 nối thêm 27 dòng macro; bản thử ALM2 thêm một điều kiện macro và 2 dòng cảnh báo. Đổi lại v28 có báo mất nhịp và cảnh báo bền ngay cả khi chưa có FW-02.

---

## 6. Phát hiện ghi nhận trong AP0

Không sửa trong lúc thi công (Q4). Chi tiết ở `NHAT-KY.md`, mục "Danh sách phát hiện".

| Nhóm | Mã | Tóm tắt |
|---|---|---|
| Công cụ | PH-23 | `dpa_el_set_picture` không cập nhật `PictureOffset` → DIAScreen vẽ ảnh cũ |
| Công cụ | PH-24 | Dịch lại macro có dòng `CALL` làm sai 1 byte cờ → chỉ nối bản ghi vào cuối macro |
| Công cụ | PH-25 | `dpa_build` không lấy được chữ lỗi biên dịch; máy không có thư viện ảnh `.pib` |
| Công cụ | PH-34 | Bằng chứng lệch: script đo báo "không vẽ" cho nét trắng (T-DASH, T-USER); dòng lỗi biên dịch của POS3 và MODEB không lưu thành file; nhật ký AP0.7 dẫn nhầm file; hai con số sai trong bản lưu phiên |
| Hồ sơ | PH-29 | PHU-LUC-B có 4 chỗ sai với runtime |
| Bảo mật, trình bày | PH-26 | Mật khẩu VNC và eServer còn mặc định; 119 cảnh báo biên dịch, 101 là chữ rộng hơn phần tử |
| Runtime | PH-27 | Macro đồng hồ chạy khoảng 0,65 s một lần, không phải 100 ms |
| Runtime | PH-28 | Khối điều khiển phản hồi chậm: đổi màn qua W40050 khoảng 2,3 s |
| Runtime | PH-30 | Dòng mã thường ngay sau mã nghiêm trọng lên bảng lịch sử chậm (lặp lại PH-10) |
| Thiết kế | PH-31 | Dời bàn phím số phải đặt cả `TitleHeight` |
| Thiết kế | PH-32 | Bahnschrift đậm bị đóng gói thành Regular; DeltaSans không có |
| Độ phủ kiểm thử | PH-33 | Bộ mô phỏng không đổi ngôn ngữ lúc chạy |
| Chưa rõ | PH-35 | Ô `$M23`: nhập 25.5 ngay sau một lần nhập bị từ chối thì giá trị không đổi |

---

## 7. Giới hạn của kết quả

- **Chưa có panel thật.** Các việc dồn sang AP0-P: tốc độ khi bật làm mượt cho cả project; font đóng gói trên panel; tiếng Việt và ngôn ngữ thứ ba lúc chạy; chu kỳ macro đồng hồ; thời gian phản hồi của khối điều khiển; tên model (bộ mô phỏng ghi 110WS, `hmi.conf` ghi 110CS); độ sắc icon trên màn 65 536 màu.
- **Chưa thử, v28 không cần:** độ mờ động (K15), màu theo địa chỉ (K27), công tắc trượt (K32), tìm kiếm trong danh sách (K37), kích thước theo địa chỉ (K41), lọc và sắp xếp cảnh báo (K44), xuất PDF (K45), bàn phím chữ.
- **Chưa thử, cần ngay đầu AP1:** cỡ chữ dưới 40 (đồng hồ mẻ cỡ 32 phụ thuộc kết quả này).
- **Bằng chứng yếu:** dòng lỗi biên dịch của T-POS và T-MODE c1 chỉ còn trong nhật ký, không có file gốc. Muốn có phải biên dịch lại hai bản đó.
- **Chưa thử bằng giao diện DIAScreen:** nhập `.svg` bằng tay (T-SVG) và xem trang thuộc tính đồ thị (T-CURSOR bước 04), do quy tắc cấm tự bấm giao diện.

---

## 8. Biên bản và mã băm

| File (`thu-nghiem\`) | SHA-256 (16 ký tự đầu) |
|---|---|
| `BB_T-SVG.md` | `90c0644b29ffea87` |
| `BB_T-DASH.md` | `16cf7cbe5c49780b` |
| `BB_T-FONT.md` | `9a919f23950e8325` |
| `BB_T-SCRIM.md` | `0c61640a2e2b6ea5` |
| `BB_T-POS.md` | `c540bc77495ed478` |
| `BB_T-ARC.md` | `49c0f2d54b9d8906` |
| `BB_T-CURVE.md` | `39be2810c7334aa8` |
| `BB_T-ALM.md` | `0453f71820950c7d` |
| `BB_T-MODE.md` | `576d4198e0d5e963` |
| `BB_T-USER.md` | `f50bf7f19f0012b4` |
| `BB_T-BTN.md` | `614b7c5fc82a5738` |
| `BB_T-PERF.md` | `91a750dcd85066ec` |
| `BB_T-CURSOR.md` | `3a9f7af667509461` |
| `BB_T-HB.md` | `05bfd0fcc9d24feb` |
| `BB_T-KPD.md` | `8f23108cd3644806` |

Số đo gốc: `thu-nghiem\AP0_SO-DO-VA-KET-LUAN.md` `9aa827d8fdd7da55` và các file `thu-nghiem\T-<mã>\ket-qua*.json`. 34 bản thử `OTL30A-T-*.dpa`: mã băm kiểm lại lúc viết báo cáo, khớp với bản lưu phiên. Ảnh thêm khi viết biên bản: `T-FONT\zoom_dau-kep_x5.png` `5f5be28f0ddbe4db`.

---

## 9. Việc chờ chủ máy

**Ở cổng G0:**

1. Duyệt báo cáo này.
2. Quyết 9 đề nghị ở mục 5 (duyệt, sửa, hay bác từng cái).
3. Cho hay không cho sửa hồ sơ (KE-HOACH, PHU-LUC-B, sổ tay) theo các ĐNTĐ được duyệt — việc này lên Rev 4.

**Ở cổng G0b** (gói AP0b, đã xong từ trước): duyệt `thiet-ke\NGU-NGHIA.md` và trả lời 7 câu hỏi ở §7 của file đó.

**Vẫn chờ lệnh riêng, chưa làm:** nạp board và panel; commit; bản HMI vá 15 dòng cảnh báo; AP0-P (cần panel thật); AP1 trở đi; FW-02; sửa bất kỳ phát hiện PH nào; sửa công cụ MCP. Ba lỗi số liệu của HMI đang chạy trên máy khách (PH-12, PH-13, PH-14) đã tái hiện ở mức E3 — chờ quyết sửa ngay hay để v28.
