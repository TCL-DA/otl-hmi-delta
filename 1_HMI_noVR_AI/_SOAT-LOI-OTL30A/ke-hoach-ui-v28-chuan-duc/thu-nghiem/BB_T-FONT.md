# Biên bản thử nghiệm T-FONT — font nhúng, dấu Việt và Ba Lan, chữ đậm, bề rộng số BT

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.5 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | (a) Có DeltaSans không · (b) nhúng TTF được không · (c) đậm thật ở cỡ 40 / 48 / 56 · (d) đủ ký tự Ba Lan · (e) dấu thập phân của phần tử số · (f) "215.0" cỡ 48 đậm có vừa ô 138 px |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Đủ dấu chuỗi "Nhiệt độ hạt – Rang thường – Đầu đốt"; đậm thật; đủ ký tự Ba Lan; "215.0" cỡ 48 vừa ô 138 px với lề ≥ 8 px |
| **Kết luận** | **✅ (b), (c) ở cỡ 40 và 48, (d), (f). (e) dấu chấm. ❌ (a) DeltaSans không có trên máy này. ❌ Không có cỡ 56.** |
| Mức bằng chứng | E3 (HMIApp trên PC). Font trên panel thật chưa kiểm. |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-FONT.dpa` `fd6903851e20447d`, `OTL30A-T-FONT3.dpa` `5fac40a505d80d3f` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py FONT FONT3` → `bien_dich.py` → `chay_T.py FONT FONT2 FONT3`; `lay_fonts.py` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.3); đã đối chiếu 4 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

D13 quyết BT, ET cỡ 48 đậm; nếu không vừa ô thì nới ô BT và hạ ET xuống 40. D7 để khe ngôn ngữ thứ ba cho tiếng Ba Lan. R-TXT-04 đòi một dấu thập phân thống nhất. Phép thử này trả lời font nào dùng được và D13 có làm được nguyên như đã quyết không.

## 2. Cách làm

- **FONT:** 7 dòng chữ tĩnh cỡ 16, mỗi dòng một font (Arial, Tahoma, Verdana, Segoe UI, Bahnschrift, Noto Sans, DeltaSans SemiBold), câu "Nhiệt độ hạt – Rang thường – Đầu đốt | ą ć ę ł ń ó ś ź ż Ą Ć Ę Ł Ń Ó Ś Ź Ż". "215.0" dạng chữ tĩnh 10.6 và dạng ô số 5.1 (đọc W40061) ở cỡ 40 / 48 / 56, đậm và thường. Ô số cỡ 48 đậm với Bahnschrift, Noto Sans, Segoe UI.
- **FONT3:** chữ tĩnh và ô số cỡ 44 / 52 / 60 / 64 / 72 / 96; 3 nút chữ "Żółć ąę ŚŹŃ – Đầu đốt hạt" (Arial và Noto Sans vẽ lúc chạy, Arial dạng bitmap).
- Chạy hai kiểu: bộ mô phỏng mặc định; bộ mô phỏng đã chép đủ thư mục `Fonts` do DIAScreen đóng gói.
- Đo: hộp mực của chuỗi (rộng × cao) và bề dày nét trung vị.

## 3. Số đo

### 3.1 "215.0" bằng Arial

| Phần tử | Cỡ | Kiểu | Rộng (px) | Cao (px) | Nét (px) |
|---|---|---|---|---|---|
| Chữ tĩnh 10.6 | 40 | đậm | 100 | 29 | 6 |
| | 48 | đậm | 122 | 35 | 7 |
| | 56 | đậm | 122 | 35 | 7 |
| | 40 | thường | 110 | 29 | 4 |
| | 48 | thường | 131 | 35 | 5 |
| | 56 | thường | 131 | 35 | 5 |
| Ô số 5.1 | 40 | đậm | 96 | 29 | 6 |
| | **48** | **đậm** | **117** | **35** | **7** |
| | 56 | đậm | 117 | 35 | 7 |
| | 40 | thường | 96 | 29 | 4 |
| | 48 | thường | 118 | 35 | 4 |
| | 56 | thường | 118 | 35 | 4 |

Cỡ 56 cho đúng kích thước của cỡ 48: không có cỡ 56.

### 3.2 Bậc cỡ chữ thật (FONT3, chiều cao chữ số)

| Cỡ khai | 40 | 44 | 48 | 52 | 56 | 60 | 64 | 72 | 96 |
|---|---|---|---|---|---|---|---|---|---|
| Cao ô số (px) | 29 | 35 | 35 | 35 | 35 | 46 | 46 | 53 | 70 |
| Cao chữ tĩnh (px) | 29 | 35 | 35 | 35 | 35 | 47 | 47 | 53 | chiếm hết khung 110 px, không đo được |

Bậc thật: **40 / 48 / 64 / 72 / 96**.

### 3.3 Kiểm D13

- Ô số "215.0" Arial đậm 48 rộng 117 px. Trong ô 138 px, lề mỗi bên = (138 − 117) / 2 = **10,5 px** (yêu cầu ≥ 8 px).
- Cao 35 px × 0,2162 mm = 7,57 mm → **17,3′** ở 1,5 m (ngưỡng 16′).
- Cỡ 64: chuỗi 4 ký tự đã rộng 122 px → "215.0" khoảng 155 px, không vừa ô 138 px.

### 3.4 Font khác ở ô số cỡ 48 đậm (rộng × cao, nét)

| Font | Bộ mô phỏng mặc định | Đã chép font đóng gói |
|---|---|---|
| Bahnschrift | 133 × 37, nét 9 — rơi về font khác | 97 × 34, nét 7 |
| Noto Sans | 133 × 37, nét 9 — rơi về font khác | 118 × 36, nét 7 |
| Segoe UI | 122 × 34, nét 8 | 122 × 34, nét 8 |

### 3.5 Font DIAScreen tự đóng gói vào bản dịch

`Fonts\0.ttf … 7.ttf` + `FontTable.bin`: Arial Regular, Arial Black, Arial Bold, Arial Narrow Bold, Bahnschrift Regular, Noto Sans Bold, Segoe UI Bold, Verdana Regular. Bản dịch v26 gốc đóng gói 5 font (Arial Regular, Arial Black, Arial Bold, Arial Narrow Bold, Verdana Regular). Cả hai không có DeltaSans.

### 3.6 Dấu và ký tự (soi ảnh)

- Sáu font Arial, Tahoma, Verdana, Segoe UI, Bahnschrift, Noto Sans không thiếu ký tự Việt hay Ba Lan nào ở chữ tĩnh. Ba nút vẽ lúc chạy cũng đủ.
- Ở cỡ 16, Verdana và Segoe UI có nét 1 px nên dấu kép (ầ, ố) dồn thành một khối nhỏ: đọc được nhưng yếu. Arial và Tahoma rõ.
- Dòng "DeltaSans SemiBold" hiện bằng một font chữ đều rộng có chân: DIAScreen đã thay font.
- Dấu thập phân của ô số: dấu chấm.
- Nút chữ Arial vẽ lúc chạy rộng 286 px; cùng chữ dạng bitmap rộng 325 px.

## 4. Bằng chứng

- `T-FONT\ket-qua_mac-dinh.json`, `ket-qua_them-font.json`, `ket-qua_font3.json`, `fonts-dong-goi.json`, `v26\fonts-dong-goi.json`
- `T-FONT\zoom_font_1_them-font.png` (đã soi), `zoom_dau-kep_x5.png` (cắt phóng 5× vùng "Đầu đốt" của 7 font, tạo khi viết biên bản — đã soi), `font3_zoom_nut.png` (đã soi)
- `T-FONT\man90_mac-dinh.png`, `man90_them-font.png`, `vung_dam_*.png`, `font3_man90.png`, `Fonts_bien-dich\`

## 5. Kết luận

| Câu hỏi | Kết quả |
|---|---|
| (a) DeltaSans | ❌ Không cài trên máy này; DIAScreen thay font khác |
| (b) Nhúng TTF | ✅ DIAScreen tự đóng gói TTF cho phần tử vẽ lúc chạy. Chữ tĩnh là bitmap dựng lúc biên dịch bằng font của máy tính |
| (c) Đậm thật | ✅ ở cỡ 40 và 48 (nét 6–7 px so với 4–5 px). ❌ Không có cỡ 56 |
| (d) Ký tự Ba Lan | ✅ |
| (e) Dấu thập phân | Dấu chấm |
| (f) "215.0" cỡ 48 đậm trong ô 138 px | ✅ lề 10,5 px; 17,3′ ở 1,5 m |

## 6. Ảnh hưởng tới kế hoạch

- **D13 làm được nguyên như đã quyết:** BT, ET cỡ 48 đậm vừa ô 138 px. Không phải nới ô hay hạ ET.
- AP1 chọn font trong: Arial (số dùng Arial Bold) hoặc Noto Sans. Không chọn DeltaSans (không có) và Bahnschrift (bản đậm bị đóng gói thành "Bahnschrift Regular" — PH-32).
- Thang chữ lớn chỉ có 40 / 48 / 64 / 72 / 96 → **ĐNTĐ-06**.
- R-TXT-04: dấu thập phân thống nhất là dấu chấm; chữ tĩnh viết theo.
- KE-HOACH dòng 303 (hàng `--domain typography`) ghi "Delta chắc chắn có … DeltaSans" và PHU-LUC-B K22 ghi "DeltaSans có sẵn": phải sửa (PH-29).
- D7: font không cản tiếng Ba Lan.

## 7. Giới hạn, việc còn mở

- Chưa quét cỡ dưới 40 (cỡ 16 và 24 đã thấy chạy). Đây là việc đầu tiên của AP1 khi lập thang chữ; đồng hồ mẻ cỡ 32 (R-TXT-01) phụ thuộc kết quả này.
- Font trên panel thật: kiểm ở AP0-P. Bộ mô phỏng mặc định không có sẵn các font đóng gói, phải chép tay mới ra đúng.
