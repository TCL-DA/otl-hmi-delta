# Biên bản thử nghiệm T-PERF — thời gian đổi màn, bản thường so với bản bật làm mượt

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.14 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Bật làm mượt có làm chậm đổi màn không (đo trên bộ mô phỏng)? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Chỉ tham khảo; số thật đo ở G0-P / G5 |
| **Kết luận** | **Trên PC không thấy khác biệt giữa hai bản. Không dùng số này để quyết bật hay tắt làm mượt.** |
| Mức bằng chứng | E3 (HMIApp trên PC) — không đại diện cho panel thật |
| Bản thử | Bản dịch `OTL-30A-AI-1002-v27` (nguồn v27 `801db5371e62a714`) và bản dịch `OTL30A-thu-T3` — bản T3 của PHU-LUC-B B.7 (`antialiasing=1` + `ElementSmoothFont=1`) |
| Môi trường | HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py PERF PERF2` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.12); đã đối chiếu `T-PERF\ket-qua.json` và `ket-qua_cham.json` |

## 1. Mục tiêu

Có một con số tham khảo trước khi thử trên panel thật (AP0-P, D20).

## 2. Cách làm

Đổi màn 2 ↔ 6, 10 lần mỗi chiều, chụp màn liên tục. Thời gian tính từ lúc ghi lệnh (hoặc từ lúc nhả chạm) tới khung chụp đầu tiên khớp ảnh mẫu của màn đích; so trên ảnh thu nhỏ 64 × 38 mức xám, ngưỡng lệch trung bình 1,5. Mỗi lần chụp mất khoảng 16,8 ms. Hai cách ra lệnh: chạm nút trên màn (ô "Loop./Prof" sang màn 6, nút quay lại về màn 2), và ghi số màn vào khối điều khiển W40050.

## 3. Số đo

| Cách đổi màn | Bản | 2 → 6: trung vị (nhỏ nhất – lớn nhất) | 6 → 2: trung vị (nhỏ nhất – lớn nhất) |
|---|---|---|---|
| Chạm nút | v27 | 32 ms (18 – 34) | 32 ms (15 – 50) |
| Chạm nút | bật mượt (T3) | 32 ms (23 – 36) | 34 ms (28 – 1 614) |
| Khối điều khiển W40050 | v27 | 2 299 ms (386 – 2 334) | 2 324 ms (2 267 – 4 469) |
| Khối điều khiển W40050 | bật mượt (T3) | 2 291 ms (253 – 2 349) | 2 291 ms (1 917 – 3 943) |

- Độ phân giải phép đo là một lần chụp, khoảng 17 ms; 32 ms tương đương hai lần chụp.
- Bản bật mượt có một lần 1 614 ms trong 20 lần chạm; không lặp lại.

## 4. Bằng chứng

`T-PERF\ket-qua.json` (qua khối điều khiển), `T-PERF\ket-qua_cham.json` (chạm). Phép thử này không có ảnh.

## 5. Kết luận

Trên PC, bật làm mượt không làm đổi thời gian đổi màn. Số thật phải đo trên panel.

## 6. Ảnh hưởng tới kế hoạch

- Quyết bật/tắt từng nhóm làm mượt để ở AP0-P (D20).
- **PH-28:** đổi màn qua khối điều khiển mất khoảng 2,3 s trên bộ mô phỏng, trong khi chạm trực tiếp chỉ khoảng 32 ms. Firmware đổi màn qua W40050 có thể chậm tương tự; đo trên panel thật ở AP0-P.
- Không cần ĐNTĐ.
