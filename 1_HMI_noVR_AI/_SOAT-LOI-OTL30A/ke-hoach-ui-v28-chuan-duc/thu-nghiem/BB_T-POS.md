# Biên bản thử nghiệm T-POS — toạ độ phần tử theo địa chỉ

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.7 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Phần tử có đặt được toạ độ theo địa chỉ `$M` không (để nhãn mốc TP / DE / FCs chạy theo đường rang)? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Di chuyển đúng toạ độ khi ghi giá trị |
| **Kết luận** | **❌ DIAScreen từ chối biên dịch: model này không hỗ trợ đặt địa chỉ vị trí.** |
| Mức bằng chứng | E2 (trình biên dịch DIAScreen 1.8 thật từ chối; không có bản chạy để đạt E3) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-POS1_khong-bien-dich-duoc.dpa` `2a2f5b0fe872def4`, `OTL30A-T-POS2_khong-bien-dich-duoc.dpa` `715598454ac81b2c`, `OTL30A-T-POS3_loi-bien-dich.dpa` `ee90a916207ebbc2` |
| Môi trường | DIAScreen 1.8 |
| Lệnh | `build_T.py` (mã POS1, POS2, POS3) → `bien_dich.py --cho N` → `dia_loi_bien_dich.py` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.5) |

## 1. Mục tiêu

K40 (chú thích điểm mốc chạy theo đường trên đồ thị) cần phần tử có toạ độ lấy từ địa chỉ. PHU-LUC-B thấy các khoá `PosVary`, `PositionOffsetVar` trong binary và xếp 🔷.

## 2. Cách làm

Hình động 7.2 với `EnableVar=1`, `XVar=$951`, `YVar=$952`, đặt trên màn thử 90. Ba lần dựng:

| Lần | Cách dựng | Kết quả biên dịch |
|---|---|---|
| POS1 | Phần tử mẫu Delta, ảnh thư viện `$3DFan.pib` | DIAScreen không ra kết quả, dừng ở màn 90 |
| POS2 | Như POS1, đổi sang ảnh trong kho của project | Như POS1 |
| POS3 | Dựng từ hình 7.1 của project hai ngôn ngữ | Đọc được dòng lỗi trong bảng Output |

## 3. Số đo

- Hộp thoại của DIAScreen 1.8 khi biên dịch bản POS3: "Find 1 error(s)! 119 warning(s); please refer to the output table for correction." Không có bản dịch sau 115 s.
- Dòng lỗi trong bảng Output của bản POS3:

```
This model doesn't support setting the Location address
```

## 4. Bằng chứng

- `bien-dich_070523.json` — mục POS3, có nguyên văn hộp thoại "Find 1 error(s)! …". (Nhật ký AP0.7 dẫn `bien-dich_071157.json`; file đó là của SVG, BTN, ALM, SCRIM. File đúng là `070523`.)
- Chữ của dòng lỗi được đọc từ bảng Output bằng `dia_loi_bien_dich.py` trong phiên chạy thử và chép vào nhật ký AP0.7. **Không có file riêng lưu dòng chữ này** — xem mục 7.
- `T-POS3_bien-dich-do\Screen_00090.i`, `.ip` (0 byte), `.it` (0 byte)
- `T-POS\Screen_00090.i`, `Screen_00090.ip` (0 byte), `Screen_00090.it` (0 byte)

## 5. Kết luận

- ❌ Model DOP-110WS không cho đặt toạ độ phần tử theo địa chỉ.
- Lua cũng không có hàm vẽ (mức E2: chuỗi trong HMIApp và `docs/ref/ref-hmi-lua-macro.md`).

## 6. Ảnh hưởng tới kế hoạch

- K40: 🔷 → ❌.
- Mốc TP / DE / FCs hiện ở hàng mốc cố định, kèm thanh tiến trình đổi màu theo ba cờ W40094 / W40095 / W40096 mà firmware đã gửi sẵn (NGU-NGHIA §4). Không có nhãn chạy theo đường → **ĐNTĐ-04**.
- PHU-LUC-B, hàng "Toạ độ/kích thước/màu động": sửa phần toạ độ (PH-29).

## 7. Bẫy đã gặp, giới hạn

- **PH-25:** `dpa_build` không lấy được chữ lỗi biên dịch: chờ hết 420 s rồi để DIAScreen mở. Phải dùng `dia_loi_bien_dich.py` và `bien_dich.py --cho`. Máy này cũng không có file thư viện ảnh `.pib` nào, nên phần tử mẫu Delta dùng ảnh thư viện không biên dịch được.
- Dòng lỗi "This model doesn't support setting the Location address" chỉ còn trong nhật ký và bản lưu số đo, không có file gốc. Muốn có bằng chứng gốc phải biên dịch lại bản POS3 (ghi PH-34).
- Chỉ thử toạ độ X, Y. Kích thước theo địa chỉ (`SizeVary`, K41) và màu theo địa chỉ (`ColorVary`, K27) chưa thử.
- Bộ mô phỏng ghi tên model "DOP-110WS" trong khi `hmi.conf` đặt 110CS (PHU-LUC-B B.9). Đối chiếu trên máy thật ở AP0-P.
