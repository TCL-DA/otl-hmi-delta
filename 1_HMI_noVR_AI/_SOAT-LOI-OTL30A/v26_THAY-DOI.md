# OTL-30A-AI-1002-v26 — dọn gọn, bỏ phần không dùng (03/10/2026)

- **Gốc:** `OTL-30A-AI-1002-v25.dpa`, không đụng.
- **Sao lưu trước khi xoá:** `_archive\261003_truoc-don-gon\OTL-30A-AI-1002-v25.dpa` (sha1 khớp).
- **Sinh lại:** `_script\make_v26.py`.
- **CHƯA nạp panel.**

**Kết quả:**
- File nhỏ từ 524.767 xuống **484.108 byte (−7,7 %)**.
- Số màn 27 → **22**.
- Bớt **353 phần tử**: 340 phần tử nằm trong 5 màn xoá, cộng 13 phần tử trùng.

## Căn cứ (đối chiếu firmware + toàn bộ HMI)

- **Firmware không đổi màn HMI.**
  - `SCRNUM_CONTROL_W` (W40050 = thanh ghi đổi màn của panel) chỉ được khai báo, không có lệnh ghi nào.
  - Không macro nào ghi W40050.
  - Lua chỉ là khung mặc định rỗng.
  - Không khoá cấu hình nào (khởi động, cảnh báo, công thức…) trỏ tới các màn xoá.
- **Đồ thị đường vào.** Tính từ màn khởi động, qua nút GoTo và macro OPENSCREEN: 5 màn không có đường nào tới. Công cụ có sẵn `dpa_lint_unused_screens` cũng cho đúng 5 màn đó.
- **Đối chiếu ai ghi / ai đọc** trên các màn còn giữ (firmware `include/*.h`, mọi macro, phần tử, bộ đệm lịch sử, cảnh báo):
  - 345/345 ô hiển thị đều có nguồn ghi.
  - 0 ô nhập "ghi mà không ai đọc".
  - → Không xoá thêm gì ngoài các mục dưới.

## Đã xoá

| Mục | Vì sao không dùng |
|---|---|
| Màn 4 "Screen_4" (56 phần tử) | Không đường vào. Bản AUTO cũ |
| Màn 7 "SAVE PROFILE" (69) | Không đường vào. Các nút A1…D4 còn ghi đè thẳng W40060–75, là ô firmware hiện BT/ET, nên nếu mở được cũng là lỗi |
| Màn 21, 22 "SELECT" (39 + 39) | Không đường vào. Hai bản cũ của menu Setup (màn 1) |
| Màn 31 "PROGRAM MANUAL" (137) | Không đường vào. Bản sao màn 2 dùng W41xxx / B10xx, mà firmware không đọc/ghi các ô này |
| Màn 12: 10 đường kẻ 12/2…11 | Trùng hệt 12/67…76 (vẽ chồng 2 lần) |
| Màn 12: 3 công tắc chọn hồ sơ 12/12, 13, 14 | Nằm **dưới** 12/88, 89, 91, cùng chỗ cùng địa chỉ, nên không bao giờ nhận chạm. Bản dưới mang macro đời cũ (GOTO LABEL, BMOV $M970). Bản trên dùng macro chuẩn giống mọi công tắc khác, nên giữ bản trên |

## Kiểm chứng

- **DIAScreen:** biên dịch sạch.
- **`dpa_exact_lint` EN + VI:** 0 lỗi.
- **Mục tham khảo giảm:** X6 101 → 59; X3 (cặp chữ loại trừ nhau) 9 → 5.
- **`dpa_lint_dead_objects` (công cụ mới):** v26 = 0 màn chết, 0 phần tử chết.
- **Runtime HMIApp, v25 vs v26 cùng điều kiện:**
  - **21/22 màn giống từng điểm ảnh.**
  - Màn 12 khác đúng 3 công tắc trước đây bị vẽ chồng (viền đậm), nay giống các công tắc còn lại.
  - Bấm công tắc hồ sơ 15: W40215 = 1, W40016 = 15, đúng.
- **v26 + board ảo chạy firmware (bản sửa khoá):**
  - Khi nghỉ: B2 = 0, B6 = 0.
  - Sau START: B2 = 1.
  - Số liệu BT và tốc độ trống lên bình thường.
