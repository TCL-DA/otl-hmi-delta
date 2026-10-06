# Biên bản thử nghiệm T-CURSOR — con trỏ đồ thị native

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.15 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Con trỏ native của đồ thị 9.1 có đưa được giá trị tại con trỏ ra vùng đọc riêng không (yêu cầu khách R-CUS-B8: giá trị con trỏ đang đè lên số)? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Giá trị con trỏ vào vùng đọc riêng, không đè dải trạng thái/nút; khớp mẫu đã biết ở 5 vị trí X |
| **Kết luận** | **✅ Giá trị chép ra ô riêng, khớp 5 / 5 vị trí, không cần firmware. Điều kiện bố trí: lớp phủ số của chính đồ thị vẽ ở 40 px trên cùng của phần tử, phải chừa chỗ.** |
| Mức bằng chứng | E3 (HMIApp trên PC). Tiếng Việt lúc chạy chưa kiểm được |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-CURSOR.dpa` `c16fa43b05d9ab40`, `OTL30A-T-CURSORB.dpa` `f15ac877f85b2697`, `OTL30A-T-CURSORV.dpa` `2bc218918e172285` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py CURSOR CURSOR2 CURSOR3` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.13); đã đối chiếu 3 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

D15 đưa B8 vào v28 với điều kiện "nếu T-CURSOR đạt". Phép thử làm theo 20 bước CURSOR-PROOF trong hồ sơ Codex 03.

## 2. Cách làm

- Đồ thị 9.1 của màn 2: bật `EnableAnchorLine=1`; đặt `ValueCopyAddr` cho 4 đường đang bật → `$961` (gas), `$964` (RoR), `$965` (ET), `$966` (BT).
- Nạp 210 s dữ liệu biết trước, mỗi giây một mẫu: BT = 1000 + 5t, ET = 2000 + 3t, RoR = 500 − t.
- Chạm 5 vị trí trên đồ thị; đọc lại 4 ô; suy ngược thời điểm t từ từng đường. Ba đường phải cho cùng một t.
- CURSORB: thêm `ShowDTBar=1`. CURSORV: đặt ngôn ngữ mặc định là tiếng Việt.

## 3. Số đo

### Giá trị chép tại 5 vị trí

| Vị trí chạm | BT | ET | RoR | Gas | t theo BT | t theo ET | t theo RoR | Khớp |
|---|---|---|---|---|---|---|---|---|
| 5 % | 1060 | 2036 | 488 | 120 | 12 | 12 | 12 | ✓ |
| 25 % | 1295 | 2177 | 441 | 590 | 59 | 59 | 59 | ✓ |
| 50 % | 1555 | 2333 | 389 | 110 | 111 | 111 | 111 | ✓ |
| 75 % | 1815 | 2489 | 337 | 630 | 163 | 163 | 163 | ✓ |
| 95 % | 2015 | 2609 | 297 | 30 | 203 | 203 | 203 | ✓ |

Trước khi chạm, cả 6 ô `$961…$966` bằng 0.

### Lớp phủ gốc của đồ thị

| Bản | Dãy số ở mép trên (y < 75) | Vạch con trỏ |
|---|---|---|
| v26 (không bật con trỏ) | không có | không có; 27 điểm đổi là mẫu mới vẽ thêm |
| T-CURSOR | x 66…310, y 37…72 (278 điểm) | x 61…66, y 75…483 |
| CURSORB (`ShowDTBar=1`) | x 54…310, y 37…72 | y 75…465 — thanh thời gian chiếm khoảng 20 px đáy. Giá trị chép vẫn khớp (t = 12 và t = 30) |
| CURSORV (ngôn ngữ mặc định VI) | như T-CURSOR | giá trị chép khớp (t = 12 và t = 30); bộ mô phỏng vẫn hiện tiếng Anh |

Ảnh `d_T-CURSOR_zoom-hang-tren.png` (đã soi): dãy số của lớp phủ gốc đè lên hàng mốc TP / DE / FCs trong bố cục v26.

### 20 bước CURSOR-PROOF của Codex

- Đã làm: 01 (từ v26, vì v26 là nguồn của v28), 02, 03, 05 (4 đường cùng lúc, chưa có thẻ số), 06, 07, 08, 09, 10, 11, 12, 14, 19.
- Chưa làm: 04 (xem trang thuộc tính trong DIAScreen — cấm tự bấm giao diện); 13 (tiếng Việt lúc chạy — bộ mô phỏng không đổi ngôn ngữ, PH-33); 17 và 18 (áp vào bản v28 thật, làm ở AP2).
- Không cần: 15, 16 (vì 14 đạt).
- Bước 20: giữ mức bằng chứng E3.

## 4. Bằng chứng

- `T-CURSOR\ket-qua.json` (khoá `cham`), `ket-qua_lop-phu.json`, `ket-qua_proof-12-13.json`
- `T-CURSOR\to_cham.png` (đã soi), `d_T-CURSOR_zoom-hang-tren.png` (đã soi), `d_v26_zoom-hang-tren.png`, `b_cham_05.png` … `b_cham_95.png`, `p_CURSORB_*.png`, `p_CURSORV_*.png`

## 5. Kết luận

- ✅ R-CUS-B8 làm được bằng `EnableAnchorLine` + `ValueCopyAddr`, không cần firmware.
- Tiêu chí "không đè dải trạng thái": chỉ đạt khi bố cục chừa 40 px trên cùng của phần tử 9.1, vì lớp phủ số gốc vẽ ở đó.

## 6. Ảnh hưởng tới kế hoạch

- D15: B8 vào v28 → **ĐNTĐ-09** (ghi nhận điều kiện bố trí).
- AP1 và AP2: đặt phần tử 9.1 sao cho 40 px trên cùng không chồng hàng mốc; giá trị tại con trỏ hiện bằng thẻ số riêng đọc `$961…$966`. Nếu bật thanh thời gian thì trừ thêm khoảng 20 px đáy.
- Bước 17 và 18 của CURSOR-PROOF làm ở AP2.

## 7. Giới hạn

- Tiếng Việt lúc chạy chưa kiểm được ở mức E3; kiểm trên panel thật.
- Chưa tìm khoá tắt lớp phủ số gốc.
