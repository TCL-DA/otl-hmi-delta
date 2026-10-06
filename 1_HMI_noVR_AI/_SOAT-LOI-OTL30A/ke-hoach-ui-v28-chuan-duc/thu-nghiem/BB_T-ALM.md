# Biên bản thử nghiệm T-ALM — bảng cảnh báo theo mức, cảnh báo nghiêm trọng bền

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.10 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Bảng cảnh báo có màu theo mức và nhiều dòng không? Cảnh báo nghiêm trọng có giữ được tới khi thợ xác nhận không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Phần tử cảnh báo nâng cao (nếu có trong bảng chọn DIAScreen): màu/ký hiệu theo mức |
| **Kết luận** | **✅ Màu theo mức và bảng nhiều dòng bằng phần tử 11.x cơ bản. ✅ Cảnh báo nghiêm trọng bền bằng macro HMI, không cần firmware. Chưa thử: phần tử cảnh báo nâng cao (lọc ngày, sắp xếp) — thuộc AP4b.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-ALM.dpa` `5285d86ec5ace834`, `OTL30A-T-ALM2.dpa` `8804431443f4d1bd` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py ALM ALM2` → `bien_dich.py` → `chay_T.py ALM ALM2` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.8); đã đối chiếu 2 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

K44 xếp 🔷. PH-05 (FW-01) ghi nhận: màn 1 chỉ hiện một dòng cảnh báo mới nhất, mã nghiêm trọng bị mã thường đẩy khỏi tầm nhìn. Cần biết HMI tự giữ được mã nghiêm trọng không.

## 2. Cách làm

- **ALM:** màn 90 có bảng lịch sử 11.1, bảng đang có 11.2, chữ chạy 11.4, bảng tần suất 11.3. Ghi W40041 lần lượt 21, 401, 23, 410, 414, 999, 401, 0. Mỗi mã giữ 3 s (999 và 0 giữ 4 s). Chụp sau mỗi bước.
- **ALM2:** nối vào cuối macro đồng hồ `IF W40041 >= 401 → $990 = W40041`. Thêm 2 dòng cảnh báo kích theo `$990`: số 276 cho mã 401 và số 277 cho mã 410 (chữ "LATCHED 410 - Burner ignition failed (press ACK)"). Xác nhận = ghi `$990 = 0`.

## 3. Số đo

### ALM — chuỗi mã (ảnh `to_chuoi-ma.png`, đã soi)

| Bước | W40041 | Bảng lịch sử 11.1 | Bảng đang có 11.2 |
|---|---|---|---|
| a | 21 | 021 (đen) | 021 |
| b | 401 | 021, 401 (đỏ) | 401 (đỏ) |
| c | 23 | 021, 401 — chưa có 023 | trống |
| d | 410 rồi 414 | 021, 401, 023 (đen), 410 (đỏ) — không có 414 | trống |
| e | 999 | như bước d — không thêm dòng | trống |
| f | 401 | thêm 401 lần hai | 401 (đỏ) |
| g | 0 | như bước f | trống |

### ALM2 — ô chốt `$990`

| W40041 | `$990` |
|---|---|
| 21 | 0 |
| 410 | 410 |
| 23 | 410 |
| 0 | 410 |
| 0, sau khi xác nhận | 0 |

Ảnh `to_alm2.png` (đã soi): dòng "LATCHED 410" đứng trong bảng đang có khi mã đổi sang 23 rồi 0; sau khi xác nhận, bảng đang có trống.

### Nhận xét

- Màu theo từng dòng cảnh báo: 401 và 410 đỏ; 021 và 023 đen.
- Bảng đang có và chữ chạy chỉ hiện mã đang đứng.
- 414 và 999 không có dòng: v26 thiếu chữ cho 15 mã (PH-03).
- Dòng 023 ngay sau 401 không lên trong 3 s giữ mã, tới bước sau mới thấy. Lặp lại PH-10 → ghi PH-30.
- Bảng tần suất 11.3 trống trong phép thử: chưa cấu hình, không kết luận.

## 4. Bằng chứng

- `T-ALM\ket-qua.json`, `ket-qua_alm2.json`
- `T-ALM\to_chuoi-ma.png` (đã soi), `to_alm2.png` (đã soi), `a_ma21.png` … `g_ma0.png`, `alm2_a_ma410.png` … `alm2_d_sau-khi-xac-nhan.png`

## 5. Kết luận

- ✅ Màu theo mức, bảng nhiều dòng: phần tử 11.1 / 11.2 cơ bản đã đủ.
- ✅ Cảnh báo nghiêm trọng (mã ≥ 401) giữ được tới khi xác nhận, bằng macro chốt + dòng cảnh báo riêng.
- Phần tử cảnh báo nâng cao (lọc theo ngày, sắp xếp) không thử: thuộc AP4b, sau v28 (D5).

## 6. Ảnh hưởng tới kế hoạch

- Đưa cơ chế giữ cảnh báo nghiêm trọng vào AP4, không chờ firmware. Đáp PH-05 → **ĐNTĐ-08**.
- K44: phần lọc theo ngày và sắp xếp giữ 🔷.
- R-ALM-04 (đủ chữ cho mọi mã) vẫn bắt buộc: mã thiếu chữ thì không lên bảng nào.

## 7. Giới hạn

- Macro chốt chạy trong macro đồng hồ, khoảng 0,65 s một lần trên bộ mô phỏng (PH-27). Phép thử giữ mỗi mã 3–4 s; chưa thử mã đứng ngắn hơn 1 s.
- Trong phép thử, xác nhận làm bằng cách ghi `$990 = 0` từ script. Nút xác nhận trên màn chưa dựng.
