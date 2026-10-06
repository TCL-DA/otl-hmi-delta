# Biên bản thử nghiệm T-ARC — vòng tiến độ, vòng đếm ngược

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.8 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Vẽ được vòng tiến độ 0–100 % (vòng đếm ngược) bằng phần tử gốc không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Vẽ được vòng tiến độ 0–100 % |
| **Kết luận** | **✅ Pie 13.2 vẽ đúng tỉ lệ, sai số 0 điểm ảnh ở cả 5 mức.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-ARC.dpa` `8d6878ed5489b2bd` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py ARC` → `bien_dich.py ARC` → `chay_T.py ARC` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.6); đã đối chiếu `T-ARC\ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

K43 (vòng đếm ngược tròn) xếp 🔷, có phương án dự phòng 🟨 là hình 7.1 nhiều khung ảnh. Cần biết phần tử gốc có vẽ được không.

## 2. Cách làm

- Pie 13.2 (lấy từ project mẫu Delta) đọc `$940`, thang 0…100.
- Bản "vòng" = pie + đĩa tròn 130 px che giữa.
- Ba đồng hồ kim 4.1 / 4.2 / 4.3 cùng đọc `$940`.
- Ghi `$940` = 0, 25, 50, 75, 100; chụp; đếm điểm ảnh màu quạt (0, 64, 0) trên nền quạt (185, 255, 220).

## 3. Số đo

| `$940` | Điểm màu quạt | Kỳ vọng (37 984 × %) | Sai số |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 25 | 9 496 | 9 496 | 0 |
| 50 | 18 992 | 18 992 | 0 |
| 75 | 28 488 | 28 488 | 0 |
| 100 | 37 984 | 37 984 | 0 |

## 4. Bằng chứng

- `T-ARC\ket-qua.json`
- `T-ARC\to_5-gia-tri.png` — đã soi: quạt quay từ vị trí 12 giờ theo chiều kim đồng hồ; bản vòng có lỗ giữa; ba đồng hồ kim chỉ đúng 0 / 25 / 50 / 75 / 100.
- `T-ARC\v000.png`, `v025.png`, `v050.png`, `v075.png`, `v100.png`

## 5. Kết luận

✅ Vòng tiến độ làm được bằng Pie 13.2. Đồng hồ kim 4.1 / 4.2 / 4.3 cũng chạy.

## 6. Ảnh hưởng tới kế hoạch

- K43: 🔷 → ✅. Không cần phương án dự phòng hình 7.1 nhiều khung ảnh.
- Thành phần vòng đếm ngược của v28: Pie 13.2 + đĩa màu nền che giữa.
- Không cần ĐNTĐ.

## 7. Giới hạn

Chưa đo tốc độ vẽ lại khi giá trị đổi liên tục. Chưa thử trên panel thật.
