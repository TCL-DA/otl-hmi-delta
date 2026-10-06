# AP0 — Số đo và kết luận của 15 thử nghiệm khả thi (bản lưu phiên 04/10/2026)

| | |
|---|---|
| Lưu lúc | 04/10/2026, theo lệnh chủ máy "lưu hết lại, tôi sẽ tạo session mới" |
| Trạng thái AP0 | **Đã chạy xong cả 15 thử nghiệm. CHƯA viết 15 biên bản `BB_T-*.md` và CHƯA viết `bao-cao\G0_kha-thi.md`.** File này là nguồn để viết hai thứ đó. |
| Trạng thái AP0b | Xong, đã ghi nhật ký. Chờ chủ máy duyệt cổng G0b (`thiet-ke\NGU-NGHIA.md` `329ab978ce314650`). |
| Trạng thái FW-01 | Xong phần mã + mô phỏng (`fw-01\BAO-CAO_FW-01.md`). Chưa nạp, chưa commit. |
| Nguồn | v26 `7351ef51786ad029` và v27 `801db5371e62a714` — kiểm lại lúc lưu: **không đổi**. |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` (bộ mô phỏng 100_Series\100) · bộ nhớ `$M` riêng `v28-thu`, đã xoá sau mỗi lần chạy |
| Mức bằng chứng | E3 (HMIApp thật trên PC) trừ chỗ ghi khác. Chưa có E4 (panel thật). |
| Tiến trình còn chạy | Không. Đã kiểm: không còn DIAScreen, HMIApp, board ảo. |

---

## 0. Việc còn nợ — làm theo đúng thứ tự này ở phiên sau

1. Viết 15 biên bản `thu-nghiem\BB_T-<mã>.md` (mục tiêu · cách làm · số đo · ảnh · ✅/❌/🟨 · ảnh hưởng tới kế hoạch). Số liệu lấy ở mục 2 dưới đây và file `T-<mã>\ket-qua*.json`.
2. Viết `bao-cao\G0_kha-thi.md` (thư mục `bao-cao` chưa có): bảng 15 thử nghiệm (mục 1), bảng 51 kỹ thuật đã cập nhật (mục 4), các đề nghị thay đổi (mục 5).
3. Ghi các ĐNTĐ ở mục 5 vào `NHAT-KY.md` bằng `script\nk.py` (dòng `DN¦ĐNTĐ-xx¦…`). **Chưa ghi** — số kế tiếp là ĐNTĐ-01.
4. Cập nhật `trang-thai.json`: AP0 → "XONG — chờ G0"; thêm mã băm các file báo cáo.
5. Báo cáo chủ máy, **dừng ở cổng G0 và G0b**. Không tự làm: nạp board/panel, commit, bản HMI vá 15 dòng cảnh báo, AP0-P, AP1 trở đi, FW-02, sửa bất kỳ PH nào, sửa công cụ MCP.

Đã ghi nhật ký trong phiên này: dòng thi công AP0.0–AP0.18, phát hiện PH-23…PH-33.

---

## 1. Bảng tổng 15 thử nghiệm

| Thử | Hỏi gì | Kết luận | Số đo chính | Bản thử (mã băm) | Bằng chứng |
|---|---|---|---|---|---|
| T-SVG | Kho ảnh có vẽ vector không | ❌ vector gốc · 🟨 PNG vẽ sẵn đúng cỡ | Tỉ lệ điểm trung gian (càng thấp càng sắc) ở ô 80 px: vẽ sẵn 76 px = 0,178; nguồn 192 thu nhỏ = 0,181; nguồn 48 kéo lên = 0,376 | SVG `ab7736c2f32b1718` | `T-SVG\` |
| T-DASH | Nét đứt, nét chấm | ❌ · 🟨 PNG | 42/42 khung viền liền 1 px; mọi đường 10.1 liền | DASH `425f45e0faa24c05`, DASH2 `fb8d63ca0401b8fa` | `T-DASH\`, `T-DASH2\` |
| T-FONT | Nhúng TTF, dấu Việt/Ba Lan, đậm 40/48, "215.0" cỡ 48 trong ô 138 px | ✅ (trừ DeltaSans, cỡ 56) | "215.0" Arial đậm 48: rộng 117 px, cao 35 px → lề 10,5 px; 17,3′ ở 1,5 m | FONT `fd6903851e20447d`, FONT3 `5fac40a505d80d3f` | `T-FONT\` |
| T-SCRIM | Nền mờ sau hộp thoại | ❌ · 🟨 màn phụ nhỏ không nền mờ | 9/9 điểm mẫu về cùng màu (118,119,120); 99,6 % điểm đổi | SCRIM `3d828674151b1cdd` | `T-SCRIM\` |
| T-POS | Toạ độ phần tử theo địa chỉ | ❌ | Lỗi biên dịch: "This model doesn't support setting the Location address" | POS1 `2a2f5b0fe872def4`, POS2 `715598454ac81b2c`, POS3 `ee90a916207ebbc2` | `T-POS\`, `T-POS3_bien-dich-do\` |
| T-ARC | Vòng đếm ngược | ✅ | 0/25/50/75/100 % → 0 / 9 496 / 18 992 / 28 488 / 37 984 điểm (sai số 0) | ARC `8d6878ed5489b2bd` | `T-ARC\` |
| T-CURVE | Bật/tắt kênh; đường nền | ❌ cả hai trên đồ thị 9.1 · 🟨 hướng X-Y cho AP5 | Xem mục 2.7 | CURVE2…CURVE7 (mục 6) | `T-CURVE\`, `T-CURSOR\c_*.png` |
| T-ALM | Màu theo mức, bảng nhiều dòng, cảnh báo bền | ✅ (lọc ngày/sắp xếp: không thử, thuộc AP4b) | Ô chốt `$990` giữ 410 qua 2 lần đổi mã, về 0 sau xác nhận | ALM `5285d86ec5ace834`, ALM2 `8804431443f4d1bd` | `T-ALM\` |
| T-MODE | Khoá đổi chế độ bằng coil riêng; ẩn/hiện; khoá ô gas; Đảo/Làm nguội khi tự động; macro C.5 | ✅ (trừ khoá liên động bằng bit của word) | Xem mục 2.9 | MODE `6064ee8c3e15e57d`, MODEB `18319baf7181340b` (lỗi biên dịch), MODE2 `92350ab1e3bae790` | `T-MODE\` |
| T-USER | Tên/cấp người đăng nhập | ✅ nhánh mặc định E3; nhánh tài khoản thật E2 | Ô `$960` = "Default user" | USER `8b170d692b04c285`, USER2 `920035145ee96749`, USER3 `7e0c36d5c5234696` | `T-USER\` |
| T-BTN | Chữ nút nền đen có mượt không | ✅ | `UseBMPText=0` + `ElementSmoothFont=1`: 23–45 màu (2 màu khi tắt) | BTN `6527097f6b6623df`, BTN0 `fcfce4288d10add2` | `T-BTN\` |
| T-PERF | Đổi màn v27 so với bản bật mượt (chỉ tham khảo) | Không khác trên PC | Chạm: trung vị 32 ms cả hai; qua khối điều khiển: ≈ 2,3 s cả hai | bản dịch v27 và bản T3 | `T-PERF\` |
| T-CURSOR | Con trỏ đồ thị native | ✅ không cần firmware | Giá trị chép khớp ở 5/5 vị trí; lớp phủ gốc ở x 54…310, y 37…72 | CURSOR `c16fa43b05d9ab40`, CURSORB `f15ac877f85b2697`, CURSORV `2bc218918e172285` | `T-CURSOR\` |
| T-HB | HMI tự biết board ngừng gửi không | 🟨 chỉ giữa nạp và xả, bằng macro | Cờ bật sau 3,09 s kể từ lúc giây rang đứng | HB `bb18f3b046e1baea`, HB2a `d7afa9d80867b751`, HB2 `0c7852cbb6eec071` | `T-HB\` |
| T-KPD | Đặt vị trí/cỡ bàn phím số | ✅ | Mặc định x 258…768, y 100…497; đặt lại (60,120)–(420,560) được | KPD `ce4b024002afc0d3` | `T-KPD\` |

Tổng: 9 đạt (FONT, ARC, ALM, MODE, USER, BTN, CURSOR, KPD + PERF chỉ đo), 1 đạt một phần (HB), 5 không đạt (SVG, DASH, SCRIM, POS, CURVE). Cả 5 cái không đạt đều có cách thay, không cái nào chặn v28.

---

## 2. Chi tiết từng thử nghiệm

Màn thử: nhân bản màn 23 thành màn 90 rồi xoá hết phần tử (trừ thử nghiệm làm trên bản sao màn 2 hoặc màn 16). Script dựng `build_T.py <mã>`, biên dịch `bien_dich.py [--cho N] <mã>`, chạy và đo `chay_T.py <mã>`.

### 2.1 T-SVG
- **Cách làm:** icon `fan.svg` (Lucide). Công cụ nạp ảnh phải chuyển SVG thành bitmap trước khi đưa vào kho ảnh (bản ghi trong kho là DIB 32 bit — không có chỗ chứa vector). 6 nút: A = nguồn 48 px kéo về 40 / kéo lên 80; B = vẽ sẵn 36 và 76 px, không kéo; C = nguồn 192 px thu về 40 / 80.
- **Số đo** (tỉ lệ điểm tông trung gian / số màu): A40 0,398 / 245 · A80 0,376 / 633 · B40 0,360 / 130 · B80 0,178 / 198 · C40 0,299 / 144 · C80 0,181 / 296.
- **Kết luận:** ❌ không có vector trong kho ảnh. Vẽ sẵn đúng cỡ và nguồn lớn thu nhỏ cho nét sắc như nhau; kéo giãn lên thì mờ.
- **Bẫy đã gặp:** `dpa_el_set_picture` không cập nhật `PictureOffset` → DIAScreen vẽ ảnh cũ (nó đọc theo offset, không theo tên). Lần 1 hỏng vì thế (`OTL30A-T-SVG1_sai-offset-anh.dpa`, ảnh ở `T-SVG\lan1_anh-cu\`). Dùng hàm `gan_anh()` trong `build_T.py`. → PH-23.
- **Ảnh hưởng:** KE-HOACH §5.5 dòng "SVG: dùng SVG gốc nếu thử T-SVG đạt" bỏ. Icon = PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ; cấm kéo giãn lên. K25 giữ 🟨.

### 2.2 T-DASH
- **Cách làm:** DASH — 16 đường 10.1 với `Style` 0x301…0x305, 0x300, 0x101, 0x201, 0x401, 0x501, 0x102, 0x202, 0x402, 0x502, 0x103, 0x203; 6 đường với `LineStyle` 0…5; 5 khung 10.2 với `BdrDashType` 0…4. DASH2 — lưới `BorderType` 0…6 × `BdrDashType` 0…5 (42 khung) + 6 đường có byte cao của `Style` từ 1 tới 6.
- **Số đo:** 36 khung (BorderType 0…5) viền liền 1 px; 6 khung BorderType 6 không viền. Mọi đường đều liền.
- **Luật đo được:** `Style` của 10.1 = (hướng << 8) | bề dày px. Hướng: 1 chéo, 2 và 3 ngang, 4 và 5 dọc, 6 không vẽ. `LineStyle` = đầu mút: 0 không, 1 mũi tên phải, 2 chấm trái + mũi tên phải, 3 mũi tên trái, 4 mũi tên trái + chấm phải, 5 hai mũi tên. Màu đường không lấy từ `FgColor` (đặt đen vẫn vẽ trắng) — khoá màu chưa xác định.
- **Kết luận:** ❌ không có nét đứt/chấm qua ba khoá đã thử. 🟨 nét đứt chỉ làm được bằng ảnh PNG tĩnh.
- **Ảnh hưởng:** R-COL-06 ("đường nền vẽ nhạt hoặc nét đứt") chỉ còn "nhạt". R-CUS-B9 (AP5) "đường REF nét đứt" → nét liền màu nhạt. K28 → 🟨. PHU-LUC-B ghi "`Style=770` = nét đứt" là sai (770 = 0x302 = ngang, dày 2 px) → PH-29.
- **Còn mở:** khoá màu của đường 10.1 (cần khi AP2 dùng đường kẻ).

### 2.3 T-FONT
- **Cách làm:** FONT — 7 dòng chữ tĩnh cỡ 16 với 7 font, câu "Nhiệt độ hạt – Rang thường – Đầu đốt | ą ć ę ł ń ó ś ź ż Ą Ć Ę Ł Ń Ó Ś Ź Ż"; "215.0" dạng chữ tĩnh 10.6 và ô số 5.1 (đọc W40061) ở cỡ 40/48/56, đậm và thường; ô số cỡ 48 đậm với Bahnschrift, Noto Sans, Segoe UI. FONT3 — cỡ 44/52/60/64/72/96; 3 nút chữ "Żółć ąę ŚŹŃ – Đầu đốt hạt" (Arial và Noto Sans vẽ lúc chạy, Arial dạng bitmap). Chạy hai kiểu: bộ mô phỏng mặc định và bộ mô phỏng có chép đủ font DIAScreen đóng gói.
- **Số đo:**
  - Dấu tiếng Việt và Ba Lan đủ nét ở Arial, Tahoma, Verdana, Segoe UI, Bahnschrift, Noto Sans — cả chữ tĩnh lẫn chữ nút vẽ lúc chạy (soi `zoom_font_*.png`, `font3_zoom_nut.png`).
  - "DeltaSans SemiBold" không có trên máy này → DIAScreen thay font khác.
  - Cỡ chữ rời rạc: 40 → chữ số cao 29 px; 44, 48, 52, 56 → 35 px (đều là cỡ 48); 60, 64 → 46–47 px; 72 → 53 px; 96 → 70 px. Không có cỡ 56.
  - Đậm thật: nét trung vị cỡ 40 đậm 6 px / thường 4 px; cỡ 48 đậm 7 px / thường 4–5 px.
  - "215.0" Arial đậm 48: ô số rộng 117 px (chữ tĩnh 122 px), cao 35 px. Ô 138 px còn lề 10,5 px mỗi bên. 35 px × 0,2162 mm = 7,57 mm → 17,3′ ở 1,5 m (ngưỡng 16′).
  - Cỡ 64: chuỗi 4 ký tự đã rộng 122 px → "215.0" khoảng 155 px, không vừa ô 138 px.
  - Dấu thập phân của ô số là dấu chấm.
  - DIAScreen tự đóng gói TTF cho phần tử vẽ lúc chạy: `Fonts\0.ttf…7.ttf` + `FontTable.bin` (Arial Regular, Arial Black, Arial Bold, Arial Narrow Bold, Bahnschrift Regular, Noto Sans Bold, Segoe UI Bold, Verdana Regular). Chữ tĩnh là bitmap dựng bằng font của máy tính lúc biên dịch.
  - Bộ mô phỏng mặc định: ô số Bahnschrift và Noto Sans rơi về font khác (rộng 133 px); chép đủ font đóng gói thì đúng (97 px và 118 px).
  - Bahnschrift đậm được đóng gói thành "Bahnschrift Regular" → không bảo đảm đậm trên panel → PH-32.
- **Kết luận:** ✅ nhúng TTF tự động; ✅ tiếng Việt + Ba Lan; ✅ D13 (BT/ET cỡ 48 đậm vừa ô 138 px). ❌ DeltaSans; ❌ cỡ 56.
- **Ảnh hưởng:** AP1 chọn font trong: Arial (số dùng Arial Bold) hoặc Noto Sans; không chọn DeltaSans, Bahnschrift. Thang chữ lớn chỉ có 40 / 48 / 64 / 72 / 96. R-TXT-04: dấu thập phân là dấu chấm. PHU-LUC-B K22 sửa chữ "DeltaSans có sẵn".
- **Còn mở:** chưa quét cỡ dưới 40 (16 và 24 đã thấy chạy) — cần ngay đầu AP1 để lập thang chữ. Font trên panel thật: kiểm ở AP0-P.

### 2.4 T-SCRIM
- **Cách làm:** màn phụ 16 (hộp xác nhận) phóng thành 1024×600 tại (0,0); thêm lớp phủ đen `opacity=128` toàn màn, tấm nền 400×220 ở giữa. Mở bằng nút START khi W40016 = 1.
- **Số đo:** 9 điểm mẫu trên màn 2 trước khi mở có 9 màu khác nhau; sau khi mở cả 9 là (118,119,120). 99,6 % điểm ảnh đổi. Độ lệch chuẩn của dải y = 100: 8,2 → 0,0.
- **Kết luận:** ❌ màn phụ vẽ đặc. Lớp bán trong suốt chỉ trộn với nền của chính màn phụ, không thấy màn bên dưới.
- **Ảnh hưởng:** K09 → ❌. Hộp xác nhận v28 = màn phụ nhỏ, không nền mờ, đặt không che BT/ET (R-NAV-07).

### 2.5 T-POS
- **Cách làm:** hình động 7.2 với `EnableVar=1`, `XVar=$951`, `YVar=$952`. Ba lần: POS1 (phần tử mẫu Delta, ảnh thư viện `$3DFan.pib`) và POS2 (đổi sang ảnh kho project) → DIAScreen không ra kết quả, dừng ở màn 90; POS3 (dựng từ hình 7.1 của project hai ngôn ngữ) → đọc được dòng lỗi trong bảng Output.
- **Số đo:** dòng lỗi "This model doesn't support setting the Location address".
- **Kết luận:** ❌ DOP-110WS không cho đặt toạ độ theo địa chỉ. Lua cũng không có hàm vẽ (E2: chuỗi trong HMIApp + `docs/ref/ref-hmi-lua-macro.md`).
- **Ảnh hưởng:** K40 → ❌. Mốc TP/DE/FCs hiện ở hàng mốc cố định + thanh tiến trình đổi màu theo cờ W40094/95/96; không có nhãn chạy theo đường. K41 (`SizeVary`) chưa thử, nhiều khả năng cũng bị cấm trên model này — để AP5.
- **Bẫy:** máy này không có file thư viện ảnh `.pib` nào; `dpa_build` không lấy được chữ lỗi biên dịch (chờ hết 420 s, để DIAScreen mở) → dùng `dia_loi_bien_dich.py` → PH-25.

### 2.6 T-ARC
- **Cách làm:** Pie 13.2 (mẫu Delta) đọc `$940` thang 0…100; bản "vòng" = pie + đĩa tròn màu nền 130 px che giữa; ba đồng hồ 4.1/4.2/4.3.
- **Số đo:** số điểm ảnh màu quạt ở 0/25/50/75/100 %: 0 / 9 496 / 18 992 / 28 488 / 37 984.
- **Kết luận:** ✅ K43. Đồng hồ kim cũng chạy.

### 2.7 T-CURVE
**(1) Bật/tắt từng kênh lúc chạy — ❌**
- Đồ thị 9.1 chỉ có `CurveEnableN` (cố định lúc thiết kế), không có khoá ẩn/hiện theo địa chỉ. 14 project mẫu (Delta + của Sáng + v26): không cái nào dùng `CtrlCurve*` trên phần tử.
- Ghi từ điều khiển đồ thị W40052 = 1, 2, 4, 8, 16, 255 và W40053: đồ thị không đổi (số điểm đổi 0…43 = mẫu mới vẽ thêm).
- CURVE2: gán `OffsetVar6=$967`, `OffsetVar5=$968`, ghi 500 / 2000 / 30000 / −2000 → đường BT, ET không dịch (`ket-qua_offset.json`, `to_offset.png`).
- CURVE7: chèn tay `VisibleLink`, `VisibleVar={Link2}1@B5`, `VisibleCondition` vào phần tử 9.1 → runtime bỏ qua (B5 = 1 đồ thị vẫn hiện; `ket-qua_visible.json`).
- 🟨 chưa thử: hai màn hoặc màn phụ chứa đồ thị có bộ kênh khác nhau.

**(2) Đường nền (hồ sơ tham chiếu) — ❌ trên đồ thị 9.1**
- CURVE3: `EnableTimeLapseCurve=1` → hình giống hệt v26. Chuỗi giao diện DIAScreen: "Time-lapse mode (sampling points filtering/compression)" → đây là nén điểm mẫu, không phải đường nền.
- CURVE4: đồ thị X-Y 8.2 (mẫu Delta) đặt đè lên vùng vẽ của 9.1, đọc mảng `$800…` (X, giây), `$830…` (Y, BT×10), số điểm `$860`, cờ vẽ số 3 = W40052 bit 2, cờ xoá = bit 10. Kết quả: vẽ đúng tỉ lệ (hộp đường [47,77,786,339] khớp phép tính), đổi mảng rồi bật cờ thì vẽ lại, cờ xoá thì xoá. **Nhưng nền đặc màu (192,192,192) che hết đường rang của 9.1** (số điểm đường BT còn 18 = chỉ còn chấm chú giải).
- CURVE6: `Translucent=0` → vẫn nền đặc, giống `Translucent=1`.
- CURVE5: `RefereceCurve=1` → chỉ thêm vạch ngang giới hạn màu đỏ, không phải đường hồ sơ.
- 🟨 hướng cho AP5: thay hẳn 9.1 bằng X-Y 8.2 hai đường (nền + thực), macro HMI gom mẫu vào mảng. Mất con trỏ và lịch sử native. Phải thử riêng: số điểm tối đa, tốc độ vẽ lại; và firmware phải gửi mảng hồ sơ.
- **Luật đo được:** HMI tự trả cờ đồ thị về 0 sau khi xử lý (`ReadCtrlFlagAutoClear=1`), mất 0,4…2,6 s trên bộ mô phỏng → phải ghi cờ rồi chờ nó về 0, không giữ theo thời gian cố định (hai lần đầu giữ 1,4–1,5 s nên không thấy vẽ). Cổng Modbus TCP của bộ mô phỏng chỉ thấy `$0…$1023`.
- **Ảnh hưởng:** K42 → ❌ (chú giải v28 chỉ hiển thị, không bấm). K39 → ❌ trên 9.1. R-CUS-B9 đã ở AP5 (D6): khi mở AP5 phải thiết kế lại và thử riêng trước khi nhận lời với khách.
- File: `T-CURVE\ket-qua_offset.json`, `ket-qua_timelapse.json`, `ket-qua_xy.json`, `ket-qua_co-xy_CURVE4.json`, `ket-qua_visible.json`, `to_offset.png`, `to_timelapse.png`, `to_xy_CURVE4/5/6.png`; phần W40052/W40053 trong `T-CURSOR\ket-qua.json` khoá `curve`.

### 2.8 T-ALM
- **Cách làm:** màn 90 có bảng lịch sử 11.1, bảng đang có 11.2, chữ chạy 11.4, bảng tần suất 11.3. Ghi W40041 lần lượt 21, 401, 23, 410, 414, 999, 401, 0; mỗi mã giữ 3–4 s.
- **Kết quả:** bảng lịch sử nhiều dòng, màu theo từng cảnh báo (401, 410 đỏ; 021, 023 đen). Bảng đang có và chữ chạy chỉ hiện mã đang đứng. Mã 414 và 999 không có dòng (v26 thiếu chữ — PH-03). Dòng 023 ngay sau 401 không lên trong 3 s giữ mã, tới bước sau mới thấy (lặp lại PH-10 → PH-30). Bảng tần suất trống trong phép thử — chưa cấu hình, không kết luận.
- **ALM2:** nối vào macro đồng hồ `IF W40041 >= 401 → $990 = W40041`; thêm 2 dòng cảnh báo số 276 và 277 kích theo `$990` ("LATCHED 410 - Burner ignition failed (press ACK)"); xác nhận = ghi `$990 = 0`. `$990` giữ 410 khi mã đổi sang 23 rồi 0; dòng LATCHED đứng trong bảng đang có tới khi xác nhận.
- **Kết luận:** ✅ màu theo mức, bảng nhiều dòng; ✅ cảnh báo nghiêm trọng bền bằng macro HMI, không cần firmware (đáp PH-05, R-ALM-02). Lọc theo ngày, sắp xếp: không thử (AP4b sau v28, D5) — K44 phần đó giữ 🔷.

### 2.9 T-MODE
- **(a) Khoá đổi chế độ bằng coil riêng — ✅.** Macro nền tính B12 = 1 khi W40001 = 1. Lúc nghỉ chạm nút chế độ: W40023 0 → 1. Đang có mẻ: chạm không đổi. Đặt B2 = 1 hay 0 không ảnh hưởng.
- **(b) Ẩn/hiện theo bit — ✅ cả hai chiều.** `VisibleCondition=1`: hiện khi bit = 0; `VisibleCondition=0`: hiện khi bit = 1 (`ket-qua_mode2.json`).
- **(c1) Khoá liên động bằng bit của word — ❌.** `InterLockVar={Link2}1@W40015.1` → lỗi biên dịch "Element property - input value of Interlock Address is incorrect". Địa chỉ khoá liên động phải là coil.
- **(c2) Khoá ô gas bằng coil gương — ✅.** Macro nền: B13 = 1 khi W40015 = 2. Nguồn tự động: chạm ± 3 lần, `$M36` giữ 40. Nguồn thợ: + lên 45, − về 40.
- **(d) Đảo/Làm nguội khi tự động — ✅** (board ảo chạy firmware sau FW-01). Bật W40004 và W40005 rồi đọc mỗi giây: giữ nguyên 8 s lúc rảnh rang thường, 8 s lúc rảnh tự động đã nạp hồ sơ, 12 s lúc mẻ tự động đang chạy. Firmware không ghi đè. Cũng đo được: sau START ở tự động, W40015 = 2 ngay từ trước khi nạp.
- **(e) Macro C.5 — ✅.** Tự động chưa nạp hồ sơ: bấm START không chạy. Đã nạp: chạy. Đang chạy, cửa xả mở: bấm DỪNG vẫn dừng được. W40119 về 0 giữa mẻ: 2 s sau W40001 vẫn 1 (macro nền không huỷ mẻ). Rang thường: chạy/dừng bình thường.
- **Ảnh hưởng:** D18 và D4 làm được như đã quyết; không cần ĐNTĐ. Coil mới: B12 (khoá đổi chế độ), B13 (nguồn gas tự động). Văn bản macro đã thử nằm trong `build_T.py` (`MACRO_NEN_C5`, `MACRO_START_C5`).

### 2.10 T-USER
- USER (Lua): script chạy (ô đếm nhịp tăng); `account.GetCurrentLogin()` trả cấp 0, tên rỗng; ghi cấp vào W40057 không đổi cấp. Chạm "TOUCH TO LOGIN" ở màn 15 → hộp đăng nhập gồm Account + Password.
- USER2: `account.Add` trả 65382, `account.Login` trả 65376 (mã lỗi) → Lua không tạo/đăng nhập tài khoản được.
- USER3: macro `if CurrentUserLevel == 0 → FILLASC($960, "Default user") else BMOV($960, ACCOUNT, 20)` + ô chữ 5.2 đọc `$960` → màn 2 hiện "Default user" (`user3_zoom_o-ten.png`).
- **Kết luận:** ✅ K02 bằng biến hệ thống của macro. Nhánh có tài khoản thật mới ở mức E2 (theo project của Sáng) — kiểm ở AP2 khi có bảng tài khoản.

### 2.11 T-BTN
- 4 nút chữ "START" trắng trên nền đen, hai bản: `ElementSmoothFont` 0 và 1.
- Số màu trong nút: `UseBMPText=1` → 2 màu ở cả hai bản; `UseBMPText=0` → 2 màu khi tắt mượt, 23 màu (Arial Black 16) và 45 màu (Arial 24) khi bật. Nét dày lên 3 → 4 px, vẫn đậm.
- Chữ vẽ lúc chạy rộng khác chữ bitmap (Arial Black 16: 57 px so với 50 px) → đổi kiểu thì phải đo lại bề rộng.
- **Kết luận:** ✅. `ElementSmoothFont` là khoá toàn project → ảnh hưởng mọi phần tử, đo tốc độ ở AP0-P.

### 2.12 T-PERF
- Đổi màn 2 ↔ 6, 10 lần mỗi chiều, chụp liên tục (mỗi lần chụp ≈ 16,8 ms).
- Bằng chạm: v27 trung vị 32 ms / 32 ms (lớn nhất 50 ms); bản bật mượt 32 ms / 34 ms (một lần 1 614 ms).
- Qua khối điều khiển W40050: v27 2 299 ms / 2 324 ms; bản bật mượt 2 291 ms / 2 291 ms.
- **Kết luận:** trên PC không thấy khác biệt do bật mượt. Số thật phải đo trên panel (AP0-P). Đổi màn qua khối điều khiển chậm ≈ 2,3 s trên bộ mô phỏng → PH-28.

### 2.13 T-CURSOR
- **Cách làm:** đồ thị 9.1 màn 2: `EnableAnchorLine=1`, `ValueCopyAddr` của 4 đường đang bật → `$961` (gas), `$964` (RoR), `$965` (ET), `$966` (BT). Nạp 210 s dữ liệu biết trước (BT = 1000 + 5t, ET = 2000 + 3t, RoR = 500 − t), chạm 5 vị trí.
- **Số đo:** tại 5 %, 25 %, 50 %, 75 %, 95 %: thời điểm suy từ BT, ET, RoR trùng nhau (t = 12, 59, 111, 163, 203 s), gas đúng. Lớp phủ gốc (dãy số giá trị) vẽ ở mép trên phần tử: từ vạch con trỏ tới x = 310, y 37…72 — đè lên hàng mốc TP/DE/FCs. Vạch con trỏ y 75…483.
- **`ShowDTBar=1` (CURSORB):** giá trị chép vẫn khớp (t = 12 và 30); lớp phủ ở cùng chỗ; thanh thời gian chiếm khoảng 20 px đáy (vạch con trỏ tới y 465).
- **Tiếng Việt (CURSORV):** bộ mô phỏng không đổi được ngôn ngữ lúc chạy (giới hạn đã ghi ở `mo-phong-hmiapp.md` dòng 159–160) → không kiểm được ở E3. Lớp phủ chỉ có số và giờ.
- **20 bước CURSOR-PROOF của Codex:** đã làm 01 (từ v26, không phải v27 — v26 là nguồn của v28), 02, 03, 05 (4 đường cùng lúc, chưa có thẻ số), 06, 07, 08, 09, 10, 11, 12, 14, 19. Chưa làm: 04 (xem trang thuộc tính trong DIAScreen — cấm bấm giao diện), 13 (tiếng Việt lúc chạy — giới hạn bộ mô phỏng), 17 và 18 (áp vào bản v28 thật ở AP2). 15, 16 không cần vì 14 đạt. 20: giữ mức E3.
- **Kết luận:** ✅ B8 làm được, không cần firmware.
- **Ảnh hưởng:** phần tử 9.1 phải đặt sao cho 40 px trên cùng không chồng hàng mốc; giá trị tại con trỏ hiện bằng thẻ số riêng đọc `$961…$966`.

### 2.14 T-HB
- Không có tham số hệ thống báo trạng thái truyền thông trong Lua hay macro.
- HB (đếm số lần macro đồng hồ chạy): cờ không bao giờ bật, vì macro đồng hồ chạy ≈ 0,65 s/lần chứ không phải 0,1 s → PH-27.
- HB2 (dùng `GETSYSTEMTIME`, đếm giây thật): giây rang chạy đều 7 s → cờ 0; ngừng gửi → cờ bật ở 3,09 s; gửi lại → cờ về 0; W40001 = 0, hoặc chưa nạp (W40082 = 0), hoặc đã xả (W40083 ≠ 0) → cờ 0 đúng như thiết kế.
- **Kết luận:** 🟨 HMI tự báo "mất nhịp board" được trong khoảng từ nạp tới xả. Máy rảnh và trước nạp phải chờ nhịp tim của FW-02.
- **Bẫy:** dịch lại cả macro đồng hồ làm sai 1 byte cờ ở dòng `CALL 11` → chỉ nối thêm bản ghi vào cuối macro (`_noi_macro_dong_ho`) → PH-24. `GETSYSTEMTIME` ghi năm, tháng, ngày, thứ, giờ, phút, giây vào 7 word liền nhau.

### 2.15 T-KPD
- `KeyPadLeft/Top/Right/Bottom` của ô nhập 6.1 = khung cửa sổ bàn phím. Mặc định x 258…768, y 100…497. Đặt (60,120)–(420,560) → bàn phím nằm đúng chỗ, phím co giãn theo (`to_ban-phim.png`). Để `TitleHeight=0` thì chữ tiêu đề bị cắt → PH-31.
- Bàn phím tự hiện khoảng cho phép theo đơn vị hiển thị ("0.0 ~ 250.0"). Nhập quá giới hạn → hộp "Error: Exceed the limit" [OK], giá trị không đổi.
- Xác nhận ba phát hiện của AP0b bằng mô phỏng: PH-16 (`$M32` chỉ nhận 0…7.0; nhập 30 bị từ chối), PH-14 (sửa mốc DE → `$M4` 30 → 0), PH-13 (xoá hồ sơ ô 5: `$M100` bị xoá, `$M220` còn nguyên), PH-12 (W40084 = 50 → cân đích bị kẹp về 50; đèn cân thấp bật khi W40084 = 40, tắt khi 300 và khi 50).
- **Kết luận:** ✅ R-NAV-07 làm được: bàn phím đặt ở vùng không che BT/ET.

---

## 3. Luật runtime đã đo (đưa vào skill ở AP7)

- Đường 10.1: `Style` = (hướng << 8) | bề dày; `LineStyle` = đầu mút; không có nét đứt.
- Khung 10.2: `BorderType` 0…5 × `BdrDashType` 0…5 luôn ra viền liền 1 px; `BorderType=6` = không viền.
- Cỡ chữ lớn rời rạc: 40, 48, 64, 72, 96.
- Phần tử vẽ lúc chạy dùng TTF do DIAScreen đóng gói; chữ tĩnh là bitmap dựng lúc biên dịch.
- `PictureOffset` = vị trí byte của bản ghi ảnh trong kho (tính cả 15 byte đầu); đổi ảnh phải đổi cả khoá này.
- `VisibleCondition=1` hiện khi bit = 0; `=0` hiện khi bit = 1.
- Địa chỉ khoá liên động phải là coil.
- Toạ độ theo địa chỉ: model DOP-110WS không hỗ trợ.
- Màn phụ vẽ đặc; không có nền mờ.
- Bàn phím số: đặt được khung; nhớ đặt cả `TitleHeight`.
- Đồ thị 9.1: `EnableAnchorLine=1` + `ValueCopyAddrN`; lớp phủ gốc ở 40 px trên cùng; không ẩn/hiện kênh lúc chạy; không nhận `VisibleVar`; "Time-lapse" là nén điểm mẫu.
- Đồ thị X-Y 8.2: nền luôn đặc; cờ vẽ = bit (số cờ − 1) của từ điều khiển đồ thị, cờ xoá = bit (số cờ + 7); HMI tự trả cờ.
- Khối điều khiển của project này rời rạc: màn W40050, chung W40051, đồ thị W40052, công thức W40055, số công thức W40056, hệ thống W40057. Thời gian phản hồi 0,4…2,6 s trên bộ mô phỏng.
- Macro: biến hệ thống `CurrentUserLevel`, `ACCOUNT` dùng được; `GETSYSTEMTIME` ghi 7 word; macro đồng hồ ≈ 0,65 s/lần trên bộ mô phỏng.
- Lua: chạy được, không tạo/đăng nhập tài khoản được, không có hàm vẽ.
- Bộ mô phỏng: không đổi ngôn ngữ lúc chạy; cổng Modbus TCP chỉ thấy `$0…$1023`.

---

## 4. Cập nhật bảng 51 kỹ thuật (PHU-LUC-B) — các mục đang 🔷

| Mã | Kỹ thuật | Trước | Sau AP0 | Căn cứ |
|---|---|---|---|---|
| K02 | Tên người đăng nhập | 🔷 | ✅ (E3 nhánh mặc định, E2 nhánh tài khoản) | T-USER |
| K09 | Nền mờ sau popup | 🔷 | ❌ | T-SCRIM |
| K15 | Độ mờ động | 🔷 | chưa thử — không cần cho v28 | — |
| K22 | Font nhúng | 🔷 | ✅ tự đóng gói; DeltaSans không có | T-FONT |
| K25 | Icon SVG gốc | 🔷 | ❌; giữ 🟨 PNG | T-SVG |
| K27 | Đường đổi màu theo địa chỉ | 🔷 | chưa thử — không cần cho v28 | — |
| K28 | Nét đứt | 🔷 | ❌; 🟨 PNG | T-DASH |
| K32 | Công tắc trượt có hiệu ứng | 🔷 | chưa thử — v28 dùng ảnh | — |
| K37 | Tìm kiếm trong danh sách | 🔷 | chưa thử — ngoài v28 | — |
| K39 | Đường nền hồ sơ cũ | 🔷 | ❌ trên 9.1; 🟨 X-Y thay 9.1 (AP5, phải thử riêng) | T-CURVE |
| K40 | Chú thích mốc chạy theo đường | 🔷 | ❌ (model không hỗ trợ) | T-POS |
| K41 | Dải pha phía trên đồ thị | 🔷 | chưa thử; v28 dùng thanh 3 đoạn theo cờ W40094–96 | NGU-NGHIA §4 |
| K42 | Bật/tắt từng đường | 🔷 | ❌ | T-CURVE |
| K43 | Vòng đếm ngược | 🔷 | ✅ | T-ARC |
| K44 | Bảng cảnh báo lọc ngày, sắp xếp | 🔷 | phần lọc/sắp xếp chưa thử (AP4b); thêm ✅ cảnh báo bền bằng macro | T-ALM |
| K45 | Xuất PDF | 🔷 | chưa thử — ngoài v28 | — |

---

## 5. Dự thảo đề nghị thay đổi kế hoạch — CHƯA ghi nhật ký, ghi khi viết báo cáo G0

| Số dự kiến | Nội dung | Lý do | Phương án đề nghị |
|---|---|---|---|
| ĐNTĐ-01 | Bỏ "nét đứt" khỏi R-COL-06, R-CUS-B9 và K28 | T-DASH ❌ | Đường nền/đường REF vẽ nét liền màu nhạt; đường nối thẻ ↔ thiết bị dùng PNG hoặc nét liền |
| ĐNTĐ-02 | Bỏ dòng "SVG gốc" ở §5.5 | T-SVG ❌ | Icon PNG vẽ sẵn đúng cỡ; cấm kéo giãn lên |
| ĐNTĐ-03 | Hộp xác nhận không có nền mờ | T-SCRIM ❌ | Màn phụ nhỏ, đặt tránh BT/ET |
| ĐNTĐ-04 | Không có nhãn mốc chạy theo đường (K40) | T-POS ❌ | Hàng mốc cố định + thanh tiến trình theo cờ W40094–96 |
| ĐNTĐ-05 | Chú giải không bấm được; B9 (AP5) phải thiết kế lại | T-CURVE ❌ | v28: chú giải chỉ hiển thị. AP5: thử riêng phương án X-Y trước khi nhận lời với khách |
| ĐNTĐ-06 | Font và thang chữ | T-FONT | Bỏ DeltaSans; AP1 chọn Arial hoặc Noto Sans; cỡ lớn chỉ 40/48/64/72/96; quét cỡ dưới 40 ở đầu AP1 |
| ĐNTĐ-07 | Báo mất nhịp board tạm bằng macro HMI | T-HB 🟨 | Đưa macro HB2 vào AP3 (chỉ giữa nạp và xả); phần còn lại chờ FW-02 |
| ĐNTĐ-08 | Cảnh báo nghiêm trọng bền bằng macro HMI | T-ALM2 ✅, PH-05 | Đưa vào AP4, không chờ firmware |
| ĐNTĐ-09 | Con trỏ đồ thị (B8) vào v28 | T-CURSOR ✅ | `EnableAnchorLine` + `ValueCopyAddr` + thẻ số; chừa 40 px trên cùng của đồ thị |

---

## 6. Bản thử thêm trong phần cuối phiên (chưa có trong danh sách cũ)

| Bản | Mã băm | Nội dung | Kết quả |
|---|---|---|---|
| OTL30A-T-CURVE2 | `d4f043d06ba2f7bd` | `OffsetVar5/6` | không tác dụng |
| OTL30A-T-CURVE3 | `505f49e3b9fea1c5` | `EnableTimeLapseCurve=1` | không khác v26 |
| OTL30A-T-CURVE4 | `ad0d6a98851a1d8b` | X-Y 8.2 đè lên 9.1, `Translucent=1` | vẽ được, nền đặc |
| OTL30A-T-CURVE5 | `e5f658e3435b82ee` | như trên + `RefereceCurve=1` | thêm vạch giới hạn |
| OTL30A-T-CURVE6 | `a504781e08318a21` | như CURVE4, `Translucent=0` | nền đặc |
| OTL30A-T-CURVE7 | `293c4c3173a0a159` | chèn `VisibleVar` vào 9.1 | bị bỏ qua |
| OTL30A-T-CURSORB | `f15ac877f85b2697` | CURSOR + `ShowDTBar=1` | đạt |
| OTL30A-T-CURSORV | `2bc218918e172285` | CURSOR + ngôn ngữ mặc định VI | bộ mô phỏng vẫn hiện EN |

Tổng số bản thử AP0 trong `thu-nghiem\`: 34 file `OTL30A-T-*.dpa` (không tính `OTL30A-T-ALM15.dpa` của FW-01). Mã băm từng bản nằm trong file `.json` cùng tên. Bản dịch ở `F:\Project\112_Quanly\mcp-dpa\emu\builds\OTL30A-T-<mã>\`.

Script thêm: `do_co_xy.py <build>` (dò cờ vẽ/xoá của đồ thị X-Y). `build_T.py` thêm mã CURVE2…7, CURSORB, CURSORV; `chay_T.py` thêm CURVE2, CURVE3, CURVE4, CURVE7, CURSOR3.
