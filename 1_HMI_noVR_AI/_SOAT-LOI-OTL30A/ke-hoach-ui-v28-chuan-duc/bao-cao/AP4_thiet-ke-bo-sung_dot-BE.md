# AP4 bước 0 — Thiết kế bổ sung, đợt B–E (màn 19, 10, hộp 11/16/17/18/20, màn 14, 15, 1)

| | |
|---|---|
| Lệnh | L34 (06/10/2026, trả lời 2 câu đầu phiên): "Làm thiết kế B–E" — chỉ mockup + hồ sơ để chủ máy duyệt, **chưa dựng `.dpa`**; "Giữ cả 5" chỗ lệch mockup của AP4A |
| Công cụ | `thiet-ke\ap4\ve_ap4_be.py` — chỉ import `v28_layout.py` (G1) và `ve_ap4.py` (đợt A), không sửa hai file đó |
| Kiểm | `kiem_mockup.kiem` K1–K12 trên 23 mockup: **đạt** (ngoại lệ đã có: ABW-01 trục đồ thị, ABW-02, ABW-03, ABW-04). Soi bằng mắt cả 23 ảnh |
| Mockup | `thiet-ke\ap4\mockup\` — B1, C1, D1…D7, E1, E2 (VI + EN); E1 thêm bản đang có mẻ; tờ ghép `to_BE_VI.png`, `to_BE_EN.png` |
| Dùng lại mockup G1 | Màn 6/12/13 → mockup 04 (12, 13 chỉ khác địa chỉ hồ sơ 11–20, 21–30 và số trang). Màn 23 → mockup 06. Hộp 8 → mockup 05 |

## 1. Hiện trạng v26 của đợt B–E

| Màn | Kiểu v26 | Nội dung chính |
|---|---|---|
| 19 | màn phụ ~974 px | Bảng 4 giai đoạn × Target / Live / % MATCH; macro chu kỳ tính `$3010…$3033` từ W40068…81 và W40103…118 |
| 10 | màn phụ | Đồ thị lịch sử 9.2 (852 × 520) + nút về màn 5 |
| 8, 11 | hộp 324 × 170 | "Delete profile?" / "Delete all profiles?" — W40018 / W40019, Cancel `$777` |
| 16 | hộp | "You will overwrite the following program" + số hồ sơ W40016; Yes / No (W40152). Mở khi bấm START ở rang thường đã chọn hồ sơ (`macro-v26.txt:207-216`) |
| 17, 18 | hộp | "You have switched to automatic / manual roasting mode" + OK (W40152) |
| 20 | hộp | "The tuning process is ongoing!" + thanh W40125 + **Close** (W40150; macro ghi W40032 = 0, `:650-653`) |
| 14 | hộp ~440 × 320 | BT W40061, đích `$M52`, đặt nhiệt `$M52` 150…230 (khoá B2) + nút ±, đặt thời gian `$M51` 2…60 min (khoá B2) + nút ±, thanh W40125, START W40040 |
| 15 | màn chính | Ngày giờ (MM/DD/YY), "TOUCH TO LOGIN" (cấp 1 → màn 2) |
| 1 | màn phụ 700 × 496 | Tiêu đề, thanh cảnh báo 11.1 (→ 23), Switch to AUTO (W40023, B2), Settings (→ 5, cấp 2), Preheat (→ 14), PC Control (W40014, B2), Auto mode (→ 3), cân W40084 + đèn W40124, cân đích `$M32`, Auto loader `$M33`, thổi cấp liệu `$M14`, thẻ PROFILE `$M1000` (→ 6), Mix + cool `$M22`, 6 công tắc: Loader W40006, Destoner W40010, Afterburner W40012, Drum + Air W40003, Mixer W40004, Cooling W40005, nút đóng `$777` |

## 2. Đề nghị (ĐNTĐ, chờ duyệt — A = Claude đề nghị)

| ĐNTĐ | Nội dung | Phương án |
|---|---|---|
| 47 | Màn 19 — bố cục | **A:** màn phụ 1024 × 514 nhóm Hồ sơ (ô "Hồ sơ" thanh dưới tô sáng): bảng 4 giai đoạn, mỗi dòng có tên + "Nạp → DE"…; số 32 đậm. Cột phải: thẻ "Cách đọc cột %", thẻ "Hồ sơ đang so" (tên `$M1000` + số W40016, giờ mẻ W40068/69 — **3 ô hiển thị mới**). B: chỉ bảng, không thêm ô |
| 48 | Màn 19 — nghĩa cột "% MATCH" (**PH-91**) | Macro tính `mẻ ÷ hồ sơ × 100`, không phải độ khớp; giai đoạn chưa tới hiện 00:00 và 0 %. **A:** đổi nhãn "Mẻ / hồ sơ" + thẻ cách đọc, giữ macro. B: sửa macro thành độ lệch (± %) |
| 49 | Màn 10 — nhật ký rang | **A:** đồ thị lịch sử rộng hết thân màn (8…1016), màu kênh theo token (BT xanh, ET đỏ, gas tím); nút "Trước" về **màn 9** (v26 về 5 dù mở từ 9). Trục do phần tử 9.2 tự vẽ — mockup chỉ gần đúng. Kênh và bộ đệm giữ như v26 (đọc ở bước dựng) |
| 50 | Hộp 11, 16, 17, 18 theo mẫu hộp 05 (G1) | **A:** 420 × 240 tại L['hop'], tiêu đề nền tối + icon, nút chính bên phải mặt đậm trung tính (D1). Hộp 16 thêm tên hồ sơ (`$M1000`) và câu hậu quả "Bấm Ghi đè: mẻ bắt đầu ngay"; 17/18 thêm 2 dòng giải thích, nút "Đã hiểu" |
| 51 | Hộp 20 — nút "Close" (**PH-92**) | Close thực chất **dừng dò** (W40032 = 0). **A:** đổi chữ thành "Dừng dò", mặt viền đậm như nút Dừng chương trình. B: thêm nút "Ẩn hộp" không dừng (thêm phần tử) |
| 52 | Màn 14 — làm nóng lồng | **A:** màn phụ cài đặt 1024 × 514 (mở từ màn 1). Trái: BT 48 đậm, đích, thanh tiến trình, trạng thái + lưu ý. Giữa: hai thẻ − / giếng / + (70 · 116 · 70, khe 14). Phải: nút "Bắt đầu / Dừng làm nóng" + nguồn điều khiển (gas, gió tự động; trống theo thợ — NGU-NGHIA mục 8). Dòng "Khoá khi đang có mẻ" chỉ hiện khi B2 = 1. **Khoá cả nút ± theo B2 (PH-90)** |
| 53 | Màn 15 — màn khoá | **A:** không thanh điều hướng/dock (đang khoá thì không vận hành) — lệch K9/R-NAV-01 có chủ đích → **ABW-06**; ngày dạng DD/MM/YYYY (v26 MM/DD/YY); không dùng đỏ thương hiệu |
| 54 | Màn 1 — "Cài đặt · Chức năng máy" (sửa **PH-74** che BT) | **A:** màn phụ 1024 × 514 ở (0, 0) như đợt A, lưới 3×3: Làm nóng lồng · Điều khiển từ PC (B2) · Làm nguội sau xả `$M22` / Khối lượng trên cân + đèn · Khối lượng hút mỗi mẻ `$M32` · Hút liệu tự động `$M33` / Hút liệu W40006 · Tách đá W40010 · Trống + quạt hút W40003. Nút "Thông số" (→ 5, cấp 2) ở hàng tiêu đề, rộng 104 px cho chữ EN "Parameters". Hút liệu và Trống + quạt hút giữ khoá B6 như ĐNTĐ-30 (ẩn biển cấm) |
| 55 | Màn 1 — bỏ 8 phần tử có chức năng | **A:** thanh cảnh báo 11.1 (đã có huy hiệu + "Cảnh báo"); Switch to AUTO (nút chế độ màn 2, khoá B12 — hai nơi hai luật khoá); Auto mode (→ màn 3, kiểm màn 3 còn trong v28 ở bước dựng); thẻ PROFILE (đã có ở màn 2 + "Hồ sơ"); Cooling, Mixer, Afterburner (**trùng dock** — cùng W40005, W40004, W40012); nút đóng `$777` (đóng bằng thanh điều hướng). B: giữ tất cả, chỉ đổi mặt |
| 56 | `$M14` sang màn 30 | **A:** "Thời gian thổi cấp liệu (s)" là thông số kỹ thuật → thẻ thứ 2 của màn 30 (đợt A đã dựng, phải dựng lại màn 30) — mockup E2. B: giữ ở màn 1 |
| 57 | Nhãn "Trống + quạt hút" | NGU-NGHIA mục 5 ghi "Chờ xác nhận" — chủ máy chốt (mockup đang dùng) |
| 58 | Chữ mới (bảng §3) | Duyệt bảng chữ |

## 3. Bảng chữ (VI · EN) — MỚI = chưa có trong NGU-NGHIA mục 5

| Chỗ | VI | EN | Nguồn |
|---|---|---|---|
| 19 tiêu đề, cột | Hồ sơ · So sánh mẻ với hồ sơ · Giai đoạn · Hồ sơ · Mẻ này · Mẻ / hồ sơ | Profiles · Batch vs. profile · Phase · Profile · This batch · Batch / profile | MỚI |
| 19 dòng | Sấy khô (Nạp → DE) · Maillard (DE → FCs) · Phát triển (FCs → Xả) · Tổng thời gian rang (Nạp → Xả) | Drying · Maillard · Development · Total roast time | MỚI (nghĩa: macro `:578-593`) |
| 10 | Cài đặt · Nhật ký rang · Trục ngang: giờ của panel | Settings · Roast log · Time axis: panel clock | MỚI (tên nút ở đợt A) |
| 11 | Xoá toàn bộ hồ sơ? · Cả 30 hồ sơ và tên hồ sơ sẽ bị xoá. · Không khôi phục được. · Huỷ · Xoá toàn bộ | Delete all profiles? · All 30 profiles and their names are deleted. · This cannot be undone. · Cancel · Delete all | MỚI (nghĩa: NGU-NGHIA dòng 60) |
| 16 | Ghi đè hồ sơ 05? · Mẻ rang thường sẽ ghi vào hồ sơ này. · Bấm Ghi đè: mẻ bắt đầu ngay. · Ghi đè | Overwrite profile 05? · This manual batch is saved here. · Overwrite starts the batch now. · Overwrite | MỚI |
| 17 | Đã chuyển sang RANG TỰ ĐỘNG · Mẻ sau chạy theo hồ sơ đang chọn. · Gas do máy điều khiển. · Đã hiểu | Switched to AUTO ROAST · Next batch follows the selected profile. · Gas is controlled by the roaster. · OK | MỚI |
| 18 | Đã chuyển sang RANG THƯỜNG · Thợ điều khiển gas, gió, trống. · Mẻ được ghi lại để làm hồ sơ. | Switched to MANUAL ROAST · You control gas, air and drum. · The batch is recorded as a profile. | MỚI |
| 20 | Đang dò PID gió · Gió quét tự động để tìm thông số. · Tiến trình · Dừng dò | Air PID tuning running · Air is swept to find the parameters. · Progress · Stop tuning | MỚI |
| 14 | Cài đặt · Làm nóng lồng · Đích … °C · Đang làm nóng / Đã dừng · Nhiệt độ đích (°C) · Thời gian làm nóng (phút) · Bắt đầu / Dừng làm nóng · Gas và gió do máy điều khiển; trống theo thợ. · Lưu ý: Bấm Bắt đầu mẻ thì làm nóng dừng, gas giữ nguyên. Không chạy khi đang dò PID gió. | Settings · Preheat · Target … °C · Preheating / Stopped · Target temperature (°C) · Preheat time (min) · Start / Stop preheat · … | MỚI (nghĩa: NGU-NGHIA dòng 48, 74, 306; đơn vị phút = nhãn v26, E1) |
| 15 | Màn hình đang khoá · Đăng nhập để vận hành máy. · Chạm để đăng nhập · Đăng nhập xong: về màn vận hành. | Screen locked · Log in to operate the roaster. · Touch to log in · After login: operation screen. | MỚI |
| 1 | Cài đặt · Chức năng máy · Thông số · Mở làm nóng lồng · Điều khiển từ PC · Làm nguội sau xả (s) "0 = không tự làm nguội" · Khối lượng trên cân (kg), Đèn cân, Cân đủ / Cân thấp · Khối lượng hút mỗi mẻ (kg) "Không vượt số trên cân" · Hút liệu tự động · Hút liệu · Tách đá · Trống + quạt hút + câu hậu quả từng thẻ | Settings · Machine functions · Parameters · … | MỚI (nghĩa: NGU-NGHIA dòng 44, 46, 47, 50, 67, 145; macro `:254-257`) |
| 30 | Thời gian thổi cấp liệu (s) | Feeder blow time (s) | MỚI |

## 4. Phát hiện (ghi, không sửa trong gói — trừ PH-89)

| PH | Nội dung | Xử lý |
|---|---|---|
| PH-89 | `b0_kiem_moc_goc.py` không biết mốc `thu_vien_AP4A` (L33 ghi mốc nhưng không thêm tên vào danh sách chọn) → đầu phiên B0 báo DỪNG giả; 6 file "lệch" đều khớp đúng mốc AP4A | **Đã sửa** (hoàn tất bước ghi mốc của L33): thêm `thu_vien_AP4A` đầu danh sách; B0 đạt |
| PH-90 | Màn 14 v26: ô `$M52`, `$M51` khoá B2 nhưng 4 nút ± (1.8 / 1.9) không khoá → đang có mẻ vẫn chỉnh được nhiệt / thời gian làm nóng bằng ± | ĐNTĐ-52 |
| PH-91 | Màn 19: "% MATCH" = tỉ lệ thời lượng mẻ ÷ hồ sơ | ĐNTĐ-48 |
| PH-92 | Hộp 20: "Close" dừng dò PID gió, không chỉ đóng hộp | ĐNTĐ-51 |
| PH-93 | Màn 10 v26: nút quay lại về màn 5 dù mở từ màn 9 | ĐNTĐ-49 |
| PH-94 | Màn 1 v26: 3 công tắc Cooling / Mixer / Afterburner trùng dock màn 2 (cùng địa chỉ) | ĐNTĐ-55 |
| PH-95 | `$M32` cân đích khoảng 0…7 trên máy 30 kg (= PH-16 cũ) và W40084 hiện gấp 10 (= PH-12 — chủ máy chốt giữ như v26 ở G0b) — mockup vẽ số đúng thang để dễ đọc; bản dựng sẽ hiện như v26 | ghi nhận |

Bẫy bộ vẽ (mockup, không ảnh hưởng `.dpa`): `Ve.luu` dán icon sau cùng → icon của màn nền nằm dưới hộp lòi lên trên hộp (soi ảnh D5 lượt 1). `hop_xn` bỏ icon giao với hộp. Mockup 05 (G1) đã kiểm: không có icon dưới hộp.

## 5. Sau khi duyệt

Dựng theo đợt (cùng cách L33): B (19 + DNTD-11b ô `$M23` màn hồ sơ, gỡ vi phạm bộ gác 2:74) → C (10) → D (11, 16, 17, 18, 20, 14, 15) → E (1, màn 30 dựng lại nếu ĐNTĐ-56 = A). Mỗi đợt: dựng → validate → bộ gác → lint chính xác → chạm HMIApp → soi ảnh → báo. Report List, đồ thị lịch sử 9.2 và đăng nhập cần panel thật để kiểm chức năng.

## 6. Quyết định của chủ máy — L35 (06/10/2026, 32 câu hỏi)

| Mục | Quyết định |
|---|---|
| ĐNTĐ-54 màn 1 1024×514 | **Duyệt A** |
| ĐNTĐ-55 bỏ phần tử màn 1 | **Duyệt A đủ 8 phần tử** (L36, hỏi lại chỗ lệch): bỏ Switch to AUTO, thanh cảnh báo 11.1, Auto mode, thẻ PROFILE, 3 công tắc trùng dock (Làm nguội, Tay đảo, Buồng đốt khói), nút đóng `$777`. L35 từng chọn giữ 3 công tắc — L36 đổi lại |
| ĐNTĐ-59 màn 1 thành 2 trang | **HUỶ (L36)** — màn 1 một trang 9 thẻ đúng mockup E1 |
| ĐNTĐ-56 `$M14` → màn 30 | **Duyệt A** (dựng lại màn 30) |
| ĐNTĐ-57 nhãn W40003 | **"Trống + quạt hút" / "Drum + exhaust fan"** |
| Khoá B6 màn 1 | Giữ khoá, ẩn biển cấm (như ĐNTĐ-30) |
| ĐNTĐ-60 (mới) ô cân W40084 | Firmware gửi ×100 (`Modbus_Master.h:868-870`) → ô hiển thị **2 số lẻ**, hiện đúng kg. Thay quyết định "như cũ" ở G0b (PH-12) — **chủ máy chốt L36** |
| ĐNTĐ-61 (mới) 2 macro cân | **Sửa cả hai cho đúng thang:** kẹp `$M32 × 10 ≤ W40084`; đèn cân thấp W40084 < **450** (= 4,5 kg) |
| ĐNTĐ-62 (mới) dải `$M32` | **0.0 … 30.0 kg** (thang ×10, 1 số lẻ — `Program.h:2445-2482`: lượng hút ra mỗi lần) |
| ĐNTĐ-52 màn 14 + PH-90 | **Duyệt A, khoá cả nút ± theo B2.** Đơn vị `$M51` = phút đã kiểm (`Preheat_PID.h:654`, E2) |
| ĐNTĐ-47, 48 màn 19 | **Duyệt A:** nhãn "Mẻ / hồ sơ", giữ macro; thêm 3 ô hiển thị |
| ĐNTĐ-63 (mới) giai đoạn chưa tới | Hiện **"--:--" và "--"** theo mốc đã ghi nhận (W40094…96), không sửa macro tính |
| ĐNTĐ-49 màn 10 | **Duyệt A**, nút Trước về màn 9 |
| ĐNTĐ-51 hộp 20 | **"Dừng dò"**, một nút |
| ĐNTĐ-50 hộp 11/16/17/18 | **Duyệt A**; 17/18 giữ, bắt bấm "Đã hiểu"; 8/11 = hộp xác nhận + cấp 2 |
| ĐNTĐ-53 màn 15 | **Duyệt A, ABW-06**; ngày **DD/MM/YYYY**; về màn khoá **chỉ khi bấm Khoá** |
| ĐNTĐ-58 chữ mới | **Duyệt cả bảng** §3 |
| Cách làm | Dựng **B → C → D → E liền**, mỗi đợt kiểm đủ, báo một lần; gặp lỗi chặn / cần quyết thì dừng hỏi. Kiểm panel thật (Report List, 9.2, đăng nhập) **sau E**. Repo git riêng **F:\Project\113_HMI** (chỉ trên máy, `core.autocrlf=false` để giữ mã băm), commit từng đợt — mốc đầu `f03b77d` |
### Hỏi lại chỗ xung đột — L37 (06/10/2026)

| Mục | Quyết định |
|---|---|
| ĐNTĐ-61 ngưỡng đèn cân (thay câu 14 "4,5 kg") | **24 kg, khớp firmware**: `LOADER_MIN_NETW` = 30 × 80 % (`Config.h:274-275`); dưới mức này hút tự động báo lỗi và tắt START, chuỗi mẻ dừng (`Program.h:2110-2115, 2210-2213`). Macro: W40084 < 2400. Hằng trong HMI theo máy 30 kg — firmware đổi thì sửa HMI. Chữ đèn: "Hút tự động · Đủ (≥ 24 kg)" |
| ĐNTĐ-64 (mới) bảo vệ màn hình | v26/AP4A tắt đèn nền sau **1 phút** không chạm → đổi **30 phút** (`SaveScrDelayTime`). Còn rủi ro: mẻ dài, thợ không chạm 30 phút thì màn tối — chủ máy chấp nhận |
| Chữ thẻ "Hút liệu tự động" (sửa lỗi của Claude) | "Rang tự động từ 2 mẻ: hút sau DE" + "Cân < 24 kg thì dừng chuỗi mẻ" (`Program.h:2197-2213`: chỉ khi `STT_PROGRAM_AUTO` và `loop_R > 1`) |
| Phát hiện | Màn khởi động v26/AP4A = **màn 2** (không phải 15) → "về màn khoá chỉ khi bấm Khoá" khớp. AP4A **không còn màn 3** → nút "Auto mode" màn 1 đang trỏ vào màn không có (đã duyệt bỏ) |
## 7. Thi công — L38 (đợt B xong) và L39 (đợt C: đã hỏi, CHƯA dựng) — 06/10/2026

**Đợt B XONG:** `_script\ui_g4b.py dung B` -> `OTL-30A-AI-1006-v28-AP4B.dpa` (commit `9a35b4d`). Bộ gác 0 vi phạm chức năng / 0 kiểu / 0 nợ bàn giao (2:74 hết nợ nhờ DNTD-11b); biên dịch đạt; chạm HMIApp `thu-nghiem\AP4\kiem_be.py B` 26/26 (lượt cuối); ảnh `xem-B\` đã soi. Mục cho phép mới (`script\sua_cho_phep_l38.py`, bản trước `luu-tru\truoc-L38\`): NAV-02/01 mở rộng (đóng 5, 24, 25, 9, 30, 1, 10, 14, 19), NAV-03a…c, DOCK-04a…g (thanh dưới chép sang 6/12/13/23), KHOA-B2b (30 nút chọn ẩn biển cấm), KHOA-XOA (nút Xoá ẩn biển cấm + icon khoá), DNTD-11b 3 trang, TT-AP4B, MP-01 + 19, TB-01 (tắt IsUseTitleBar 19, 8, 11, 14, 20), VH-02, CMP-01 (cờ $3041…$3044 nối cuối macro đồng hồ), nhãn PH-60.

**Phát hiện L38:** PH-99 macro chu kỳ màn 19 (v26) gán `$3030 = 0` rồi mới tính -> cột % có lúc nháy 0 % · PH-100 HMIApp phát lại lần chạm nút chuyển màn cũ (chuỗi lật trang rồi mở 13, chạm Vận hành ra 12) — **v26 gốc bị y hệt** (`thi_nghiem_man13b.py`) -> kiểm panel thật · PH-101 đèn khoá đọc coil hiện trễ ~1–2 s sau khi mở màn (chữ ẩn/hiện cùng coil hiện ngay; khoá thật không trễ) · B4 do macro nền v26 ghi (= 1 khi đang có mẻ hoặc W40016 = 0).

**Đợt C — lệch phát hiện khi chuẩn bị dựng (PH-102…104), chủ máy trả lời L39:**
- PH-102: màn 10 v26 là **bảng số 9.2** (9 cột, bộ đệm lịch sử 1), không phải đồ thị — hồ sơ B–E mô tả nhầm, mockup C1 vẽ đồ thị. **L39: 2 tab — Đồ thị (đọc cùng bộ đệm) + Bảng số (9.2 v26).**
- PH-103: v26 **không có màn cảnh báo**; nút "Cảnh báo" mở màn 23 = **nhật ký thao tác 9.5**; bảng cảnh báo duy nhất là dải 11.1 (1:32) trên màn 1 (đã duyệt bỏ). **L39: màn 23 theo mockup 06** — tab Cảnh báo (chép 11.1 phóng to + bảng đang có 11.2 nhập từ ví dụ Delta như T-ALM), tab Thao tác (9.5), tab Số liệu mẻ (-> màn 10); dải 11.1 màn 1 vẫn bỏ.
- **L39: làm R-ALM-05 trong đợt C** — macro chốt nối cuối macro đồng hồ (`IF W40041 >= 401` và `<= 430` -> `$990`), dòng "CHỜ XÁC NHẬN" kích theo `$990` cho các mã nghiêm trọng ĐANG CÓ dòng ở v26: **401…412** (413…430 chưa có dòng — việc FW-01/HMI 15 dòng), nút "Xác nhận đã xem" ghi `$990 = 0`.
- PH-104: **9.1, 9.2, 9.5, 11.1 không có khoá ẩn/hiện** -> tab trong một màn KHÔNG làm được bằng ẩn/hiện; mỗi tab là MỘT MÀN, chuyển tab bằng nút chuyển màn (bản sao 5:24 / 2:87). Cần ~2 màn mới (Đồ thị nhật ký, Thao tác) — số màn trống: 3 (đã xoá ở AP3 — tránh), 4, 7, 21, 22, 26…29.
- **Việc kế tiếp (chưa làm):** (1) mở bộ gác `ui_guard2.py` (có lệnh L39, ghi mốc mới, ca phá + ca đúng): mục `them_man` (màn mới được khai) và `canh_bao_chot` (khối [Alarm] = khối cũ giữ từng byte + dòng nối thêm là bản sao dòng mã 401…430, chỉ khác `AlarmVar=$990` + chữ); (2) chọn phần tử gốc cho nút "Xác nhận đã xem": v26 chỉ có nút 1.5 (đa trạng thái), 1.8/1.9 (±), 1.10 (chuyển màn) — **không có nút đặt hằng**; phương án: nhập nút đặt giá trị từ ví dụ Delta (`el_import`) hoặc 1.5 ghi `$990` + macro sau ghi `$990 = 0`; cần thử trên HMIApp trước; (3) dựng đợt C, rồi D, E.

## 8. Thi công — L40 (06/10/2026, "làm tiếp đi"): việc (1) và (2) của đợt C XONG, CHƯA dựng màn nào

**(1) Bộ gác `_script\ui_guard2.py` mở thêm 3 luật** (ca phá + ca đúng trong `test_v28.py don_vi_l40`, 26 ca):
- `them_man` — màn mới phải khai; khoá cấp màn + macro màn giống hệt màn mẫu `nhu_man`; phần tử chép nguyên từ màn mẫu được nhận, phần tử khác phải qua `them_phan_tu`; mục gắn màn phải trùng mục của màn mẫu; lỗi hình học sẵn có của màn mẫu không tính là lỗi mới (lỗi MỚI trên màn chép vẫn bị bắt). Mục: **C-MAN-01** màn 21 ← 10 (tab Đồ thị), **C-MAN-02** màn 22 ← 23 (tab thứ hai của màn cảnh báo).
- `canh_bao_chot` — khối `[Alarm]` giữ nguyên từng byte phần cũ; phần nối chỉ gồm dòng đánh số liên tiếp từ 276, mỗi dòng là bản sao dòng mã 401…430 đang có (kích theo W40041), chỉ khác `AlarmVar=$990`, chữ (phải mang đúng mã) và màu; mỗi mã một dòng. Mục **ALM-05d**.
- `nhu_mau` — phần tử gốc lấy từ file ví dụ Delta (đúng mã băm khai trong mục) khi v26 không có loại cần dùng. Mục **ALM-05b** = nút đặt giá trị 1.7, chỉ khác `WriteVar=$990`, `SetValue=0`, màn 23 / 22; nhãn được phép "Acknowledge / Xác nhận đã xem / Xác nhận".

**(2) Nút "Xác nhận đã xem"** = nút đặt giá trị **1.7** nhập từ `Alarm function - EN.dpa` màn 8 phần tử 26 (v26 không có 1.7). File ví dụ một ngôn ngữ: State thiếu khối ngôn ngữ 1 và khối tô nền — `_script\ui_g4c.py nhap_nut17()` chèn đúng chỗ Delta lưu (chép bố cục State nút v26 2:92), xoá macro chỉ có chú thích của nút mẫu. Thử HMIApp `thu-nghiem\AP4\thi_nghiem_nut_17.py` **12/12**: mã 410 → `$990 = 410`; mã về 0 → vẫn 410; chạm → 0 (W40041 không đổi); mã 401 còn thì macro chốt lại ngay (đúng ý R-ALM-05); tiếng Việt hiện "Xác nhận đã xem", chạm vẫn xoá. Ảnh `thu-nghiem\AP4\nut17\to_nut_en_vi.png` đã soi.

**Kiểm:** `test_v28.py don-vi` 286/286; bộ gác trên bản AP4B vẫn 0/0/0; mốc thư viện mới `thu_vien_AP4C`; B0 đạt. Hai ca cũ đổi kỳ vọng (vẫn bị chặn, chỉ đổi tên lý do): CX-02 (sửa chữ dòng cảnh báo cũ → "phần cũ bị đổi"), CX-03 (nút khác loại ghi `$990` → lệch nút mẫu ALM-05b). Lưu ý: B0 đầu phiên L40 lệch 2 json vì mục cho phép đợt B (L38) chưa ghi mốc — đã đối chiếu đúng bản commit `9a35b4d`, nay nằm trong mốc AP4C.

**Việc kế tiếp (3):** dựng đợt C trong `ui_g4c.py` — xem `trang-thai.json → ap4_be_thi_cong_06_10.dot_c_viec_ke`.


## 9. Thi công — L41 (06/10/2026, "làm tiếp"): ĐỢT C DỰNG XONG + KIỂM ĐẠT

**Bản:** `OTL-30A-AI-1006-v28-AP4C.dpa` `cdcd0e68eaca8fe7` — `_script\ui_g4c.py dung` (cộng dồn A → B → C; `ui_g4b.py` không sửa, AP4B dựng lại giữ mã băm). Mục cho phép: `script\sua_cho_phep_l41.py` (bản trước ở `luu-tru\truoc-L41\`).

| Màn | Vai | Nội dung |
|---|---|---|
| 10 | màn phụ 1024 × 514, tab **Bảng số** | bảng 9.2 v26 (bộ đệm 1) trên thẻ; "Trước" = 10:2 đổi đích 5 → **9** (ĐNTĐ-49, C-NK-01) |
| 21 (mới, chép 10 — C-MAN-01) | tab **Đồ thị** | bản sao 9.1 màn 2 (2:77, cùng bộ đệm 1) bỏ con trỏ CUR-01 (C-DT-01); chú giải căn phải dưới dải 40 px |
| 23 | màn chính, tab **Cảnh báo** (mockup 06) | 11.2 "Đang có" nhập từ ví dụ Delta như T-ALM2 (C-CB-02) · 11.1 "Lịch sử" = bản sao 1:32 (C-CB-01) · thẻ xác nhận: mã chờ `$990` + nút 1.7 "Xác nhận đã xem" (ALM-05b) |
| 22 (mới, chép 23 — C-MAN-02) | tab **Thao tác** | nhật ký thao tác 9.5 v26; 9.5 bỏ khỏi 23 (C-TT-01, bằng chứng máy `thu-nghiem\AP4\C-TT-01_9.5.json`: 22:1 cùng vân tay 23:1 v26) |

Tab = bản sao nút Exit 5:24 chỉ khác đích (C-TAB-01); tab đang mở = khối + chữ tĩnh. Mọi nút điều hướng màn nền đóng thêm màn phụ 21. Cảnh báo chốt: 12 dòng 276…287 ("410 - CHỜ XÁC NHẬN - …" / "AWAITING ACK"), kích theo `$990` (ALM-05d); macro đồng hồ nối cuối `IF W40041 >= 401` và `<= 430` → `$990` (ALM-05m). Hai bảng 11.x đổi nền xám #DCDCDC của v26 sang nền thẻ trắng (chỉ khoá màu).

**Kiểm:** bộ gác 0 / 0 / 0 (854 đổi được phép) · validate đạt (23 màn) · DIAScreen dịch được · chạm HMIApp `thu-nghiem\AP4\kiem_c.py` **22/22** (tab 10↔21, 23↔22, 23/22 → 10 mở màn phụ từ màn nền, Trước → 9, Vận hành → 2 và màn phụ đóng, nút Cảnh báo màn nền đóng 21; mã 410 → `$990` = 410, mã về 0 vẫn giữ, xác nhận → 0 và dòng chờ mất khỏi bảng Đang có, mã 401 còn thì chốt lại) · `test_v28 don-vi` 286/286 · soi ảnh EN + VI 4 màn (`thu-nghiem\AP4\kiem-C\e_*.png`) · mốc `thu_vien_AP4C` ghi lại (`script\ghi_moc_l41.py`), B0 đạt.

**Phát hiện (không sửa trong lúc làm):**
- PH-105: 11.2 nhập từ ví dụ Delta chỉ một ngôn ngữ → tiêu đề cột ở tiếng Việt vẫn "No / Trigger / Message"; 11.1 v26 cũng để tiêu đề cột tiếng Anh ở cả hai ngôn ngữ. Cột Message cắt chữ dòng tiếng Việt dài (độ rộng cột là khoá chức năng — muốn nới phải có mục).
- PH-106: bài thử — gọi lại `C.man(23)` khi đang ở 23 thì lần chạm tab kế không ăn (lượt 1: 21/22); đo riêng `kiem_c_tab23.py` 6/6 đạt → lỗi của bài thử, đã sửa `kiem_c.chuyen`.
- Dải trạng thái màn 23 chưa có huy hiệu "⚠ n" như mockup 06 (giống các màn B) — chờ quyết khi làm đợt E.
- HMIApp không có dữ liệu bộ đệm lịch sử → bảng 9.2 / đồ thị 9.1 màn 10/21 hiện trống; nội dung phải kiểm trên **panel thật** (cùng Report List, đăng nhập — sau E).

**Việc kế tiếp:** đợt D (11, 16, 17, 18, 20, 14, 15). Mã kế ĐNTĐ-66, PH-107.

## 10. L42 (06/10/2026) — chủ máy trả lời 4 câu sau đợt C

| Câu | Quyết định | Đã làm |
|---|---|---|
| Tiêu đề cột bảng cảnh báo ở tiếng Việt (PH-105) | **Dịch sang Việt** | "Thời điểm / Nội dung" cho 11.2 và 11.1 (`ui_g4c.cot_bang`: 11.2 nhập từ ví dụ Delta thiếu khoá ngôn ngữ 1 → chèn `TitleTextLen<n>-001` ngay sau khoá -000). Khoá chỉ-hiển-thị |
| Cột Nội dung cắt dòng tiếng Việt | **ĐNTĐ-66: nới cột, bỏ cột STT** | 11.2 "Đang có": `EnableCol1=0`, `TimeFmt=1` (HH:MM), cột thời điểm 150 px (mục C-CB-02 `khac`, `script\sua_cho_phep_l42.py`). Đo `thu-nghiem\AP4\thi_nghiem_cot_112.py`: trên HMIApp 11.2 **luôn hiện cả ngày** — `ShowDate=0` / `ShowTime=0` không tác dụng → không rút được cột về chỉ giờ. Cột Nội dung 468 → 548 px; dòng tiếng Việt dài nhất vẫn hụt ~2 chữ cuối (bảng Lịch sử cũng vậy) |
| Ô "⚠ n" trên dải trạng thái (mockup 06) | **⚠ đỏ khi có mã chờ, chạm mở màn Cảnh báo** | làm ở **đợt E** cho mọi màn chính ($990 ≠ 0) |
| Cách làm D, E | **Dựng D rồi E liền, báo một lần** | — |

Kiểm lại sau L42: bộ gác 0/0/0, chạm HMIApp `kiem_c.py` 22/22, `test_v28 don-vi` 286/286, mốc `thu_vien_AP4C` ghi lại, B0 đạt. Bản `OTL-30A-AI-1006-v28-AP4C.dpa` `63eac22faa4ee3dc`.
PH-107: bảng Lịch sử (11.1 v26, `DateFmt=0`) hiện ngày kiểu **MM/DD/YYYY** ("10/06/2026" = 06/10) — dễ đọc nhầm; 11.2 dùng YYYY/MM/DD. Chưa sửa (khoá chức năng, cần quyết).
Mã kế ĐNTĐ-67, PH-108.

## 11. Thi công — L42 (06/10/2026, "dựng D rồi E liền, báo một lần"): ĐỢT D VÀ E DỰNG XONG + KIỂM ĐẠT

Chuỗi dựng cộng dồn A → B → C → D → E, mỗi đợt một tệp, không sửa tệp đợt trước: `_script\ui_g4d.py`, `_script\ui_g4e.py`. Mục cho phép: `script\sua_cho_phep_l42.py` (bản trước ở `luu-tru\truoc-L42\`).

**Đợt D** — bản `OTL-30A-AI-1006-v28-AP4D.dpa`, commit `f792113`

| Màn | Đã làm |
|---|---|
| Hộp 8, 11, 16, 17, 18, 20 | màn phụ 420 × 240 ở L['hop'] (HOP-01), không thanh tiêu đề hệ thống (TB-01), thanh tiêu đề tối bo hai góc trên (ảnh tĩnh), icon trắng, nút chính phải mặt đậm (D1). Nút v26 giữ nguyên chức năng / macro. Hộp 16: số hồ sơ chuyển từ tiêu đề xuống dòng tên ("05 · HOUSE-BLEND") — tiêu đề EN/VI không phụ thuộc độ rộng số. Hộp 20: "Close" → **"Dừng dò"** mặt viền đậm (ĐNTĐ-51) |
| 14 | màn phụ 1024 × 514 (MP-01): BT 48, đích, thanh tiến trình W40125 (xanh trên giếng — v26 cam/xanh chuyển sắc trên nền đen), trạng thái theo W40040, thẻ ± nhiệt độ đích $M52 / thời gian $M51, nút Bắt đầu / Dừng làm nóng. **4 nút ± khoá B2 như ô nhập (PH-90, KHOA-14)**, ẩn biển cấm, dòng "Khoá khi đang có mẻ" khi B2 = 1. "Trước" → màn 1 (VH-03) |
| 15 | màn khoá theo D7: không thanh điều hướng (ABW-06), logo ảnh v26 bỏ, nút "Chạm để đăng nhập" giữ cấp 1 → màn 2. Ngày: `DataFmt=1` của v26 **đã là DD/MM/YYYY** trên HMIApp (`thi_nghiem_ngay_53.py`: 0 = MM/DD, 1 = DD/MM, 4 = YYYY/MM/DD…) → không đổi khoá |

Kiểm: bộ gác 0/0/0 · DIAScreen dịch được · chạm HMIApp `thu-nghiem\AP4\kiem_d.py` **24/24** (Huỷ/Xoá hộp 8/11; hộp 16 Huỷ → W40001 = 0, Ghi đè → W40001 = 1 + W40151 = 1; 17/18 Đã hiểu đóng hộp; 20 Dừng dò → W40032 = 0; màn 14: + đổi $M52 khi B2 = 0, **không đổi khi B2 = 1**, nút làm nóng đổi W40040, Trước → 1, Vận hành → 2; màn 15 mở) · soi ảnh EN + VI.

**Đợt E** — bản `OTL-30A-AI-1006-v28-AP4E.dpa`

| Việc | Đã làm |
|---|---|
| Màn 1 (ĐNTĐ-54, 55) | màn phụ 1024 × 514, lưới 3×3 đúng E1: Làm nóng lồng (→ 14) · Điều khiển từ PC (B2) · Làm nguội sau xả $M22 / Khối lượng trên cân + đèn · Khối lượng hút mỗi mẻ $M32 · Hút liệu tự động $M33 / Hút liệu W40006 (B6) · Tách đá W40010 · Trống + quạt hút W40003 (B6). Lý do khoá hiện đúng lúc khoá ("Khoá khi đang có mẻ" / "Bộ điều khiển đang khoá"). Bỏ 17 phần tử (E-XOA-01, bằng chứng máy `thu-nghiem\AP4\E-XOA-01_man1.json`: mỗi phần tử còn chức năng tương đương ở màn 2 / thanh điều hướng / bản sao trên màn 1) |
| Cân (ĐNTĐ-60, 62) | ô W40084 **2 số lẻ** (28.60); $M32 dải **0.0 … 30.0** (v26 cho tối đa 7.0 — giới hạn ô 1 số lẻ tính theo số hiển thị) |
| 2 macro cân (ĐNTĐ-61) | kẹp $M32 × 10 ≤ W40084 (ô tạm $992) ở ô $M32 và bản sao $M14; đèn cân thấp W40124 khi **W40084 < 2400** (24 kg = LOADER_MIN_NETW). `ui_g3.dung` sinh lại cả macro nền từ v26 SAU móc của các đợt → vá ở đúng bước sinh (`ui_g4e.DenCanThap`) |
| $M14 (ĐNTĐ-56) | sang màn 30 thẻ thứ 2 (E-M14) |
| Bảo vệ màn hình (ĐNTĐ-64) | `SaveScrDelayTime` 1 → **30** phút (SCR-01) |
| Ô ⚠ (L42) | trên dải trạng thái 6 màn chính (2, 6, 12, 13, 23, 22): viền xám khi không có; **nền đỏ + mã** khi có cảnh báo nghiêm trọng chờ xác nhận (cờ $991 do macro đồng hồ tính từ $990 — ALM-05h). **Chỉ hiển thị** — xem ĐNTĐ-67 |

Kiểm: bộ gác 0/0/0 · chạm HMIApp `thu-nghiem\AP4\kiem_e.py` **23/23** (công tắc PC/hút liệu/tách đá/trống + quạt hút/hút tự động; B2 = 1 / B6 = 1 chạm không đổi; $M32 nhập 25 nhận, 35 bị từ chối; cân 15.00 kg nhập 20 → kẹp 15.0; đèn cân 23.00 kg → 1, 25.00 kg → 0; $M14 trên màn 30; mã 410 → ô ⚠ đỏ, xác nhận → hết) · soi ảnh EN + VI.

**Bộ gác / thư viện đổi trong L42 (đều có ca phá + ca đúng, `test_v28 don-vi` 294/294):**
- `ui_guard2`: khoá project `SaveScrDelayTime` (đổi phải có mục `cau_hinh` đúng giá trị) · trường `thay_muc` (mục gói sau thay hẳn mục gói trước cho cùng macro).
- `ui_macro28`: đặc tả `C5-nen-L42` = C5-nen + W40124 = 1 khi và chỉ khi W40084 < 2400.
- Lượt 1 L42 đã **nới quá tay** (thêm W40124 vào `duoc_doi` của MOD-07b → ca phá CX-01 "ngưỡng 46" lọt) — đã hoàn lại; thay bằng mục **CAN-03** (gói AP4, `thay_muc` MOD-07b, đặc tả C5-nen-L42): 46, 2399 và mọi ngưỡng khác 2400 đều bị chặn; 2400 ở gói AP3 bị chặn.
- Hệ quả: bản AP4A…AP4D (ngưỡng 45) kiểm lại ở gói AP4 sẽ báo macro nền sai đặc tả — đúng ý (ngưỡng 45 là lỗi đã quyết sửa); bản phát hành là AP4E.

**Bẫy gặp (đừng lặp):** (1) bộ ghi cấp `nPartsID` = **số trống nhỏ nhất** → phần tử thêm SAU khi đợt trước đã xoá phần tử v26 nhận lại số cũ, bộ gác thấy "phần tử v26 bị đổi" (23:1 ở C, 30:1/30:2/30:4 ở E) — xoá sau cùng, hoặc cấp số lớn hơn mọi số v26 (`ui_g4e.SoMoi`); `copy_element` bỏ qua `props` nPartsID. (2) `ui_g3.dung` sinh lại macro nền sau móc → sửa macro nền phải vá bước sinh. (3) bảng 11.2 trên HMIApp luôn hiện ngày (ShowDate không tác dụng). (4) thanh 3.1: phần chạy = `FgFill*`, nền = `BgFill*`; chữ tĩnh 10.6 có nền tô ở `FgFill*` (FillStyle = 0 chưa đủ).

**ĐNTĐ-67 (mới, cần chủ máy quyết):** ô ⚠ "chạm mở màn Cảnh báo" (L42) — dải trạng thái chỉ cao 40 px, ô chạm chuẩn v28 ≥ 70 px (VDI 3850, 15 mm). A (đề nghị): giữ chỉ hiển thị, mở cảnh báo bằng nút "Cảnh báo" ở thanh dưới (70 px, luôn có). B: cả dải trạng thái 284 × 40 thành nút (lệch chuẩn ô chạm, ghi ABW). C: nới dải trạng thái lên 70 px (đẩy tiêu đề / nút hàng trên — phải vẽ lại mockup).

**PH mới:** PH-108 — macro sau-khi-nhập của ô $M14 (1:17 v26) là bản chép của ô $M32 (kẹp $M32 theo cân, sai thang) — đã sửa thang cùng ĐNTĐ-61, vẫn giữ (không tự bỏ chức năng).

**Còn lại sau E (theo §6 L35: "kiểm panel thật sau E"):** panel thật — Report List 12.7, đăng nhập, đồ thị / bảng nhật ký 9.1/9.2 (HMIApp không có dữ liệu lịch sử), bảng cảnh báo 11.x, font tiếng Việt, tốc độ. Chưa nạp panel, chưa nạp board, chưa đụng firmware.
Mã kế ĐNTĐ-68, PH-109.

## 12. L43 (06/10/2026) — chủ máy quyết 2 việc sau đợt E

| Việc | Quyết định | Đã làm |
|---|---|---|
| ĐNTĐ-67 ô ⚠ chạm mở Cảnh báo | **A — chỉ hiển thị** | giữ như bản E; mở cảnh báo bằng nút "Cảnh báo" ở thanh dưới (70 px) |
| PH-107 ngày bảng Lịch sử | **Đổi sang DD/MM/YYYY** | 11.1 màn 23 `DateFmt` 0 → 1 (mục C-CB-01 `khac`; giá trị đo ở `thi_nghiem_ngay_53.py`) — `ui_g4c.py`, bản AP4E dựng lại, gác 0/0/0 |

Mã kế ĐNTĐ-68, PH-109. Việc kế tiếp: kiểm **panel thật** (cần lệnh nạp panel).

## 13. L44–L45 (06/10/2026 chiều) — nạp panel thật + 15 mã FW-01

**L44 — nạp bản AP4E lên panel thật** (chủ máy: panel ở xưởng 169.254.116.153, board thật trên bàn không tải, "nạp qua dây mạng"):
- Nạp bằng `thu-nghiem\AP4\nap_panel.py` (mở project + `WM_COMMAND ID_DOWNLOAD`, không phím / chuột). DIAScreen nạp theo đường đang cài — **USB**
  (thanh trạng thái "Download:USB"; chủ máy có cắm sẵn). Sao lưu bản panel đang chạy trước khi nạp: `thu-nghiem\AP4\sao-luu-panel-truoc-AP4E\`
  (BASE_HMI 02/10 16:23).
- ⛔ **DIAScreen tự LƯU ĐÈ file .dpa** ở bước "Save all data" khi Download (mã băm `609a573d` → `0011a415`; ghi lại theo kiểu riêng: bỏ khoá giá trị
  mặc định, đổi bFreeze / GroupID…). Bản lưu giữ ở `nap\AP4E_DIAScreen-luu_1530.dpa`, file repo trả về bằng `git checkout`. Lần sau nạp từ bản sao.
- Xem panel trực tiếp: RealVNC Viewer + tệp `nap\panel_OTL30A.vnc` (chứa mật khẩu). Web 5800 của panel là Java applet — Chrome không chạy.
- Kiểm trên panel thật (`kiem_panel.py`, chạm qua VNC): mọi màn đợt A–E mở đúng; bảng nhật ký 9.2 có số liệu board thật; bảng cảnh báo hiện mã thật.
- **Lỗi nghiêm trọng gặp 1 lần: HMI SẬP "Sig 11"** (luồng PollingInvisibleVar) ngay sau khi mở màn phụ 19 trên màn 12 (lúc đó HMI đã chạy 48 phút).
  Lặp 3 lần không ra; chạy thử lâu 45 phút (`soak_panel.py`, chuỗi 17 bước lặp) — kết quả ở `panel\soak\nhat-ky.txt`.
- Thấy thêm (không phải lỗi bản dựng): thẻ Gió trống khi board chưa báo B10 lẫn B11 (v26 cũng trống y vậy); một lần chụp thấy nút màn nền
  đè lên màn phụ 10 / 21 — chụp lại 3 đường không lặp → panel vẽ lại chậm, chụp trúng lúc đang vẽ.
- Modbus TCP 502 của panel lúc từ chối lúc mở (đang sập thì đóng).
- Chủ máy dặn: **quay clip 5 s màn chính và tự soi** sau mỗi lần nạp — `quay_clip.py` (MP4 vào `F:\Kho-anh\10_Video\HMI-v28-panel\`).
  Clip đầu (16:07): 21 khung / 5 s, không nhấp nháy, không vẽ dở; màn đứng vì board đứng yên.

**L45 — 15 mã FW-01** (chủ máy duyệt cả bảng `bao-cao\AP4_bang-chu-15-ma-FW01.md`, chỉ chốt mã lỗi):
- Macro chốt đổi: chốt **401…414 và 417** (trước: mọi 401…430) — 415, 416, 418…421 chỉ hiện ở bảng, không bắt bấm Xác nhận.
- 15 dòng mới (45…50, 413…421) chép dòng mẫu v26 (37 thường / 275 đỏ), chữ ĐÚNG bảng đã duyệt (đọc từ mục ALM-05d — một nguồn); 3 dòng chờ xác nhận
  413, 414, 417. Bộ gác: luật `canh_bao_chot` mở rộng `dong_moi` + `ma_chot` (6 ca phá/đúng). `test_v28 don-vi` **300/300**; HMIApp `kiem_l45.py`
  **10/10**, `kiem_e.py` 23/23; ảnh `kiem-L45\vi_413_chot_420_dang.png`. Mã chỉ hiện trên panel khi board chạy **FW-01** (chưa nạp board).
- Mốc thư viện ghi lại (`script\ghi_moc_l45.py`), B0 đạt. Mã kế ĐNTĐ-68, PH-110 (PH-108 macro $M14; PH-109 thẻ Gió trống khi B10 = B11 = 0).

## 14. L46 (06/10/2026 tối) — đợt F: cờ HMI sang ô gương nội bộ

**Vì sao** (đo trên panel thật, bàn giao `bao-cao\AP4_L46_ban-giao-phien.md` §1): sau `{Link2}1@Bn` đèn và khoá liên động đọc vùng BOARD ghi —
cờ do macro HMI tính (B3, B4, B5, B8, B10…B19) luôn đọc ra 0 → khoá START, chế độ, gas, xoá, nhiệt nạp **không khoá** trên máy thật
(cả v26). Ẩn / hiện thì ngược lại: đọc coil board (B1, B2, B6) ra rác. HMIApp không lộ cả hai. Chủ máy: "sửa luôn theo hướng đó".

**Đã làm (ở nhà, không panel / board):**
- `_script\ui_g4f.py`: macro nền chèn `$9(20+n) = 1/0` ngay sau mỗi BITON / BITOFF cờ HMI; macro đồng hồ nối cuối `$928` (B8 theo W40023),
  `$930` / `$931` (B10 / B11 theo `$M47`) — chép đúng từng nhánh IF của v26 (`$M47` ngoài 0 / 1 thì giữ nguyên, như v26); 57 khoá / đèn /
  ẩn-hiện đổi sang `$9(20+n).0`. Chữ ẩn/hiện theo coil board dựng bằng đèn 2.1 trong suốt (`ui_kit_v28.them_chu`).
- Bộ gác (`ui_guard2`): mục mới `co_noi_bo` L46-CO — chỉ cho **đúng cặp** Bn → `$9(20+n).0` ở khoá đọc cờ (InterLockVar / ReadVar /
  VisibleVar), gói AP4; khoá bắt buộc của mục cũ (MOD-04a B12, MOD-06a/c B13) nhận ô gương của chính cờ đó; bản sao phần tử (C4-M11b,
  DNTD-11b) so gốc theo cùng cặp; R-MOD-04 coi `$932.0` là cùng khoá B12 và đòi mọi nút ghi W40023 cùng một khoá; R-MOD-06 bắt cả `$933.0`.
  PH-61: đèn trong suốt (Style 3), không State nào có ảnh, có chữ = nhãn đổi theo trạng thái → không tính che nút (như chữ 10.6).
- `ui_macro28`: đặc tả **C5-nen-L46** = C5-nen-L42 + mỗi ô gương `$9(20+n)` phải ra ĐÚNG giá trị cờ gốc ở mọi tổ hợp đầu vào.
- Danh sách cho phép: `script\sua_cho_phep_l46.py` (L46-CO, NEN-L46 thay CAN-03, DH-L46 nối cuối macro đồng hồ).

**Kết quả:**
- Bản `OTL-30A-AI-1006-v28-AP4F.dpa` (`python _script\ui_g4f.py dung`): bộ gác **0/0/0** (trước: 72 vi phạm).
- `test_v28 don-vi` ****319/319** (lượt 1: 316/319 — 3 ca L42 cũ dựng macro nền không ô gương, ở gói AP4 nay bị NEN-L46 chặn trước; sửa ca cho dựng có ô gương, ca gói AP3 giữ macro không ô gương)** — 18 ca L46: đúng cặp qua / sai cặp ($924 thay $923) bị bắt / gói AP3 bị bắt; MOD-06a nhận `$933.0`, chặn `$934.0`;
  khoá lẫn B2 + `$932.0` bị bắt; gió / trống khoá `$933.0` bị bắt; macro nền ô gương đúng qua, ghi ngược / thiếu dòng / nhầm ô bị bắt;
  đồng hồ ghi `$929` bị bắt; khối B8 / B10 / B11 v26 và phần nối ra cùng giá trị ở 9 tổ hợp; đèn trong suốt chỉ chữ không tính che,
  đèn mặt đặc / có ảnh vẫn bị bắt.
- HMIApp `thu-nghiem\AP4\kiem_f.py` **16/16**: 5 trạng thái — mọi ô gương = cờ gốc, mọi cờ từng lên 1; START khoá / mở theo `$923`,
  gas + theo `$933`, chế độ theo `$932`, nhiệt nạp theo `$928`; đèn "Locked by controller" 12:242 theo B6. (Lượt 1: 15/16 — lỗi BÀI THỬ:
  khi ô khoá vẫn bấm phím, chạm rơi xuống ô hồ sơ; sửa cách đo = so ảnh vùng bàn phím.)
- Chạy lại bài cũ trên AP4F: B 26/26 · C 22/22 · D 24/24 · E 23/23 · L45 10/10 (`kiem_*.py F`, kết quả ở `kiem-*-tren-F\`). Mốc `thu_vien_AP4F` (`script\ghi_moc_l46.py`), B0 đạt. Mã kế ĐNTĐ-68, PH-110.

**Còn lại — chỉ làm được ở xưởng:** chép AP4F sang tên khác trước khi nạp (DIAScreen lưu đè); nạp USB, không chụp VNC lúc nạp; thử khoá thật
(START, chế độ, gas, xoá, nhiệt nạp); bấm Start mẻ trên bàn để B2 = 1 xem đèn khoá board; quay clip + soi; `soak_panel.py`.
Panel dự phòng đang chạy bản thử T-COIL3 — phải nạp bản chính. Board trên bàn đang FW-01 **enDebug = 1** (bản build riêng).

## 15. L47 (06/10/2026 đêm) — đợt G: sửa theo bản chấm UI/UX AP4F

Chấm điểm: `bao-cao\AP4F_cham-diem-UIUX.md` (83/100). Chủ máy chọn sửa mục 1, 4, 5, 6, 7a, 7b; ô tên hồ sơ **giữ 44 px**
(đổi tên ít dùng, ô chọn đã 70 px — lệch VDI có chủ ý); mật khẩu đổi hết sang số chủ máy đưa (không ghi số ở đây).

| Mục chấm | Đã làm (`_script\ui_g4g.py`) |
|---|---|
| 2.1 ô cảnh báo màn 23 | khi `$991 = 0` thẻ phủ "Không có cảnh báo nghiêm trọng chờ xác nhận" (chữ tĩnh mặt card, hiện khi `$991 = 0`); có mã thì lộ tiêu đề đỏ + mã + nút |
| 2.11 nút xanh | nút Xác nhận đã xem mặt tối (header) chữ trắng như nút chính hộp thoại |
| 2.6 tiêu đề cột | bảng 9.2 màn 10: `wTDateLen2 / wTTimeLen2 / wTIndexLen2` = Ngày / Giờ / STT (ngôn ngữ 2 trước đây bỏ trống → Delta tự hiện "TIME", "DATE") |
| 2.5 dấu "#" | dòng "# = ngoài dải cho phép" dưới dải trạng thái 7 màn có ô nhập số (1, 5, 9, 24, 25, 30, 14) |
| 2.7 chữ nút lệch | giữa nút chế độ: icon ⇄ (đèn 2:235 trạng thái 0); giữa START: ▶ / ■ theo W40001 (đèn mới, nằm DƯỚI đèn ổ khoá 2:240 — khoá thì ổ khoá che) |
| 2.8 đơn vị trục | chữ "°C" đầu trục Y màn 2 và 21, cùng hàng chú giải (dải 40 px trên cùng vẫn trống — ĐNTĐ-09); trục thời gian không có số nên không ghi "phút" |
| 2.4 dock Cài đặt | cờ `$940` (macro đồng hồ: W40022 ∈ {1, 5, 9, 24, 25, 30}) + hai đèn đè mục Cài đặt ở 6 màn chính có dock (mặt tối + icon trắng; chữ trắng) |
| 2.10 chữ xám màn 19 | **không sửa**: chữ dùng màu `ink`; số 2,7:1 là đo nhầm (dấu "-", ":" quá mảnh) |

**Bộ gác:** khoá chỉ-hiển-thị thêm `wT(Date|Time|Index)Len\d+` (tiêu đề cột bảng, như `TitleTextLen`); luật che PH-61 miễn đèn
"mục điều hướng đang mở" — bit KHAI ở mục mới `den_dang_mo` (NAV-L47, gói AP4), trùng đúng hộp nút, trạng thái 0 không ảnh không chữ;
macro DH-L47 nối cuối macro đồng hồ chỉ ghi `$940`, `$941` (`script\sua_cho_phep_l47.py`). Bẫy cấp lại số gặp lại (đèn mới nhận
số của phần tử v26 đã xoá) — dùng `ui_g4e.SoMoi`.

**Kết quả:** bản `OTL-30A-AI-1006-v28-AP4G.dpa` bộ gác **0/0/0**; `test_v28 don-vi` **326/326** (6 ca L47); HMIApp `kiem_g.py`
**8/8** (thẻ phủ / lộ / phủ lại sau Xác nhận; icon ⇄, ▶, ■ và ổ khoá; mục Cài đặt tối khi mở màn 5, sáng khi về màn 2) + soi ảnh
EN / VI (`thu-nghiem\AP4\kiem-G\soi_G*.png`); chạy lại bài cũ trên AP4G: B 26/26 · C 22/22 · D 24/24 · E 23/23 · L45 10/10 · F 16/16 (`kiem_*.py G`). Mốc `thu_vien_AP4G` (`script\ghi_moc_l47.py`), B0 đạt. Phiếu thử xưởng: `bao-cao\AP4G_phieu-thu-xuong.md`, kịch bản `thu-nghiem\AP4\kiem_panel_g.py`; mật khẩu VNC của mọi script panel đọc từ biến môi trường `OTL_PANEL_MK` (`panel_mk.py`).

**Chưa làm — cần chủ máy ở DIAScreen:**
- **Mật khẩu** PLC / VNC / điều khiển từ xa / web / Lua: VNC và eServer còn bản **mã hoá** trong bảng `NETAPP` (sổ lỗi 02/10) —
  sửa riêng khoá INI có thể làm panel nhận sai mật khẩu, khoá mất VNC. Đổi trong DIAScreen (Options › Ethernet / VNC / eRemote).
  Lưu ý: VNC chuẩn chỉ dùng 8 ký tự đầu. Sau khi đổi phải sửa tệp `nap\panel_OTL30A.vnc` và các script chụp VNC (`kiem_panel.py`, `quay_clip.py`).
- **Nút trang cho bảng** (thay thanh cuộn ~10 px, màn 10 / 22 / 23): bảng Delta có sẵn khung nút chức năng (`FunctionKeyW/H`,
  `FunctionKeyPartID0…`) nhưng chưa có file mẫu nào có gắn (quét 124 tệp .dpa). Cần chủ máy tick nút chức năng cho MỘT bảng trong
  DIAScreen, lưu sang tên khác — em học cấu trúc rồi dựng cho cả ba bảng.
- **Phải thử trên panel thật:** cờ `$940` đọc W40022 trong macro (W40022 do hệ thống panel ghi — HMIApp đúng, panel thật chưa đo, bài học L46).
