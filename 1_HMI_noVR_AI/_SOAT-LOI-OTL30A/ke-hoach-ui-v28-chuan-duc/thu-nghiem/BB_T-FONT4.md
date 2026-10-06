# Biên bản thử nghiệm T-FONT4 — quét cỡ chữ 12…36 trên HMIApp

| | |
|---|---|
| Gói · bước nhật ký | AP1 · AP1.0 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Từ 12 tới 36, cỡ nào panel vẽ đúng, cỡ nào bị gộp sang cỡ khác · chữ đậm có thật ở cỡ nhỏ không · dấu tiếng Việt ở cỡ 16–24 có bị cắt không |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5 AP1 bước 0; Rev 4, ĐNTĐ-06) | Biết cỡ nào có thật để lập token thang chữ; lệch bảng 5.3 thì lập ĐNTĐ |
| **Kết luận** | **Có thật: 12, 14, 16, 18, 20, 22, 24, 28, 32, 36. Bị gộp: 26 và 30 ra như 28; 34 ra như 36. Đậm thật ở mọi cỡ. Dấu tiếng Việt đủ ở 16 / 18 / 20 / 24. Cỡ 18 kiểu thường trông gần như đậm (PH-38).** Mọi cỡ trong bảng 5.3 (12, 16, 18, 24, 32, 48, 64) đều có thật → không cần ĐNTĐ. |
| Mức bằng chứng | E3 (HMIApp trên PC). Panel thật chưa kiểm. |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-FONT4.dpa` `49574d83b9b25fae` (màn thử 90) |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `ap1_font4.py dung` → `bien_dich.py FONT4` (31,4 s, DIAScreen không treo) → `ap1_font4.py do` |
| Script | `thu-nghiem\ap1_font4.py` `4cac7224db500f42` (dùng chung `build_T.py`, `chay_T.py` của AP0) |

## 1. Mục tiêu

T-FONT ở AP0 chỉ đo cỡ 40 trở lên và thấy panel không có mọi cỡ: khai 44, 52, 56 đều ra 48. Trước khi lập token thang chữ phải biết các cỡ dưới 40 có thật hay không (ĐNTĐ-06).

## 2. Cách làm

- Bản sao v26, thêm màn thử 90: 13 cột (cỡ 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36) × 4 hàng (chữ tĩnh đậm, chữ tĩnh thường, ô số đậm, ô số thường). Mỗi ô rộng 76 px, cao 62 px. Chữ tĩnh ghi "21.5"; ô số đọc `W40061` = 215 với một số lẻ.
- Thêm 4 dòng câu "Nhiệt độ hạt – Đầu đốt – Tay đảo" ở cỡ 16, 18, 20, 24 để soi dấu.
- Chạy HMIApp, ghi `W40061` = 215, chụp màn 90. Đo hộp mực từng ô (cao, rộng, nét trung vị) bằng `chay_T.hop_muc`. Phóng 2 lần hai vùng để soi bằng mắt.

## 3. Số đo (px, trên ảnh HMIApp 1024×600)

| Cỡ khai | Cao chữ số | Rộng "21.5" đậm | Rộng "21.5" thường | Nét đậm / thường (trung vị) | Ghi chú |
|---|---|---|---|---|---|
| 12 | 9 | 23 | 26 | 2 / 1 | |
| 14 | 10 | 27 | 29 | 2 / 1 | |
| 16 | 12 | 30 | 33 | 2 / 2 | |
| 18 | 13 | 33 | 37 | 3 / 2 | kiểu thường trông gần như đậm (mục 5) |
| 20 | 15 | 37 | 43 | 3 / 2 | |
| 22 | 16 | 40 | 47 | 3 / 2 | |
| 24 | 17 | 47 | 51 | 3 / 2 | |
| 26 | 20 | 54 | 61 | 4 / 3 | ra như cỡ 28 |
| 28 | 20 | 54 | 61 | 4 / 3 | |
| 30 | 20 | 54 | 61 | 4 / 3 | ra như cỡ 28 |
| 32 | 23 | 62 | 67 | 5 / 3 | |
| 34 | 26 | 70 | — | 5 / 4 | ra như cỡ 36 |
| 36 | 26 | 70 | — | 5 / 4 | chữ thường "21.5" xuống dòng thành "21." / "5" trong ô 76 px |

Ô số (đậm và thường) cho cùng chiều cao chữ số như chữ tĩnh ở mọi cỡ.

Câu có dấu: cỡ 16 cao 18 px (gồm dấu), rộng 290 px · cỡ 18: 20 / 328 · cỡ 20: 23 / 370 · cỡ 24: 26 / 446.

## 4. Bằng chứng

| File | Mã băm | Đã soi bằng mắt |
|---|---|---|
| `T-FONT4\ket-qua.json` | `4beabce8a81ffb10` | — |
| `T-FONT4\man90.png` | `6df173fdaa480db6` | có |
| `T-FONT4\zoom_luoi.png` (4 hàng × 13 cột, phóng 2 lần) | `08f2b7650556d65c` | có |
| `T-FONT4\zoom_cau.png` (4 dòng câu có dấu) | `87f4e5316fe3485b` | có |

## 5. Kết luận

1. ✅ Cỡ có thật dưới 40: 12, 14, 16, 18, 20, 22, 24, 28, 32, 36. Cỡ 26 và 30 vẽ đúng như 28; cỡ 34 như 36. Gộp với T-FONT, thang đầy đủ là 12 · 14 · 16 · 18 · 20 · 22 · 24 · 28 · 32 · 36 · 40 · 48 · 64 · 72 · 96.
2. ✅ Chữ đậm thật ở mọi cỡ: nét đậm dày hơn nét thường 1–2 px.
3. ✅ Dấu tiếng Việt đủ, không bị cắt trên hay dưới ở 16 / 18 / 20 / 24 (`zoom_cau.png`).
4. ⚠️ Cỡ 18 kiểu thường trông gần như đậm (`zoom_luoi.png` hàng 2 và hàng 4, cột 4; `zoom_cau.png` dòng 2), trong khi 16 và 20 kiểu thường mảnh. Số nét trung vị không bắt được khác biệt này → **PH-38**. Kết luận theo ảnh đã soi.
5. ⚠️ Chữ thường đo rộng hơn chữ đậm cùng cỡ (ví dụ cỡ 16: 33 so với 30 px), chưa rõ lý do. Ô chữ tĩnh tự xuống dòng khi chuỗi rộng hơn ô (cỡ 34–36 kiểu thường).
6. Chiều cao chữ số khớp công thức của bảng 5.3 (0,716 × cỡ): cỡ 16 tính 11,5 px, đo 12 px; cỡ 48 tính 34,4 px, đo 35 px (T-FONT).

## 6. Ảnh hưởng tới thiết kế

- `thiet-ke\tokens.py` lấy bảng cỡ có thật này (`CO_THAT`). Token: trục 12 (ABW-01) · nhãn 16 · nút 18 đậm · tiêu đề 24 · số thẻ 32 · BT/ET 48.
- Luật mới (STYLEGUIDE §3): **cỡ 18 chỉ dùng kiểu đậm**; cần chữ thường thì dùng 16 hoặc 20. `kiem_mockup.py` K2 chặn cỡ 18 thường.
- Không dùng cỡ 26, 30, 34 vì không có thật.
- Bảng 5.3 của KE-HOACH không phải đổi nội dung. Câu ghi chú "các dòng 12–32 chờ kết quả đó" cập nhật ở lần sửa hồ sơ kế tiếp.
- Ô chữ phải đủ rộng cho chữ thường (rộng hơn chữ đậm). AP2 đưa vào bộ gác.

## 7. Giới hạn

- E3: HMIApp vẽ chữ bằng font của PC. Panel thật có thể khác — kiểm ở AP0-P hoặc G5.
- Chỉ đo chuỗi số "21.5" và một câu tiếng Việt; chưa đo chữ hoa cả câu và chữ Ba Lan ở cỡ nhỏ.
- Arial Narrow không có trong bản thử này. Việc font đó thiếu chữ có dấu tiếng Việt phát hiện lúc dựng mockup (PH-37).
