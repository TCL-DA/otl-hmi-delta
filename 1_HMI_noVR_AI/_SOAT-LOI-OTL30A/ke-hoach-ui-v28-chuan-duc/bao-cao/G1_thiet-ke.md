# Báo cáo cổng G1 — thiết kế AP1 (HMI OTL-30A v28)

| | |
|---|---|
| Gói · cổng | AP1 · G1 |
| Ngày | 04/10/2026 |
| Trạng thái | **Chờ chủ máy duyệt.** AP1 dừng ở đây. |
| Lệnh | L17 — trả lời câu quyết cổng G0b: "Duyệt G0b, làm AP1" |
| Nguồn | v26 `7351ef51786ad029`, v27 `801db5371e62a714`, HMIApp `b13ad61ead3f9fec` — B0 kiểm lại 22:18: 20/20 mã băm khớp mốc gốc Rev 4 |
| Mức bằng chứng | T-FONT4: E3 (HMIApp trên PC). Token, icon, mockup: E2 — đo bằng script trên dữ liệu thiết kế. **Mockup là ảnh PIL, chưa phải ảnh HMIApp; chưa có E4.** |
| File thật bị sửa | Không. Chưa đụng file `.dpa` v26, v27; lệnh `ghi` của `v28_layout.py` vẫn bị chặn tới AP3 |
| Tiến trình còn chạy | Không có DIAScreen, HMIApp, board ảo |

---

## 1. Kết luận

1. AP1 làm đủ 8 bước của sổ tay (`00_HO-SO-CHUAN-BI.md` §5): quét cỡ chữ T-FONT4, 9 lượt UI/UX Pro Max, token, bộ icon, bảng toạ độ một nguồn, 6 mockup, kiểm, styleguide.
2. Kiểm bằng máy K1–K12 **đạt trên cả 6 mockup**. Còn **2 chỗ chưa đạt lề chữ**, chờ chủ máy quyết (ĐNTĐ-14). Có **3 biên bản lệch chuẩn cần duyệt**: mở rộng ABW-01, ABW-02 mới, ABW-03 mới.
3. Bảng kiểm UI/UX Pro Max: **không còn mục CRITICAL hay HIGH chưa đạt**. 10 hướng dẫn của skill được thay bằng chuẩn máy, có căn cứ (`thiet-ke\checklist-uiux.md` mục 5).
4. Anh cần quyết 4 việc: (a) duyệt hình 6 mockup; (b) ĐNTĐ-12, 13, 14; (c) ba biên bản ABW; (d) danh sách chữ mới (phụ lục A).
5. Duyệt xong: đóng băng thiết kế (ghi mã băm vào nhật ký); đổi sau đó phải qua ĐNTĐ. AP2 vẫn cần lệnh riêng.

## 2. Sản phẩm

| Sản phẩm | File | Mã băm |
|---|---|---|
| Biên bản quét cỡ chữ | `thu-nghiem\BB_T-FONT4.md` (bản thử `OTL30A-T-FONT4.dpa` `49574d83b9b25fae`) | xem nhật ký |
| 9 lượt UI/UX Pro Max | `thiet-ke\uiux-promax\*.md` | gộp `78eb4a8572f880e4` |
| Token | `thiet-ke\tokens.py` → `tokens.json` | `13b5bd2901c6fd26` → `4651f18bb8e920b7` |
| Bộ icon: 35 icon × 3 cỡ × 2 màu | `thiet-ke\icons\` (`ve_icon.py`, `do_icon.py`, `danh-muc.csv`, `to-tong-hop.png`) | PNG gộp `f34abcff650323d1` |
| Bảng toạ độ một nguồn + bộ vẽ | `_script\v28_layout.py` | `f36a89e3e803a40c` |
| 6 mockup 1024 × 600 | `thiet-ke\mockup\01…06` (PNG + JSON) | gộp `75802a7304ceb7fb` |
| Bộ kiểm | `thiet-ke\kiem_mockup.py` → `kiem-mockup.json` | `c3a39f3638a24a14` → `219fdbd66e602918` |
| Bảng kiểm UI/UX Pro Max | `thiet-ke\checklist-uiux.md` | xem nhật ký |
| Styleguide | `thiet-ke\STYLEGUIDE.md` | xem nhật ký |

| Mockup | Nội dung | Mã băm PNG | Chữ / ô chạm | Ngoại lệ |
|---|---|---|---|---|
| 01 | Màn vận hành — rang thường, nguồn thợ, phút 05:12, tiếng Việt | `604b36f0807b4840` | 83 / 24 | ABW-01, ABW-02 · "Thực 48.5 rpm" (ĐNTĐ-14) |
| 02 | Màn vận hành — rang tự động, phút 09:40, con trỏ đồ thị bật, tiếng Anh | `69232d6d29454ee4` | 92 / 23 | ABW-01, ABW-02 |
| 03 | Màn cài đặt 5 — thời gian mở cửa, trần bù gas | `90202fcc8373d42f` | 48 / 20 | — |
| 04 | Màn hồ sơ 6 — 10 hồ sơ mỗi trang, ô nhiệt nạp | `48d595bf71ac42d6` | 71 / 40 | ABW-03 |
| 05 | Hộp xác nhận xoá hồ sơ trên màn hồ sơ | `641771f328181010` | 77 / 42 | ABW-03 |
| 06 | Màn cảnh báo — đang có, lịch sử, xác nhận cảnh báo nghiêm trọng | `532423f5a508c9b1` | 41 / 15 | "Cảnh báo" đang mở (ĐNTĐ-14) |

Hai tổ hợp còn lại của màn vận hành (tiếng Việt + rang tự động; tiếng Anh + rang thường) không lưu ảnh nhưng được vẽ và kiểm chữ tràn mỗi lần chạy `v28_layout.py ve`: đạt.

## 3. Tiêu chí cổng G1

Theo bảng truy vết KE-HOACH §8.1, các yêu cầu kiểm ở G1:

| Yêu cầu | Ca kiểm | Kết quả trên mockup | KQ |
|---|---|---|---|
| R-COL-01 | P11 | Đỏ chỉ có ở: huy hiệu khi có cảnh báo, chữ cảnh báo nghiêm trọng, số và đường ET (R-COL-05), biển cấm của Delta. Nút xoá đã đổi sang mặt trung tính | ✅ |
| R-COL-02 | P11 | START/STOP, nút chế độ, ô lệnh máy: mặt trung tính; trạng thái ở đèn và viền | ✅ |
| R-COL-04 | P05 | K1: 0 lỗi; 23 cặp token đạt ngưỡng | ✅ |
| R-COL-05 | P05 | Số BT xanh 5,75:1, ET đỏ 5,62:1, luôn có nhãn | ✅ |
| R-COL-06 | P05 | K10: BT ↔ ET phân biệt được (lệch ≥ 165); ET ↔ gas gần → bề dày nét 3 / 1,5 px + chú giải. Mô phỏng trên màu token, chưa trên ảnh runtime | ✅ một phần |
| R-TXT-01 | P07 | K2: mọi chữ ≥ 16 và đúng cỡ có thật; BT/ET 48; đồng hồ mẻ 32; ngoại lệ ABW-01 | ✅ |
| R-TXT-03 | P24 | Mỗi số có nhãn riêng (Thực / Cài / Ngưỡng); nhãn rút gọn kê ở phụ lục A | ✅ |
| R-ICO-01 | P06 | Nét 2,0 px ở mọi cỡ (thước chuẩn). **Phủ mực 0,12–0,25 không đạt ở 18/35 icon cỡ 24**; ô lệnh máy dùng icon 24 thay vì 40 | ⚠️ ĐNTĐ-13 |
| R-ICO-02 | P24 | Mọi nút điều hướng và lệnh máy có nhãn chữ | ✅ |
| R-NAV-01 | P24 | K9: thanh dưới và dải trạng thái trùng vị trí trên cả 6 mockup | ✅ |
| R-NAV-02 | P24 | Điều hướng (nút viền, không đèn) và lệnh máy (ô có đèn) khác hình; khe 14 px có vạch chia | ✅ |
| R-NAV-03 | P24 | 3 mục; mục đang mở có nền tối và chữ đậm | ✅ (lề: ĐNTĐ-14) |
| R-NAV-04 | P08 | K3, K4 đạt; ngoại lệ ABW-02 (khe 8 px), ABW-03 (ô 44 px) | ✅ chờ duyệt ABW |
| R-SAF-01 | P24 | Không phần tử nào giống dừng khẩn cấp; "Dừng chương trình" là dừng vận hành | ✅ |
| R-QA-04 | P18, K12 | Chữ cách biên khung ≥ 8 / 4 px — đạt trừ 2 chỗ; mọi kết quả ghi mức bằng chứng | ⚠️ ĐNTĐ-14 |

Bộ kiểm được thử bằng lỗi cài sẵn (chữ trong dải con trỏ, cỡ 18 thường, hai chữ sát nhau): bắt đủ cả ba.

## 4. Quyết định thiết kế trong mockup — anh nhìn và duyệt

1. **Hàng mốc cao 70 px**: giếng ngưỡng DE / FCs 70 × 70 chạm được ngay trên màn vận hành, ghi "‹ Ngưỡng" và giờ đã ghi nhận (ĐNTĐ-10). Phần tử đồ thị 710 × 422 (−8,4 % so với v27, đúng phương án đã duyệt).
2. **Đồng hồ mẻ cỡ 32** ở ô đầu hàng mốc, kèm tên hồ sơ và chế độ (hoặc số mẻ khi rang tự động).
3. **Nhiệt nạp**: ô nhập chuyển sang màn hồ sơ (ĐNTĐ-11). Màn vận hành hiện nhiệt nạp đã ghi và "Cài 200" trong ô Nạp.
4. **Thẻ số con trỏ đồ thị** ở cuối cột phải (y 482–508), vào chỗ dòng "Nhiệt nạp" của KE-HOACH §5.4.
5. **Tiến trình mẻ**: chấm đặc / vòng rỗng ở từng mốc + thanh 3 đoạn theo cờ W40094–96 (ĐNTĐ-04).
6. **Dock lệnh máy**: bật = viền xanh 2,5 px + đèn đặc; tắt = vòng rỗng. Nhãn chữ thường (chữ đậm sẽ chạm biên). Icon 24 (ĐNTĐ-13).
7. **START/STOP**: mặt trung tính, chữ theo W40001, dòng hậu quả "Gas sẽ tắt"; chữ 16 thường. Chữ đậm thì chỉ cách biên 4 px.
8. **Nút chế độ 112 px, START/STOP 158 px** (§5.4 ghi 100 và 170): để chữ "Rang thường" và lý do khoá vừa; tổng vẫn 284 px.
9. **Gas ở rang tự động**: biển cấm trên hai nút ±, ô thành ô hiển thị, ghi "Tự động". Gió, trống không khoá; ghi "Hồ sơ" khi máy chạy theo hồ sơ (ĐNTĐ-12); rang thường không ghi nguồn (theo `NGU-NGHIA.md` mục 8).
10. **Màn phụ**: hàng tiêu đề có nút "Vận hành" 86 × 70 để về; thanh dưới giữ 3 mục.
11. **Điều hướng 86 px** (§5.4 ghi 84), vạch chia nằm trong khe 14 px (§5.4: dải 20 px). Tổng bề ngang thanh dưới không đổi.
12. **Màn hồ sơ**: 2 cột × 5 dòng (giữ 10 hồ sơ mỗi trang), ô tên 44 px (ABW-03), nút "Làm mới" 84 px.
13. **Xoá hồ sơ**: nút xoá mặt trung tính, ghi "Xoá cần quyền cấp 2"; hộp xác nhận là màn phụ nhỏ không nền mờ, "Huỷ" bên trái, "Xoá hồ sơ" nền tối bên phải.
14. **Màn cảnh báo**: bảng "Đang có" và "Lịch sử"; dòng nghiêm trọng có tam giác + chữ đỏ đậm; thẻ "chờ xác nhận" + nút "Xác nhận đã xem" xanh dương (R-ALM-05; chữ và macro chốt ở AP4).
15. **Đơn vị trục** (°C, %) đặt giữa hai vạch chia, ra khỏi dải 40 px của lớp phủ con trỏ.
16. **Không thêm bước xác nhận** cho Nạp, Xả, Mở khay, Dừng (G0b câu 5).

## 5. Đề nghị thay đổi mới — chờ anh quyết

### ĐNTĐ-12 — nhãn nguồn của gió và trống khi rang tự động

- **Hiện tại:** `NGU-NGHIA.md` mục 8 ghi "Tự động (theo hồ sơ)".
- **Vướng:** chữ đó rộng khoảng 150 px; ô giá trị chỉ rộng 116 px và còn chứa nhãn "Trống".
- **Đề nghị:** ghi "Hồ sơ" / "Profile" (nghĩa: máy đang chạy theo hồ sơ, thợ sửa sẽ bị ghi lại sau tối đa 1 giây). Gas giữ "Tự động" / "Auto" kèm khoá.
- **Claude đề nghị: duyệt.**

### ĐNTĐ-13 — R-ICO-01: cỡ icon ô lệnh máy và tiêu chí phủ mực

- (a) R-ICO-01 ghi icon 40 cho "ô thiết bị". Ô lệnh máy 88 × 70 phải chứa nhãn 2 dòng (R-ICO-02) và đèn lệnh, nên icon 40 không vừa. **Đề nghị: icon 24.** Cỡ 40 để dành cho ô thiết bị lớn nếu AP4 cần.
- (b) Tiêu chí "phủ mực 0,12–0,25" không đạt ở 18/35 icon cỡ 24: các ký hiệu đơn (+, −, ✓, ✕, ‹, ›) chỉ 0,05–0,10; các icon nhiều chi tiết (bánh răng, cân, thùng rác, con trỏ) 0,26–0,39. Phủ mực phụ thuộc hình vẽ, không phụ thuộc nét. **Đề nghị: giữ tiêu chí nét 2 ± 0,5 px (đạt), thay tiêu chí số phủ mực bằng soát độ đậm đều trên tờ tổng hợp ở G1.** `do_icon.py` vẫn đo và báo phủ mực.
- **Claude đề nghị: duyệt cả hai.**

### ĐNTĐ-14 — R-QA-04: hai chỗ chữ cách biên khung dưới 8 px

| Chỗ | Lề đo được | Phương án | Claude đề nghị |
|---|---|---|---|
| Mục điều hướng "Cảnh báo" **khi đang mở** (nền tối + chữ đậm theo R-NAV-03), nút 86 px | 6 px | (a) chấp nhận 6 px cho riêng mục này · (b) mục đang mở chỉ đổi nền, chữ thường (lệch R-NAV-03) · (c) thu ô lệnh máy từ 88 xuống 86 px để nút điều hướng rộng 93 px (sửa §5.4) | (a) |
| "Thực 48.5 rpm" (tốc độ trống thực), ô 116 px | 5 px | (a) chấp nhận · (b) hiện số nguyên "Thực 48 rpm" — phải thử ở AP2 xem phần tử số Delta có chia ×10 được không | (b) nếu AP2 làm được, không thì (a) |

Mọi chỗ khác đã sửa để đạt 8 px: lề trong ô ±, ô mốc đầu, nút chế độ, chữ dock, nút "Vận hành" (86 px), nút "Làm mới" (84 px).

## 6. Biên bản lệch chuẩn cần duyệt

Chi tiết ở `thiet-ke\STYLEGUIDE.md` mục 9.

| ABW | Lệch | Vì sao | Bù |
|---|---|---|---|
| ABW-01 (mở rộng) | 3 chữ đơn vị trục cỡ 12 như số trục | Lề đồ thị chỉ 46 px; cùng cỡ với số trục | Giá trị chính hiện bằng số lớn |
| ABW-02 (mới) | Vùng chạm đồ thị cách giếng ngưỡng 8 px (cần 14) | Hàng mốc 70 px + đồ thị lớn nhất có thể | Chạm nhầm đồ thị chỉ dời con trỏ; chạm nhầm giếng chỉ mở bàn phím, phải Enter |
| ABW-03 (mới) | Ô tên hồ sơ cao 44 px (cần 56) | 10 hồ sơ mỗi trang là ràng buộc firmware | Chọn hồ sơ bằng ô số 70 × 70; ô tên chỉ dùng khi đổi tên, ngoài lúc rang |

## 7. Phát hiện mới (không sửa trong gói — Q4)

| Mã | Nội dung | Ảnh hưởng |
|---|---|---|
| PH-37 | Arial Narrow trên máy dựng chỉ có 656 ký tự, **thiếu chữ có dấu tiếng Việt** (ư, ở, ờ, ả, ạ, ầ, ố, ệ, ộ, ẻ, ữ hiện thành ô vuông) | Chỉ dùng cho chuỗi Latin-1; `v28_layout.py` và K7 chặn |
| PH-38 | Cỡ 18 kiểu thường trên HMIApp trông gần như đậm; số nét trung vị không bắt được | Cỡ 18 chỉ dùng đậm; K2 chặn |

## 8. Giới hạn

- Mockup vẽ bằng PIL theo số đo AP0, không phải ảnh HMIApp. T-FONT4 cho thấy chữ thường trên HMIApp rộng hơn chữ đậm; ô nào sát lề phải kiểm lại trên runtime ở AP2 / AP3 (E3).
- K10 mô phỏng trên màu token, chưa trên ảnh runtime.
- Mới vẽ 6 màn. Màn 1 (logo) và 20 màn còn lại vẽ ở AP4.
- Chưa có người thứ hai soát (P24 cần Codex soát bảng kiểm).
- Bàn phím số, mặt nút khi nhấn, nhấp nháy chỉ đo được trên runtime (bảng kiểm mục 6).

## 9. Sau cổng G1

- Anh duyệt → Claude ghi "Mốc thiết kế G1" (mã băm token, `v28_layout.py`, bộ icon, mockup) vào nhật ký và áp các ĐNTĐ đã duyệt.
- Vẫn chờ lệnh riêng: **AP2** (thư viện thành phần) · FW-01 (nạp board, commit, bản HMI vá 15 dòng cảnh báo) · PH-13, PH-14 · AP0-P (cần panel thật) · FW-02.

---

## Phụ lục A — chữ trên mockup chưa có nguyên văn trong bảng AP0b

Quét bằng script trên 6 file JSON mockup: 142 chuỗi; 41 chuỗi không có nguyên văn trong `NGU-NGHIA.md` hay KE-HOACH. Bỏ dữ liệu mẫu (tên hồ sơ, ngày giờ, "Default user", số đo), còn lại:

| Loại | Chữ | Ghi chú |
|---|---|---|
| Nguyên văn bảng cảnh báo v26 | 021, 023, 401, 410 (dòng lịch sử) | Đã đối chiếu bằng `dpa_alarm_find`; không phải chữ mới |
| Dải cho phép | "10 … 100 s", "15 … 100 s", "15 … 250 s" | Lấy từ v27 (Phụ lục D, C18) |
| Rút gọn vì độ rộng ô | "Thực" / "Actual", "Cài" / "Set" | R-TXT-03 ghi "Thực tế" / "Cài đặt" |
| Rút gọn vì độ rộng ô | "Hồ sơ" / "Profile" (nguồn gió, trống) | ĐNTĐ-12 |
| Tiếng Anh mới | "Threshold", "Alarms", "Profiles", "Batch running", "Gas will shut off" | Bản dịch của nhãn tiếng Việt đã có |
| Tiêu đề màn | "Cài đặt · Thời gian mở cửa, bù gas" · "Hồ sơ rang · trang 1/3" | Mới |
| Nút | "Làm mới" · "Đăng xuất" · "So sánh" · "Xác nhận đã xem" | Mới ("So sánh" có trong KE-HOACH) |
| Ghi chú | "Người dùng: …" · "Xoá cần quyền cấp 2" | Mới |
| Hộp xác nhận | "Xoá hồ sơ 05?" · "Dữ liệu rang của hồ sơ này sẽ bị xoá." · "Không khôi phục được." | Mới, theo cấu trúc câu hỏi → hậu quả của R-SAF-02 |
| Cảnh báo nghiêm trọng | "1 cảnh báo nghiêm trọng chờ xác nhận" · "Cảnh báo nghiêm trọng đứng trên màn tới khi bấm Xác nhận." · "410 - CHỜ XÁC NHẬN - …" | Mới; chữ thật của dòng chốt R-ALM-05 chốt ở AP4 |
| Nhãn ô cài đặt | "Thời gian mở cửa trống (s)" · "Thời gian mở cửa xả khay (s)" · "Trần bù gas tự động từ DE tới FCs (%)" · "Nhiệt nạp rang thường (°C)" | Ghép theo mẫu của bảng AP0b (dòng `$M1`, `$M4`) |
