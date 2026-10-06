# AP4 đợt A — dựng và kiểm (L33, 06/10/2026)

Bản: `OTL-30A-AI-1006-v28-AP4A.dpa` · sha256_16 `164f5b946791e60b` · dựng bằng `_script/ui_g4.py dung`, cộng dồn trên chuỗi AP3.
**Chưa nạp panel, chưa nạp board, chưa commit.**

## 1. Đã làm

Màn phụ cài đặt 5, 24, 25, 9, 30 theo thiết kế đã duyệt (ĐNTĐ-39…46):

- Màn phụ 1024 × 514 ở (0, 0). Thanh dưới (điều hướng + dock) là của màn 2. Nút điều hướng màn nền có `CLOSESUBSCREEN` (ĐNTĐ-45).
- Hàng tiêu đề: **Vận hành** (→ 2) · **Hệ thống** (→ 9, ĐNTĐ-46) · **Trước / Sau**. Màn 9: **Thông số / Cân / Khoá**. Màn 30: **Thông số**.
- Thẻ dày 3×3, ô nhập 116 × 56 (ĐNTĐ-39, ABW-04). Ô bị khoá B2 thành ô hiển thị và có dòng "Khoá khi đang có mẻ". B8 hiện "Chỉ dùng ở rang tự động" (ĐNTĐ-40).
- Màn 30 bỏ 6 ô cân không dùng (ĐNTĐ-43). Ô số mẻ `$M11` chuyển sang màn 25 (C4-M11b).

## 2. Kết quả kiểm

| Kiểm | Kết quả |
|---|---|
| validate | đạt, đóng gói lại trùng từng byte |
| Bộ gác chức năng | 1 vi phạm đã biết: xoá 2:74 cần ô `$M23` ở màn hồ sơ (DNTD-11b, **đợt B**) |
| Biên dịch | đạt |
| Lint chính xác 5 màn, EN + VI | 0 lỗi thật |
| Chạm trên HMIApp (`thu-nghiem/AP4/kiem_dot_a.py`) | **32/32**: hàng tiêu đề, Vận hành đóng màn phụ, nút màn nền đóng màn phụ, dock chạm được dưới màn phụ, nhập số qua bàn phím, công tắc, khoá B2 |
| `test_v28 het` | đơn vị 260/260 · dựng 18/18 · biên dịch 11/11 · chạy 100/100 |
| AP3b dựng lại | vẫn `7305dcc22786f6ff`: thư viện đổi không làm lệch AP3 |
| Ảnh | `thu-nghiem/AP4/xem-A/`: 20 màn + 4 tờ ghép (EN/VI × B2 = 0/1), đã soát bằng mắt |

## 3. Phát hiện (đã sửa)

- **PH-86**: Nút Report List 12.7 với Style 0…4 không biên dịch được ("HMI does not support SMC card"). Style 256 của v26 vẽ viền vuông. Đã dùng Style 259.
  ⚠ HMIApp không mô phỏng Report List (cả bản v26), nên **chức năng nút "Xem báo cáo" chưa kiểm được**, cần thử trên panel thật.
- **PH-87**: Lint chính xác báo giả 19 mục: X3 thiếu luật "cùng bit, mức ngược", X4 sót nút 12.x. Đã sửa cho cả loại trong `mcp-dpa/dpa_exact.py`.
- **PH-88**: `ui_kit_v28._lop_ngoai` bị trùng khoá giữa các màn, làm mất chip trạng thái màn 24. Đã sửa.

## 4. Khác mockup — cần chủ máy biết

1. Màn 9, ô 0 là **"Menu hệ thống panel"** (nút 12.6 của v26), không phải "Tài khoản".
2. Chấm công tắc màu **tối** theo D1 (mockup vẽ xanh).
3. Tiêu đề tiếng Việt rút gọn cho vừa một dòng.
4. Màn 5 **chưa hiện tên người đang đăng nhập**.
5. Công tắc vẫn giữ hộp **"Are you sure?"** của v26.

## 5. Việc tiếp

Thiết kế bổ sung đợt B–E (màn 19, 10, 14, 15, 17/18/20, màn 1) để chủ máy duyệt trước khi dựng. DNTD-11b nằm trong đợt B.
