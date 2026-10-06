# Báo cáo cổng G3 — Màn vận hành chung (AP3)

| | |
|---|---|
| Gói · lệnh | AP3 — lệnh L26 "Làm AP3", L27 (ĐNTĐ-21…24), L28 (ĐNTĐ-25…28). Dừng ở cổng G3 |
| Ngày | 05/10/2026 |
| Bản kiểm | `OTL-30A-AI-1005-v28-AP3.dpa` `71e424c0f22fa247`, dựng lại từ v26 `7351ef51786ad029` bằng `_script\ui_g3.py` (1060 thao tác) |
| Bộ kiểm | `_script\test_ap3.py` (mới): phần `tinh`, `hmi`, `board`. Không đổi thư viện đã đóng băng trong lúc kiểm (Q4) |
| Board ảo | `otl_fw_sim_fw01.exe` = firmware commit `ca36125` (FW-01); thẻ SD riêng (`1.csv`, `loadcfg.csv`); $M máy ảo 30 kg (giả định) |
| Mức bằng chứng | **E3** — HMIApp + board ảo trên PC. Chưa nạp panel, chưa nạp board thật |
| Kết quả chi tiết | `thu-nghiem\AP3\G3\ket-qua_tinh.json`, `ket-qua_hmi.json`, `ket-qua_board.json` + ảnh |

## 1. Kết luận

**Cổng G3 chưa đạt trọn** — 8/11 ca kiểm đạt, 3 ca còn lỗi thật:

- ✅ P01, P02, P03, P04, P09, P12 (13/13 kịch bản, 2 phần "chờ FW-02"), P19, P20.
- ❌ **P06** — góc bo thẻ và giếng (R-SHP-01): hình khối do runtime vẽ gần như vuông, 2–9 màu ở góc (cần ≥ 10). Lỗi ở thư viện Kit (PH-72).
- ❌ **P10** — 3 phần tử bị khoá chỉ có biển cấm, không có chữ lý do: START 2:10 (B3), Tay đảo 2:11 và Quạt làm nguội 2:149 (B6). Biển cấm trên START còn đè nhãn và bị cắt nửa (PH-70, PH-71).
- ❌ **P23** — bàn phím số mặc định che phần trái thẻ BT và nút chế độ (PH-73); màn phụ "Cài đặt" (màn 1 cũ) che BT, chip chế độ, nút chế độ (PH-74 — làm lại ở AP4 đợt E).

Đề nghị (Claude): **chưa đóng G3**; cho một vòng sửa theo các ĐNTĐ-29…33 ở §5, rồi kiểm lại P06, P10, P23 bằng chính bộ kiểm này.

## 2. Ca kiểm của cổng G3

| Ca | Kết quả | Số đo · bằng chứng |
|---|---|---|
| P01 Vân tay chức năng | ✅ | Bộ gác gói AP3, kiểu màn 2: 0 vi phạm chức năng, 0 vi phạm kiểu, 237 đổi được phép, nợ bàn giao đúng 2 mục (DNTD-11 2:74, C4-M11 2:67 — phần thay ở AP4). Lượt phát hành: mục bắt buộc trong phạm vi AP3 (màn 2, 1:3, 1:24) đủ. Ghi nhận: COL-07 còn thiếu ở màn 1, 6, 9, 12, 13 (AP4) và luật PH-64 báo "mất phần tử" với phần tử đã xoá theo mục duyệt (PH-76). `G3\gac_AP3*.json` |
| P02 Cấu trúc file | ✅ | `dpa_validate` ok, 21 màn, đóng gói lại trùng từng byte |
| P03 Biên dịch | ✅ | `dia_compile_check`: OK, 0 cảnh báo kho ảnh, 0 sập, 39 s |
| P04 Tràn / đè / cắt chữ, đủ ngôn ngữ | ✅ | Lint chính xác EN + VI màn 2: 0 lỗi mã đo chắc (X2, X5–X8, X10). 3 mục có lý do thiết kế: X4 "Profile" và tên hồ sơ thay nhau hiện theo B5; X9 lớp "MẤT KẾT NỐI BOARD" che số BT/ET (ĐNTĐ-28). 4 + 4 mục X1 "theo mô hình" ở nhãn ô dock — ảnh thật: nhãn giữa ô, lề nhỏ nhất 10 px (lỗi mô hình lint, PH-75). Màn 1 không thêm lỗi so với v26. 0 chuỗi thiếu EN/VI. Dải DEV % đặt 0–99,9 (pha phát triển < 100 % mẻ) |
| P06 Khử răng cưa, chữ đậm, nét icon | ❌ một mục | ✅ 468 hộp chữ / số: chuỗi ≥ 3 ký tự ≥ 10 màu (chuỗi 1–2 ký tự như ":", "ET" ≥ 4 màu); ✅ đậm / thường 1,57–1,61; ✅ 0 ô nền lệch màu; ✅ nét icon 1,70–2,31 px (2 ± 0,5). ❌ Góc thẻ / giếng 2–9 màu (PH-72). Đo ở cả hai chế độ vẽ của HMIApp (PH-59: S và X) |
| P09 Chạm thử | ✅ | 26/26 phần tử chạm được ghi đúng địa chỉ: 7 ô lệnh (Nạp / Xả / Thoát khay = W40007 / 8 / 9), 4 bộ ± (±5), 6 ô nhập qua bàn phím số, START, nút chế độ (+ popup 17 / 18), Hồ sơ → màn 6, Cảnh báo → màn 23, Cài đặt ($10). Khoá chặn đúng: B6, B12, B13 (cả ô cài gas), B3. Chạm vào lớp che dòng hậu quả vẫn bấm được START. Con trỏ đồ thị CUR-01: 5/5 vị trí, BT/ET/RoR cùng một thời điểm (`G3\con_tro_210s.json`) |
| P10 Ma trận trạng thái | ❌ một mục | ✅ 28 ảnh (14 trạng thái × EN/VI): coil B3, B5, B12, B13, B14 và $970 đọc lại đúng đặc tả C5; soát bằng mắt hai tờ đạt. ✅ 0 State nhấp nháy ở màn 2. ❌ 3 phần tử khoá không có chữ lý do (PH-70); biển cấm START đè chữ (PH-71) |
| P12 13 kịch bản C.6 | ✅ 13/13 | §3. Hai phần ghi "chờ FW-02": KB8 khi đang có mẻ, KB11 khi máy rảnh |
| P19 Khởi động lại | ✅ | HMIApp tắt 8 s giữa mẻ rồi bật lại: HMI không tự phát lệnh (mọi ô lệnh = 0), không cơ cấu nào tự chạy lại, màn khớp firmware. Bật lại board khi HMI còn START = 1: firmware không tự chạy lại. Hành vi firmware ghi ở §3 (KB9) |
| P20 Dữ liệu đứng hình | ✅ (rảnh: chờ FW-02) | Dừng board khi đang rang: cờ `$970` bật sau **1,62 s**, đọc mỗi 0,11 s, lớp "MẤT KẾT NỐI BOARD" hiện. **0 báo nhầm** trong 2062 lần đọc (mỗi 0,2 s) lúc đang rang có board. Khi rảnh: HMI không biết — chờ nhịp tim FW-02 |
| P23 Không che thông tin quan trọng | ❌ | ✅ Popup 16 / 17 / 18 ở (312, 188)–(716, 416), không che. ❌ Bàn phím số (256, 100)–(768, 500) che phần trái thẻ BT và nút chế độ, cả 6 ô nhập (PH-73). ❌ Màn phụ 1 (Cài đặt, 700 × 510) che BT, chip, nút chế độ (PH-74) |

## 3. 13 kịch bản C.6 (board ảo, lượt 3)

| # | Kết quả | Số đo |
|---|---|---|
| 1 | ✅ | Ô hồ sơ 3 → START → popup 16 → Yes → W40001 = 1 → firmware tự nạp ở 179,7 °C → thợ chạm Xả → START tắt, vẫn màn 2; thẻ SD có `3.csv` |
| 2 | ✅ | W40023 = 1, progStatus = 2 (PC_Link 158), popup 17, vẫn màn 2 |
| 3 | ✅ | START bị từ chối (W40001 = 0), B3 = 1 ở màn 2 và khi đứng màn 5. START chỉ còn ở màn 2 (màn 3 đã xoá) |
| 4 | ✅ | Nạp ở 178,0 °C; W40015 = 2 → B13 = 1, biển cấm ở hai nút ±, chạm [+] không đổi $M36; chữ nguồn "Auto"; gió áp hút / trống mang chữ "Profile" (B14) |
| 5 | ✅ | Nút chế độ màn 2 và "Switch to AUTO" màn 1: W40023 giữ 1 với B2 = 0 và B2 = 1 |
| 6 | ✅ | Tự xả khi thời gian rang > `$M58` = 250 s và BT ≥ nhiệt xả: W40083 = 220,0 °C, sang vòng mẻ, W40015 = 0, ô ± gas mở lại |
| 7 | ✅ | SCRNUM = 12, 13, 6 đúng; firmware đọc thẻ SD, nạp hồ sơ ô 1 sau 0,5 s |
| 8 | ✅ rảnh · ghi nhận khi có mẻ | Rảnh: PC_Link mode 1 / 2 → W40023 = 0 / 1, chip đổi, vẫn màn 2. Đang có mẻ: firmware vẫn nhận đổi chế độ (chờ FW-02 mục 1) |
| 9 | ✅ + ghi nhận | Xem P19. **Firmware huỷ mẻ và cắt gas khi HMIApp bật lại** (bộ nhớ link về 0 → firmware đọc START = 0): trước bước 6, rơ-le gas + làm nguội bật; sau bước 0, mọi rơ-le tắt → quyết FW-02 mục 4 |
| 10 | ✅ + ghi nhận | W40119 về 0 (ghi thẳng, rồi chọn ô trống 9): W40001 giữ 1. Màn 2 không có dòng báo "hồ sơ không hợp lệ" (PH-77) |
| 11 | ✅ đang rang · chờ FW-02 khi rảnh | Xem P20 |
| 12 | ✅ | Vòng mẻ tự động, cửa xả mở (W40008 = 1, START = 1, B3 = 0): bấm STOP được, W40001 = 0 |
| 13 | ✅ | Cả hai chế độ, START → trước nạp (W40015 = 2): chạm ± trống và gió được, firmware nhận đúng giá trị (PC_Link 106, 107) |

Hai lượt board đầu dừng tay vì **lỗi kịch bản thử**, không phải lỗi HMI: ép BT 205 °C mỗi giây làm firmware bỏ mẻ ở bước CHECK (cửa sổ nạp `$M23` ± `$M10`; vượt nhiệt nạp + 5 × dung sai thì về đầu mẻ); lệnh `set bt` một lần thì mô hình kéo BT về ngay nên không tự xả.

## 4. Phát hiện mới

| PH | Mức | Mô tả | Hướng xử lý |
|---|---|---|---|
| PH-70 | trung bình | 3 phần tử khoá không có chữ lý do: 2:10 START (B3 — tự động chưa nạp hồ sơ, hoặc rảnh mà cửa xả mở), 2:11 Tay đảo, 2:149 Quạt làm nguội (B6 — firmware ghi, kế thừa v26) | ĐNTĐ-29, ĐNTĐ-30 |
| PH-71 | trung bình | START khi B3 = 1 lúc rảnh: biển cấm Delta 38 px đè nhãn "Start batch" / "Bắt đầu mẻ", nửa dưới bị lớp che dòng hậu quả cắt | ĐNTĐ-29 |
| PH-72 | trung bình | `Kit.khoi` chép mẫu v26 2:20 nên mang `antialiasing=0` và `EnableCustomRadius=1` + khoá `RoundRadius…Var` (Phụ lục B: bán kính lấy theo địa chỉ) → thẻ / giếng gần vuông (vạt 1 px). Ảnh hưởng mọi màn dùng `Kit.khoi`, cả màn thử AP2. v26 có cùng kiểu cài (127 khung) | ĐNTĐ-31 (thư viện đóng băng — cần lệnh) |
| PH-73 | trung bình | Khung bàn phím số chưa đặt (`KeyPadLeft/Top/Right/Bottom = 0` như v26). STYLEGUIDE ghi "đặt trong vùng đồ thị — chốt ở AP2" nhưng AP2, AP3 chưa làm | ĐNTĐ-32 |
| PH-74 | trung bình | Màn phụ 1 của v26 (nút Cài đặt) che BT, chip, nút chế độ; trên màn này biển cấm Delta đỏ nằm trên nút "Switch to AUTO" cũng đỏ khi khoá — gần như không thấy | Làm lại ở AP4 đợt E |
| PH-75 | thấp | Lint chính xác: (a) X1 "tràn khung" 7–27 px ở nhãn nút có ảnh — mô hình đặt chữ lệch trái; (b) X4 / X9 không xét ẩn / hiện | Sửa công cụ lint |
| PH-76 | thấp | Luật PH-64 của bộ gác báo "mất phần tử" cho phần tử COL-07 đã xoá theo mục duyệt (2:152 SRC-01; 3:34, 3:102, 3:112 MOD-01a) → lượt phát hành cuối không thể qua | Sửa bộ gác trước bản phát hành (cần lệnh) |
| PH-77 | trung bình | Màn 2 không báo khi hồ sơ không hợp lệ giữa mẻ tự động (kịch bản 10 đòi "màn báo hồ sơ không hợp lệ") — ô hồ sơ chỉ trống | ĐNTĐ-33 |
| PH-78 | thấp | Ô "Cài" nhiệt nạp ($M23, 0 chữ số lẻ) cắt bớt: hồ sơ 179,5 °C hiện "179" | Vòng sửa: 1 chữ số lẻ như ô Nạp |
| PH-79 | thấp | `test_v28.py dung_ban` còn chú thích PH-58 sai (đã rút ở PH-68) | Sửa khi được sửa thư viện |
| PH-80 | thấp | Tên hồ sơ (ô 5.2 chép từ 3:90) vẽ kiểu khử răng cưa khác các chữ còn lại — mép chữ viền cam / xanh (ảnh phóng 3×) | Soát lại trên panel thật |

## 5. Đề nghị thay đổi (chờ anh quyết)

| ĐNTĐ | Nội dung | Phương án (A = Claude đề nghị) |
|---|---|---|
| 29 | Lý do khoá START (PH-70, PH-71) | **A:** như nút chế độ (ĐNTĐ-16): ẩn biển cấm của START, dùng dòng dưới nút (chỗ dòng hậu quả — đang trống khi rảnh) hiện lý do: "No profile loaded / Chưa nạp hồ sơ" hoặc "Drop door open / Cửa xả đang mở". Cần 2 coil tính trong macro nền + mục cho phép. B: giữ biển cấm, dời nhãn lên, thêm dòng lý do. C: giữ như bản dựng (P10 không đạt) |
| 30 | Lý do khoá Tay đảo / Quạt (B6 firmware) | **A:** dòng nhỏ dưới hai ô khi B6 = 1: "Locked by controller / Bộ điều khiển đang khoá"; lý do chi tiết chờ FW-02. B: dời sang AP4 (dock chung) |
| 31 | Góc bo hình khối (PH-72) | **A:** sửa `Kit.khoi`: `antialiasing=1`, `EnableCustomRadius=0` (dùng `RoundRadius` 8 / 6); đo lại góc trên HMIApp cả hai chế độ vẽ; dựng lại màn 2 và màn thử AP2. B: vẽ thẻ bằng ảnh PIL. C: chấp nhận góc vuông, sửa R-SHP-01 |
| 32 | Khung bàn phím số (PH-73) | **A:** đặt `KeyPadLeft/Top/Right/Bottom` + `TitleHeight` để bàn phím nằm trong vùng đồ thị (x 54–678) — cấp project, kiểm lại P23 ở AP3 và các màn AP4. B: để AP4 |
| 33 | Các chỗ trống thiết kế gặp khi dựng | **A:** (a) báo hồ sơ không hợp lệ (PH-77): đèn đọc W40119 ở dòng 1 ô hồ sơ khi tự động — "Profile invalid / Hồ sơ lỗi"; (b) "Mẻ x/y" của mockup 02: firmware chưa gửi số mẻ đang chạy → giữ tên chế độ ở dòng 3, đưa vào FW-02; (c) mốc TP, Xả không có chấm (không có cờ riêng) → chấm khi W40070 ≠ 0 / W40083 ≠ 0 qua 2 coil macro; (d) không có trục phải gas 0–100 % (đồ thị một thang chung) → giữ; (e) khe "Áp hút"–"Hồ sơ" 2 px (VI) < 6 px K5 → rút chữ nguồn VI; (f) huy hiệu cảnh báo → AP4 |

## 6. Thư viện đổi ở AP3 và mốc mới

- Đổi theo lệnh: L27 (ĐNTĐ-21…24) và L28 (ĐNTĐ-25, 27) — `ui_guard2.py`, `ui_macro28.py`, `mau_macro_c5.py`, `test_v28.py`, `cho-phep-doi-chuc-nang.json`, `nhan-chuc-nang.json`. Bản trước: `luu-tru\truoc-L27\`.
- Thêm: `ui_g3.py` (dựng AP3), `test_ap3.py` (bộ kiểm G3).
- `test_v28.py` trên thư viện đã đổi: đơn vị 230/230, dựng 18/18, biên dịch 11/11, chạy HMIApp 100/100 (như G2).
- Mốc mới `trang-thai.json → moc_goc.thu_vien_G3` (11 file, 6 đổi so với G2; ghi sau khi `test_v28` qua đủ). B0 chạy lại: ĐẠT; B0 kiểm mốc mới nhất (`script\b0_kiem_moc_goc.py`, sửa 1 chỗ).

## 7. Giới hạn

- E3: HMIApp + board ảo trên PC. Chưa nạp panel thật (chế độ vẽ, chu kỳ macro đồng hồ của panel thật chưa đo — PH-27, PH-59).
- HMIApp chọn một trong hai chế độ vẽ theo phiên (PH-59). Phần P06 đo ở cả hai: lượt cuối chế độ S, lượt trước chế độ X.
- Mô hình máy ảo dùng $M giả định 30 kg; nhiệt độ được kịch bản đặt (`set bt`) để tới các mốc nhanh — thời gian mốc, DEV % trong ảnh không phải số rang thật.
- Tên hồ sơ trên màn 2 chép từ vùng tên `$M100 + 30·(n−1)` (macro con 11); máy ảo chưa có tên nên trống ở lượt board.
- Bộ kiểm sửa cách đo nhiều lần trong lúc chạy (ghi ở nhật ký AP3.8–AP3.12); bản AP3 không đổi (`71e424c0f22fa247`).

## 8. Cần anh quyết

1. Cổng G3: duyệt hay cho vòng sửa rồi kiểm lại.
2. ĐNTĐ-29 … 33 (§5).
