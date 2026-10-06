# Biên bản thử nghiệm T-DASH — nét đứt, nét chấm

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.4 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Đường 10.1 và khung 10.2 có vẽ được nét đứt, nét chấm không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Line 10.1 `Style` 0x302 / 0x303 / 0x304 ra nét đứt / chấm / đứt-chấm |
| **Kết luận** | **❌ Không khoá nào trong ba khoá đã thử cho nét đứt. 🟨 Nét đứt chỉ làm được bằng ảnh PNG tĩnh.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-DASH.dpa` `425f45e0faa24c05`, `OTL30A-T-DASH2.dpa` `fb8d63ca0401b8fa` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py DASH DASH2` → `bien_dich.py` → `chay_T.py DASH DASH2` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.2); đã đối chiếu hai file `ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

PHU-LUC-B dẫn ví dụ Delta `Style=770` và hằng `QPen` Dash/Dot trong binary, xếp K28 (đường nét đứt nối thẻ ↔ thiết bị) là 🔷. R-COL-06 và R-CUS-B9 cũng dựa vào nét đứt. Cần biết có khoá nào thật sự cho nét đứt.

## 2. Cách làm

- **DASH:** 16 đường 10.1 với `Style` = 0x301…0x305, 0x300, 0x101, 0x201, 0x401, 0x501, 0x102, 0x202, 0x402, 0x502, 0x103, 0x203; 6 đường với `LineStyle` 0…5; 5 khung 10.2 với `BdrDashType` 0…4.
- **DASH2:** lưới 42 khung `BorderType` 0…6 × `BdrDashType` 0…5; 6 đường có byte cao của `Style` từ 1 tới 6 (byte thấp = 3), mỗi đường trong ô 100 × 100 px.
- Đo: quét viền từng khung (bề dày, có đứt quãng không); đếm điểm và hộp nét của từng đường.

## 3. Số đo

| Nhóm | Số phần tử | Kết quả |
|---|---|---|
| Khung, bản DASH (`BdrDashType` 0…4) | 5 | 5 viền liền 1 px |
| Khung, bản DASH2, `BorderType` 0…5 × `BdrDashType` 0…5 | 36 | 36 viền liền 1 px |
| Khung, bản DASH2, `BorderType` 6 | 6 | không có viền |
| Đường theo hướng, bản DASH2 (byte cao 1…6) | 6 | byte cao 1: chéo, 488 điểm · 2 và 3: ngang, 396 điểm trong hộp 99 × 4 px (kín 100 %) · 4 và 5: dọc, 396 điểm trong hộp 4 × 99 px (kín 100 %) · 6: không vẽ |
| Đường `Style` 0x301…0x305, bản DASH | 5 | liền, dày tăng dần (soi ảnh) |
| Đường `LineStyle` 0…5, bản DASH | 6 | liền, khác nhau ở đầu mút (soi ảnh) |

Tổng: **0 / 47 khung và 0 / 28 đường** ra nét đứt hay nét chấm.

### Luật runtime đo được

- `Style` của đường 10.1 = hướng × 256 + bề dày. Hướng: 1 chéo · 2 và 3 ngang · 4 và 5 dọc · 6 không vẽ.
- `LineStyle` = kiểu đầu mút: 0 không · 1 mũi tên phải · 2 chấm trái + mũi tên phải · 3 mũi tên trái · 4 mũi tên trái + chấm phải · 5 hai mũi tên.
- Khung 10.2: `BorderType` 0…5 với mọi `BdrDashType` đều ra viền liền 1 px; `BorderType=6` = không viền.
- Màu đường không lấy từ `FgColor`: đặt đen vẫn vẽ trắng. Khoá màu chưa xác định.

### Hai chỗ số liệu phải đọc cho đúng

- `T-DASH\ket-qua.json` ghi "KHONG VE" cho cả 22 đường của bản DASH. Script đo tìm điểm tối, trong khi đường vẽ màu trắng. Ảnh `T-DASH\man90.png` cho thấy các đường có vẽ. Kết luận về đường lấy từ ảnh và từ số điểm của bản DASH2.
- Bảng tổng trong `AP0_SO-DO-VA-KET-LUAN.md` mục 1 ghi "42/42 khung viền liền 1 px". Số đúng của bản DASH2 là 36 khung viền liền và 6 khung không viền.

## 4. Bằng chứng

- `T-DASH\ket-qua.json`, `T-DASH\man90.png` (đã soi), `T-DASH\zoom_duong_tren.png` (đã soi), `zoom_duong_duoi.png`, `zoom_phai.png`
- `T-DASH2\ket-qua.json`, `T-DASH2\man90.png` (đã soi), `zoom_luoi_trai.png`, `zoom_luoi_phai.png`

## 5. Kết luận

❌ Không có nét đứt hay nét chấm qua `Style`, `LineStyle`, `BdrDashType`. Nét đứt chỉ làm được bằng ảnh PNG tĩnh.

## 6. Ảnh hưởng tới kế hoạch

- R-COL-06 ("Đường nền vẽ nhạt hoặc nét đứt"): chỉ còn "nhạt". R-CUS-B9 (AP5) "Đường REF nét đứt": đổi thành nét liền màu nhạt → **ĐNTĐ-01**.
- K28: 🔷 → 🟨 (PNG tĩnh, hoặc nét liền).
- R-COL-06 phần "đường đồ thị phân biệt được với người mù màu": không còn dựa vào kiểu nét; dựa vào độ sáng và bề dày (v26 đã vẽ BT, ET dày hơn RoR và gas — `T-CURSOR\to_cham.png`).
- PHU-LUC-B ghi ví dụ `Style=770` là nét đứt: sai. 770 = 0x302 = ngang, dày 2 px (PH-29). KE-HOACH §6, dòng "nét đứt và đầu nét tròn": phải sửa theo.

## 7. Giới hạn, việc còn mở

- Khoá màu của đường 10.1 chưa xác định; cần trước khi AP2 dùng đường kẻ.
- Chỉ thử đường 10.1 và khung 10.2. Kiểu nét của đường bên trong phần tử đồ thị chưa thử riêng.
