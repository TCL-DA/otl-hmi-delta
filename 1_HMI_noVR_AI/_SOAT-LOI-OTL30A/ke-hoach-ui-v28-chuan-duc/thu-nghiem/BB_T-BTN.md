# Biên bản thử nghiệm T-BTN — chữ nút trên nền đen

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.13 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Chữ của nút nền đen (START) có làm mượt được không? Ở thử nghiệm T2 / T3 của PHU-LUC-B nó vẫn 2 màu. |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | ≥ 10 màu vùng chữ |
| **Kết luận** | **✅ `UseBMPText=0` cùng `ElementSmoothFont=1` cho 23 và 45 màu, chữ vẫn đậm.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-BTN.dpa` `6527097f6b6623df` (`ElementSmoothFont=1`), `OTL30A-T-BTN0.dpa` `fcfce4288d10add2` (`ElementSmoothFont=0`) |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py BTN BTN0` → `bien_dich.py` → `chay_T.py BTN` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.11); đã đối chiếu `T-BTN\ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

PHU-LUC-B B.7, luật 8: nút 1.5 trên nền đen vẫn 2 màu ở T2 / T3, hẹn kiểm lại ở AP0 bằng `UseBMPText`.

## 2. Cách làm

Bốn nút chữ "START" trắng trên nền đen, mỗi nút 180 × 70 px, trên màn thử 90. Hai bản: project tắt và bật `ElementSmoothFont`. Đo số màu trong nút, hộp chữ (rộng × cao) và bề dày nét.

## 3. Số đo

| Nút | `ElementSmoothFont=0` (BTN0) | `ElementSmoothFont=1` (BTN) |
|---|---|---|
| `UseBMPText=1`, Arial Black 16 đậm (như v26) | 2 màu · chữ 50 × 12 px · nét 3 | 2 màu · 50 × 12 · nét 3 |
| `UseBMPText=0`, Arial Black 16 đậm | 2 màu · 57 × 12 · nét 3 | **23 màu** · 57 × 12 · nét 4 |
| `UseBMPText=1`, Arial 24 đậm | 2 màu · 79 × 17 · nét 3 | 2 màu · 79 × 17 · nét 3 |
| `UseBMPText=0`, Arial 24 đậm | 2 màu · 77 × 17 · nét 3 | **45 màu** · 78 × 17 · nét 4 |

## 4. Bằng chứng

- `T-BTN\ket-qua.json`
- `T-BTN\to_nut.png` — đã soi: chỉ hai ô "làm mượt + `UseBMPText=0`" có viền chữ chuyển tông.
- `T-BTN\man90_BTN.png`, `man90_BTN0.png`, `nut_BTN_1.png` … `nut_BTN0_4.png`

## 5. Kết luận

✅ Chữ nút chỉ mượt khi đủ hai điều kiện: chữ vẽ lúc chạy (`UseBMPText=0`) và project bật `ElementSmoothFont=1`. Nét dày lên từ 3 lên 4 px, chữ vẫn đậm.

## 6. Ảnh hưởng tới kế hoạch

- Đóng luật 8 của PHU-LUC-B B.7.
- Chữ vẽ lúc chạy rộng khác chữ bitmap (Arial Black 16: 57 px so với 50 px). Khi đổi kiểu phải đo lại bề rộng chữ trong nút.
- `ElementSmoothFont` là khoá toàn project, ảnh hưởng mọi phần tử. Tốc độ trên panel đo ở AP0-P.
- Không cần ĐNTĐ.
