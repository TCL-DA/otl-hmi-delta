# STYLEGUIDE — HMI OTL-30A v28

| | |
|---|---|
| Gói · bước | AP1 · bước 7 (nhật ký AP1.7) |
| Trạng thái | **Đã duyệt ở cổng G1 (04/10/2026, lệnh L18) — đóng băng.** Đổi từ đây phải qua ĐNTĐ. Mã băm: `NHAT-KY.md` mục "Mốc thiết kế G1" |
| Nguồn số | `thiet-ke\tokens.json` `4651f18bb8e920b7` (màu, chữ, lưới) · `_script\v28_layout.py` `f36a89e3e803a40c` (toạ độ — nguồn duy nhất) · bộ icon `thiet-ke\icons\` (gộp `f34abcff650323d1`) |
| Nguồn chữ | `thiet-ke\NGU-NGHIA.md` `e325d53a9332ad97` (bảng AP0b, chủ máy duyệt ở G0b) |
| Ảnh mẫu | `thiet-ke\mockup\01…06` |
| Kiểm | `kiem_mockup.py` (K1–K12) · `tokens.py` · `icons\do_icon.py` — mục 10 |

File này nói **cách dùng**. Số chính xác nằm trong file nguồn; khi hai bên khác nhau thì file nguồn đúng.

## 1. Nguyên tắc

1. Xám là nền, đen là chữ, **đỏ chỉ cho lỗi / nguy hiểm / dừng** (D1, R-COL-01). Đỏ thương hiệu chỉ ở logo và màn 1.
2. Mỗi trạng thái có hình hoặc chữ đi kèm màu (R-COL-03). Mục 7 là bảng mã hoá.
3. Ô chạm 70 × 70 px, khe 14 px (R-NAV-04). Phần tử nhỏ hơn chỉ hiển thị, không nhận chạm.
4. Chữ lấy từ bảng AP0b. Không tự đặt nhãn mới khi dựng; thiếu chữ thì lập ĐNTĐ.
5. Toạ độ chỉ sửa trong `v28_layout.py`. Mockup (lệnh `ve`) và file `.dpa` (lệnh `ghi`, từ AP3) sinh từ cùng một bảng.

## 2. Màu

| Token | Hex | Dùng cho | Tương phản |
|---|---|---|---|
| `page` | `#DADDE1` | Nền trang | `ink` 12,15 · `ink-2` 6,26 |
| `card` | `#FFFFFF` | Thẻ, mặt nút | — |
| `well` | `#EEF0F2` | Giếng nhập số | `ink` 14,50 · `ink-2` 7,47 |
| `header` | `#23272C` | Dải trạng thái, thanh tiêu đề hộp, mục đang mở, nút chính của hộp | chữ trắng 15,02 · `on-header-2` 9,49 |
| `line-card` | `#B9BEC4` | Viền thẻ, vạch chia (trang trí) | — |
| `line-ctrl` | `#6E757D` | Viền nút, ô nhập, đèn lệnh tắt | thẻ 4,66 · giếng 4,08 · nền 3,42 |
| `ink` | `#1B1F24` | Số, chữ chính | 16,56 |
| `ink-2` | `#474D55` | Nhãn | 8,53 |
| `muted` | `#6B7178` | Đơn vị, chữ phụ, giá trị chưa có | 4,93 trên thẻ |
| `state-fault` | `#C62828` | Lỗi, cảnh báo nghiêm trọng, huy hiệu khi có cảnh báo | 5,62 |
| `state-warn` | `#F9A825` | Bất thường (chữ `ink` trên nền vàng 8,40) | — |
| `state-run` | `#2E7D32` | Đang chạy: viền và đèn lệnh bật, mốc đã qua, thanh tiến trình | 5,13 |
| `state-act` | `#1565C0` | Cần thao tác (nút "Xác nhận đã xem") | 5,75 |
| `ch-bt` / `ch-et` | `#1565C0` / `#C62828` | Số và đường BT / ET (R-COL-05) | 5,75 / 5,62 |
| `ch-ror` / `ch-gas` | `#1B1F24` / `#AD1457` | Đường RoR / gas | 16,56 / 6,97 |

Ngoài token chỉ có hai màu: lưới đồ thị nhạt `#E3E6E9`, và biển cấm `#D32F2F` (dấu khoá liên động có sẵn của Delta; panel tự vẽ, mockup chỉ vẽ mô phỏng).

Luật:
- START/STOP, nút chế độ, nút xoá: **mặt trung tính** (R-COL-02, D1). Nút xoá không đỏ; chống xoá nhầm bằng hộp xác nhận, quyền cấp 2 và vị trí tách riêng.
- Hộp xác nhận: nút chính bên phải, nền `header`, chữ trắng; nút phụ bên trái, viền (R-SAF-02).
- ET dùng đỏ kênh trùng đỏ lỗi. R-COL-05 cho phép vì số ET luôn có nhãn "ET °C" và màu chỉ ở số ET và đường ET.
- Mù màu đỏ–lục (K10, ma trận Machado 2009): BT ↔ ET phân biệt được (lệch RGB ≥ 165). ET ↔ gas gần (58–60) → ET nét 3 px, gas 1,5 px, có chú giải. Chạy ↔ lỗi gần (28–48) → **không bao giờ chỉ dùng màu** cho hai trạng thái này.

## 3. Chữ

- Font: **Arial** cho chữ, **Arial Bold** cho số. **Arial Narrow chỉ cho chuỗi Latin-1** (tiếng Anh, số): bản trên máy dựng có 656 ký tự, thiếu chữ có dấu tiếng Việt (PH-37). Không dùng DeltaSans (không có trên máy) và Bahnschrift (đậm không chắc, PH-32).
- Cỡ có thật (T-FONT, T-FONT4): 12 · 14 · 16 · 18 · 20 · 22 · 24 · 28 · 32 · 36 · 40 · 48 · 64 · 72 · 96. Không dùng 26, 30, 34, 44, 52, 56, 60 (bị gộp sang cỡ khác).

| Vai | Cỡ | Kiểu | Ví dụ |
|---|---|---|---|
| Số BT, ET | 48 | đậm, màu kênh | `166.2` |
| Đồng hồ mẻ, số trong thẻ, giá trị cài của bộ ± | 32 | đậm | `05:12`, `55` |
| Tiêu đề màn | 24 | đậm | "Hồ sơ rang · trang 1/3" |
| Chữ nút chữ (không icon), nhãn ngắn | 18 | **chỉ đậm** | "Huỷ", "Xoá hồ sơ", "Đăng xuất" |
| Nhãn, đơn vị, chữ nút có icon, dock, điều hướng, nhãn dài | 16 | thường; đậm cho nhãn thẻ và mục đang mở | "Gió", "Nạp liệu", "Dừng chương trình" |
| Số trục, đơn vị trục đồ thị | 12 | thường | ABW-01 |

Luật:
- Tối thiểu cỡ 16. Ngoại lệ duy nhất: cỡ 12 ở trục đồ thị (ABW-01).
- **Cỡ 18 chỉ dùng kiểu đậm** (T-FONT4, PH-38). Cần chữ thường thì dùng 16 hoặc 20.
- Thứ bậc: giá trị thực > giá trị cài > nhãn. Mỗi số có nhãn riêng: Thực / Cài / Ngưỡng / Đã ghi nhận (R-TXT-03).
- Dấu thập phân là dấu chấm ở mọi chỗ (R-TXT-04).
- Số và đơn vị cách nhau 4 px, tính là một cụm.
- Chữ cách biên khung chứa nó ≥ 8 px ngang, ≥ 4 px dọc (R-QA-04, K12). Vạch chia giữa các ô mốc không tính là khung; chữ cách vạch 6 px.
- Hai mục chữ riêng trên cùng một dòng cách nhau ≥ 6 px (K5).
- Chữ không vừa ô thì làm theo thứ tự: xuống 2 dòng → Arial Narrow nếu chuỗi là Latin-1 → báo lỗi và sửa bố cục. Không hạ dưới cỡ 16; không tự rút gọn nhãn.

## 4. Lưới và kích thước

- Màn 1024 × 600, lề 8 px. Thân màn y 8–508; thanh dưới y 522–592 (R-NAV-01).
- Ô chạm ≥ 70 × 70 px, khe ≥ 14 px (15,1 mm / 3,0 mm). Màn cài đặt hoặc dịch vụ dày ô nhập: ngoại lệ ≥ 56 / 10 px, mỗi chỗ một ABW. Sàn tuyệt đối 44 px. Không dùng nút tròn.
- Bán kính bo: thẻ 8, nút 6, giếng 6, chip và huy hiệu 15.
- Viền: thẻ 1 px `line-card`; nút và ô nhập 1 px `line-ctrl`; ô lệnh đang bật 2,5 px `state-run`; START/STOP 2 px `ink`; hộp xác nhận 2 px `ink`.
- Toạ độ từng vùng: bảng `L` trong `v28_layout.py`. Các chỗ khác KE-HOACH §5.4 được kê ở báo cáo G1 mục 4.

## 5. Icon

- 35 icon: 22 Lucide + 13 tự vẽ cùng lưới 24 (`icons\danh-muc.csv`). PNG vẽ sẵn ở 24 / 28 / 40 px, hai màu: mực `#1B1F24` và trắng.
- **Nét 2 px ở mọi cỡ**, đầu tròn. Thước chuẩn `do_icon.py` đo 2,0 px ở cả 24, 28 và 40.
- Cỡ dùng: 24 trong thẻ, ô lệnh máy và dải trạng thái · 28 cho điều hướng, nút ±, nút về, tiêu đề hộp · 40 chưa dùng (ĐNTĐ-13).
- Cấm kéo giãn PNG. Cần cỡ mới thì vẽ lại từ SVG bằng `ve_icon.py`.
- Icon không đổi hình theo trạng thái (R-ICO-03); trạng thái nằm ở viền, đèn, nền.
- Điều hướng và lệnh máy luôn có nhãn chữ (R-ICO-02).

## 6. Thành phần

| Thành phần | Kích thước | Quy tắc |
|---|---|---|
| Dải trạng thái | x 732–1016, y 8–48, nền `header` | Chip chế độ: đặc trắng = RANG TỰ ĐỘNG, viền = RANG THƯỜNG. Huy hiệu cảnh báo: viền xám + số 0, hoặc nền đỏ + số. Chỉ hiển thị |
| Hàng mốc | x 8–718, y 8–78 | Ô đầu: hồ sơ, đồng hồ mẻ cỡ 32, chế độ hoặc số mẻ. Các ô Nạp · TP · DE · FCs · DEV · Xả: chấm đặc xanh = đã qua, vòng rỗng = chưa. Giếng ngưỡng DE / FCs 70 × 70 chạm được, nhãn "‹ Ngưỡng" (ĐNTĐ-10). Thanh tiến trình 3 đoạn ở y 80–84 theo cờ W40094–96 (ĐNTĐ-04) |
| Đồ thị (phần tử 9.1) | x 8–718, y 86–508; vùng vẽ x 54–678, y 101–480 | **Dải y 86–126 chỉ dành cho số trục và lớp phủ con trỏ của chính đồ thị** (ĐNTĐ-09, K11). Chú giải chỉ hiển thị, đặt ngay dưới dải. BT, ET nét 3 px; gas 1,5 px; RoR 1 px. Đơn vị trục đặt giữa hai vạch chia. Cả phần tử nhận chạm để đặt con trỏ (ABW-02) |
| Thẻ BT / ET | 138 × 84 | Nhãn "BT °C" 16 đậm `ink-2`; số 48 đậm màu kênh, căn giữa; "RoR x.x" 16 |
| Bộ ± (gas, gió, trống) | y 154 / 238 / 322: [−] 70 · ô 116 · [+] 70 | Nhãn trục 16 đậm bên trái; nguồn 16 thường bên phải; giá trị cài 32 đậm + đơn vị; dòng "Thực …" 16. Nguồn gas: Thợ / PC / Tự động theo W40015. Gió, trống: trống khi rang thường, "Hồ sơ" khi máy chạy theo hồ sơ (ĐNTĐ-12). Khi khoá (gas ở rang tự động): biển cấm trên hai nút ±, ô thành ô hiển thị nền thẻ, không nhận chạm |
| Nút chế độ | 112 × 70 | Dòng trên: lý do khoá ("Đang có mẻ"). Giữa: để trống cho biển cấm của Delta. Dòng dưới: chế độ hiện tại. Khoá bằng coil B12 khi có mẻ |
| START / STOP | 158 × 70 | Mặt trắng, viền `ink` 2 px. Chữ theo W40001 ("Bắt đầu mẻ" / "Dừng chương trình"), cỡ 16 thường. Dòng hậu quả "Gas sẽ tắt" có chấm xanh đặc khi chương trình chạy. Không khoá khi mẻ đang chạy (R-SAF-04) |
| Thẻ con trỏ | x 732–1016, y 482–508 | Icon con trỏ + 4 giá trị đọc `$961…$966`; "---" khi chưa đặt con trỏ |
| Thanh dưới | y 522–592 | 3 nút điều hướng 86 × 70 (icon 28 + nhãn 16; đang mở = nền `header`, chữ trắng đậm). Vạch chia giữa khe 14 px. Dock 7 ô 88 × 70 xếp theo dòng vật liệu: icon 24 góc trái trên, đèn lệnh góc phải trên (đặc xanh = bật, vòng rỗng = tắt), viền 2,5 px xanh khi bật, nhãn 16 thường |
| Hàng tiêu đề màn phụ | y 8–78 | Nút "Vận hành" 86 × 70 (về màn vận hành), tiêu đề 24 đậm trên nền trang, nút "Làm mới" 84 × 70, nút trang Trước / Sau 70 × 70 |
| Thẻ ô cài đặt (màn 5) | 3 cột × 2 hàng | Tiêu đề 16 đậm có đơn vị; giếng số 32 đậm; "Dải cho phép" + dải; dòng khoá quyền (icon khoá + "Cần quyền dịch vụ") |
| Danh sách hồ sơ (màn 6) | 2 cột × 5 dòng | Ô chọn 70 × 70: số 24 đậm + vòng rỗng, hoặc nền tối + dấu ✓ khi đang chọn. Ô tên 264 × 44 (ABW-03) + ngày giờ; ô trống ghi "(trống)" màu `muted` |
| Hộp xác nhận | 420 × 240, màn phụ nhỏ, **không nền mờ** | Thanh tiêu đề tối + icon cảnh báo + câu hỏi; tên đối tượng 18 đậm; hậu quả 16; "Huỷ" trái, nút chính phải (160 × 70). Đặt tránh BT, ET, đồng hồ mẻ và dải trạng thái (R-NAV-07) |
| Màn cảnh báo | — | 3 tab cỡ 16 (đang mở: nền tối, chữ trắng đậm). Bảng "Đang có" và "Lịch sử" (giờ, nội dung); dòng nghiêm trọng có tam giác + chữ đỏ đậm. Thẻ "chờ xác nhận" + nút "Xác nhận đã xem" nền `state-act` (R-ALM-05; chi tiết ở AP4) |
| Bàn phím số | — | Dời bằng `KeyPadLeft/Top/Right/Bottom` + `TitleHeight` (T-KPD, PH-31). Trên màn vận hành đặt trong vùng đồ thị, không che cột phải và hàng mốc (R-NAV-07). Chốt ở AP2 |

## 7. Mã hoá trạng thái

| Trạng thái | Hình | Chữ | Màu |
|---|---|---|---|
| Lệnh máy bật | viền 2,5 px + đèn tròn đặc | nhãn lệnh | `state-run` |
| Lệnh máy tắt | viền 1 px + vòng rỗng | nhãn lệnh | `line-ctrl` |
| Mốc đã qua / chưa tới | chấm đặc / vòng rỗng | giá trị / "---", "--:--" | `state-run` / `muted` |
| Chế độ rang | chip đặc / chip viền | RANG TỰ ĐỘNG / RANG THƯỜNG | trắng trên `header` |
| Có cảnh báo | huy hiệu nền đầy | số cảnh báo | `state-fault` |
| Bị khoá liên động | biển cấm của Delta ở giữa nút | lý do khoá ở nút chế độ | do panel vẽ |
| Bị khoá vì quyền | icon khoá | "Cần quyền dịch vụ" | `ink-2` |
| Cảnh báo nghiêm trọng | tam giác | chữ đậm, "CHỜ XÁC NHẬN" khi chưa xác nhận | `state-fault` |
| Mục điều hướng / tab đang mở | nền tối | chữ trắng đậm | `header` |
| Hồ sơ đang chọn | ô tối + dấu ✓ | — | `header` |
| Gas do máy điều khiển | biển cấm trên nút ±, ô hiển thị | "Tự động" | `ink` |

## 8. Chữ và nhãn

- Nguồn: `NGU-NGHIA.md` mục 5 (song ngữ) và 7.1 (chủ máy chốt ở G0b). Chữ cảnh báo lấy nguyên văn bảng cảnh báo v26 (mã 021, 023, 401, 410 đã đối chiếu bằng `dpa_alarm_find`).
- Chữ trên mockup chưa có nguyên văn trong bảng AP0b: báo cáo G1, phụ lục A — chủ máy đã duyệt ở G1 (L18).
- Nhãn rút gọn đang dùng: "Thực" / "Cài" (R-TXT-03 ghi "Thực tế" / "Cài đặt") vì ô chỉ rộng 68–116 px; "Hồ sơ" / "Profile" cho nguồn gió, trống (ĐNTĐ-12, đã duyệt; `NGU-NGHIA.md` mục 8 sửa ở Rev 5).
- Ngoại lệ lề chữ đã duyệt (ĐNTĐ-14): mục điều hướng "Cảnh báo" khi đang mở 6 px; "Thực 48.5 rpm" 5 px — AP2 thử hiện số nguyên, làm được thì bỏ ngoại lệ này.
- Tiếng Anh nguồn gas: Hand / PC / Auto (theo dòng W40015 của bảng AP0b).

## 9. Biên bản lệch chuẩn (ABW)

### ABW-01 — chữ trục đồ thị cỡ 12

| | |
|---|---|
| Chuẩn | R-TXT-01; EN ISO 9241-303 (góc nhìn ≥ 16′) |
| Lệch | Số trục cỡ 12: 12,8′ ở 0,5 m |
| Phạm vi | Đồ thị màn vận hành |
| Lý do | Giới hạn của phần tử đồ thị Delta |
| Bù | Giá trị chính (BT, ET) hiện bằng số lớn; trục chỉ để định hướng |
| Trạng thái | **Đã duyệt (D10).** Phần mở rộng cho 3 chữ đơn vị trục (°C, %, phút / min) **duyệt ở G1 (L18)**. Đây là chữ tĩnh, nhưng giữ cỡ 12 cho cùng cỡ với số trục và vì lề đồ thị chỉ rộng 46 px |

### ABW-02 — khe giữa vùng chạm đồ thị và giếng ngưỡng 8 px

| | |
|---|---|
| Chuẩn | R-NAV-04; VDI/VDE 3850-3 §6.2 (khe ≥ 3 mm = 14 px) |
| Lệch | Vùng chạm của phần tử đồ thị (cả khung 710 × 422, dùng để đặt con trỏ) cách giếng ngưỡng DE và FCs 8 px (1,7 mm) |
| Phạm vi | Màn vận hành, 2 cặp |
| Lý do | Hàng mốc cao 70 px để ngưỡng chạm được (ĐNTĐ-10) và đồ thị phải lớn nhất có thể (D10); không còn chỗ cho khe 14 px |
| Bù | Chạm nhầm vào đồ thị chỉ dời con trỏ, không đổi gì trên máy. Chạm nhầm vào giếng chỉ mở bàn phím số; phải bấm Enter mới ghi |
| Kiểm | K4: không cặp nào dưới 8 px |
| Trạng thái | **Đã duyệt ở G1 (04/10/2026, L18)** |

### ABW-03 — ô tên hồ sơ cao 44 px

| | |
|---|---|
| Chuẩn | R-NAV-04 (ngoại lệ màn dày: ≥ 56 px); sàn 44 px |
| Lệch | Ô nhập tên hồ sơ 264 × 44 px (9,5 mm) |
| Phạm vi | Màn hồ sơ 6, 10 ô |
| Lý do | 10 hồ sơ mỗi trang là ràng buộc firmware (R-MOD-08): 5 dòng mỗi cột, mỗi dòng phải chứa ô chọn 70 px và ô tên + ngày giờ |
| Bù | Chọn hồ sơ bằng ô số 70 × 70 bên trái; ô tên chỉ dùng khi đổi tên, ở màn phụ, ngoài lúc rang. Khe giữa ô chọn và ô tên 14 px |
| Kiểm | K3: không ô nào dưới 44 px |
| Trạng thái | **Đã duyệt ở G1 (04/10/2026, L18)** |

## 10. Kiểm

| Mã | Nội dung | Yêu cầu |
|---|---|---|
| K1 | Tương phản chữ / nền theo vai | R-COL-04 |
| K2 | Cỡ chữ có thật, ≥ 16 (trừ ABW-01), không có cỡ 18 thường | R-TXT-01, T-FONT4 |
| K3, K4 | Ô chạm ≥ 70, khe ≥ 14 (ngoại lệ có ABW) | R-NAV-04 |
| K5 | Chữ không đè chữ; hai mục chữ cùng dòng cách ≥ 6 px | R-QA-04 |
| K6 | Không còn lỗi lúc vẽ (chữ tràn ô; nhãn và nguồn sát nhau) | — |
| K7 | Không dùng Arial Narrow cho chữ có dấu tiếng Việt | PH-37 |
| K8 | Biển cấm không đè lên chữ | R-MOD-04 |
| K9 | Thanh dưới trùng vị trí trên mọi màn | R-NAV-01 |
| K10 | Mô phỏng mù màu đỏ–lục cho màu kênh và màu trạng thái | R-COL-06 |
| K11 | Dải 40 px trên cùng của đồ thị không có chữ tĩnh | ĐNTĐ-09 |
| K12 | Chữ cách biên khung ≥ 8 px ngang, ≥ 4 px dọc | R-QA-04 |

Cách chạy:

```
cd F:\Project\113_HMI\1_HMI_noVR_AI\_script
python v28_layout.py ve           # 6 mockup + 2 tổ hợp kiểm (VI tự động, EN thường); từ chối khi chữ tràn
cd ..\_SOAT-LOI-OTL30A\ke-hoach-ui-v28-chuan-duc\thiet-ke
python tokens.py                  # từ chối token dưới ngưỡng tương phản
python kiem_mockup.py             # K1–K12; mã thoát 1 khi có lỗi
python icons\ve_icon.py           # vẽ lại 210 PNG
python icons\do_icon.py           # thước chuẩn nét + nét và phủ mực từng icon
```

Bộ kiểm đã được thử bằng lỗi cài sẵn (chữ trong dải con trỏ, cỡ 18 thường, hai chữ sát nhau): bắt đủ.

## 11. Mã băm — đóng băng ở G1 (04/10/2026)

Bảng đầy đủ và mã băm của chính file này: `NHAT-KY.md` mục "Mốc thiết kế G1". `kiem_mockup.py` và `kiem-mockup.json` đổi một lần sau khi duyệt (chữ "chờ duyệt" thành "đã duyệt"): nay là `ac31b658fd686b9a` / `239ee75572622763`.

| File | Mã băm (sha256, 16 ký tự đầu) |
|---|---|
| `tokens.py` / `tokens.json` | `13b5bd2901c6fd26` / `4651f18bb8e920b7` |
| `_script\v28_layout.py` | `f36a89e3e803a40c` |
| `kiem_mockup.py` / `kiem-mockup.json` | `c3a39f3638a24a14` / `219fdbd66e602918` |
| `icons\ve_icon.py` / `icons\do_icon.py` / `icons\do-icon.json` | `327954d17378bd4b` / `04150d424c300695` / `6bd1ba95c36c0180` |
| `icons\danh-muc.csv` / `icons\to-tong-hop.png` | `f41003a98aae8ad0` / `a646c45a9e1aa587` |
| Bộ icon 210 PNG (gộp tên + nội dung, xếp theo tên) | `f34abcff650323d1` |
| 13 SVG tự vẽ (gộp) | `b46a4883f3f73910` |
| 12 file mockup (6 PNG + 6 JSON, gộp) | `75802a7304ceb7fb` |
