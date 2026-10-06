# Biên bản thử nghiệm T-SCRIM — nền mờ sau hộp thoại

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.6 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Màn phụ toàn màn có lớp phủ đen bán trong suốt có cho nhìn xuyên mờ màn bên dưới không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Màn nền nhìn xuyên mờ |
| **Kết luận** | **❌ Màn phụ vẽ đặc, không thấy màn bên dưới. 🟨 Hộp xác nhận v28 là màn phụ nhỏ, không nền mờ.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-SCRIM.dpa` `3d828674151b1cdd` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py SCRIM` → `bien_dich.py SCRIM` → `chay_T.py SCRIM` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.4); đã đối chiếu `T-SCRIM\ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

K09 (nền mờ phía sau popup) xếp 🔷: `opacity` đã chạy trên phần tử, nhưng chưa biết màn phụ có trộn với màn bên dưới không.

## 2. Cách làm

- Màn phụ 16 (hộp xác nhận) phóng thành 1024 × 600 tại (0,0). Thêm lớp phủ đen `opacity=128` toàn màn và tấm nền 400 × 220 ở giữa.
- Mở bằng nút START trên màn 2 khi W40016 = 1 (hộp "You will overwrite the following program no: 1").
- Đo màu 9 điểm mẫu trên màn 2 trước và sau khi mở.

## 3. Số đo

| Điểm (x, y) | Trước | Sau |
|---|---|---|
| (60, 60) | (20, 22, 26) | (118, 119, 120) |
| (400, 100) | (228, 228, 228) | (118, 119, 120) |
| (860, 100) | (255, 255, 255) | (118, 119, 120) |
| (870, 150) | (255, 255, 255) | (118, 119, 120) |
| (100, 300) | (215, 215, 215) | (118, 119, 120) |
| (500, 480) | (202, 202, 202) | (118, 119, 120) |
| (900, 560) | (236, 237, 239) | (118, 119, 120) |
| (50, 560) | (104, 106, 104) | (118, 119, 120) |
| (760, 300) | (215, 215, 215) | (118, 119, 120) |

- 9 điểm có 7 màu khác nhau trước khi mở; sau khi mở cả 9 điểm cùng một màu. (Bản lưu `AP0_SO-DO-VA-KET-LUAN.md` ghi "9 màu khác nhau"; số đúng là 7.)
- 99,6 % điểm ảnh đổi. Độ lệch chuẩn của dải y = 100: 8,2 → 0,0.
- (118, 119, 120) xấp xỉ một nửa màu nền sáng của project (236, 237, 239). Lớp phủ trộn với nền của chính màn phụ, không trộn với màn 2.
- Sau khi bấm: W40151 = 0, W40001 = 0 (hộp mở, mẻ chưa chạy).

## 4. Bằng chứng

- `T-SCRIM\ket-qua.json`
- `T-SCRIM\to_truoc-sau.png` — đã soi: sau khi mở, cả màn là một màu xám đặc, chỉ còn hộp thoại ở giữa.
- `T-SCRIM\a_man2_truoc.png`, `b_sau-khi-bam-START.png`

## 5. Kết luận

❌ Màn phụ vẽ đặc. Lớp bán trong suốt chỉ trộn với nền của chính màn phụ.

## 6. Ảnh hưởng tới kế hoạch

- K09: 🔷 → ❌.
- Hộp xác nhận v28 = màn phụ nhỏ, không nền mờ, đặt ở chỗ không che BT, ET, đồng hồ mẻ, chế độ và huy hiệu cảnh báo (R-NAV-07) → **ĐNTĐ-03**.
- Thành phần "hộp xác nhận 3 phần" ở KE-HOACH §5.6 thiết kế theo dạng này.

## 7. Giới hạn

Chỉ thử một cách: màn phụ toàn màn + khung `opacity`. Không tìm cách khác vì v28 không cần.
