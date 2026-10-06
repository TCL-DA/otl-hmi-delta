# Biên bản thử nghiệm T-CURVE — bật/tắt kênh và đường nền trên đồ thị

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.9 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | (1) Bật/tắt từng kênh của đồ thị 9.1 lúc chạy được không? (2) Vẽ được đường nền (hồ sơ tham chiếu) không? — phần (2) chỉ khảo sát |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Ẩn/hiện đúng kênh |
| **Kết luận** | **❌ (1) không bật/tắt được kênh của 9.1 lúc chạy. ❌ (2) không có đường nền trên 9.1. 🟨 Hướng thay 9.1 bằng đồ thị X-Y 8.2 cho AP5 — chưa chứng minh, phải thử riêng.** |
| Mức bằng chứng | E3 (HMIApp trên PC); khảo sát 14 project mẫu là E2 |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-CURSOR.dpa` `c16fa43b05d9ab40` (phần W40052 / W40053), CURVE2 `d4f043d06ba2f7bd`, CURVE3 `505f49e3b9fea1c5`, CURVE4 `ad0d6a98851a1d8b`, CURVE5 `e5f658e3435b82ee`, CURVE6 `a504781e08318a21`, CURVE7 `293c4c3173a0a159` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py CURSOR CURVE2 CURVE3 CURVE4 CURVE7`, `do_co_xy.py` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.7); đã đối chiếu 5 file JSON của `T-CURVE\`, khoá `curve` trong `T-CURSOR\ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

K42 (bấm chú giải để bật/tắt từng đường) và K39 (đường nền hồ sơ cũ, yêu cầu khách R-CUS-B9) đều xếp 🔷 dựa trên khoá `CtrlCurve`, `RefereceCurve`, `EnableTimeLapseCurve` thấy trong binary.

## 2. Cách làm và số đo

### (1) Bật/tắt từng kênh lúc chạy — ❌

| Cách thử | Bản | Kết quả |
|---|---|---|
| Khảo sát 14 project mẫu (Delta, của Sáng, v26) | — | Đồ thị 9.1 chỉ có `CurveEnableN`, cố định lúc thiết kế. Không project nào dùng `CtrlCurve*` trên phần tử |
| Ghi từ điều khiển đồ thị W40052 = 1, 2, 4, 8, 16, 255, 0 rồi W40053 = 1, 2, 255, 0 | CURSOR | Đồ thị không đổi. Số điểm đổi trong vùng vẽ: 0, 19, 19, 19, 19, 19, 31, 31, 31, 31, 43 — tăng dần theo mẫu mới vẽ thêm |
| `OffsetVar6=$967`, `OffsetVar5=$968`; ghi 500 / 2000 / 30000 / −2000 | CURVE2 | Hộp đường BT [46, 48, 741, 337] và ET [46, 48, 707, 192] không đổi qua cả 8 bước |
| Chèn tay `VisibleLink`, `VisibleVar={Link2}1@B5`, `VisibleCondition` vào phần tử 9.1 | CURVE7 | Runtime bỏ qua: B5 = 1 đồ thị vẫn hiện (đường BT 256 điểm ở cả B5 = 0 và B5 = 1) |

### (2) Đường nền (hồ sơ tham chiếu) — ❌ trên đồ thị 9.1

| Cách thử | Bản | Kết quả |
|---|---|---|
| `EnableTimeLapseCurve=1` | CURVE3 | Hình giống hệt v26 (đường BT 308 điểm sau nạp, 342 điểm sau chạm ở cả hai bản). Chuỗi giao diện DIAScreen: "Time-lapse mode (sampling points filtering/compression)" → đây là nén điểm mẫu, không phải đường nền |
| Đồ thị X-Y 8.2 (mẫu Delta) đặt đè lên vùng vẽ của 9.1. Mảng X `$800…` (giây), Y `$830…` (BT ×10), số điểm `$860`. Cờ vẽ số 3 = W40052 bit 2, cờ xoá = bit 10 | CURVE4 | Vẽ đúng: 1 594 điểm trong hộp [47, 77, 786, 339]. Đổi mảng rồi bật cờ thì vẽ lại (hộp [47, 121, 786, 287]). Cờ xoá thì xoá. **Nhưng nền đặc màu (192, 192, 192) che hết đường rang của 9.1** — đường BT chỉ còn 18 điểm (chấm chú giải) |
| Như CURVE4, `Translucent=0` | CURVE6 | Vẫn nền đặc |
| Như CURVE4, thêm `RefereceCurve=1` | CURVE5 | Chỉ thêm vạch ngang giới hạn, không phải đường hồ sơ |

### Luật runtime đo được

- HMI tự trả cờ đồ thị về 0 sau khi xử lý (`ReadCtrlFlagAutoClear=1`), mất 0,4…2,6 s trên bộ mô phỏng. Phải ghi cờ rồi chờ nó về 0, không giữ theo thời gian cố định.
- Đồ thị X-Y 8.2: cờ vẽ = bit (số cờ − 1), cờ xoá = bit (số cờ + 7) của từ điều khiển đồ thị; nền luôn đặc.
- Cổng Modbus TCP của bộ mô phỏng chỉ thấy `$0…$1023`.

## 3. Bằng chứng

- `T-CURVE\ket-qua_offset.json`, `ket-qua_visible.json`, `ket-qua_timelapse.json`, `ket-qua_xy.json`, `ket-qua_co-xy_CURVE4.json`
- `T-CURVE\to_xy_CURVE4.png` — đã soi: nền xám đặc phủ kín vùng vẽ, chỉ còn đường tham chiếu.
- `T-CURVE\to_offset.png`, `to_timelapse.png`, `to_xy_CURVE5.png`, `to_xy_CURVE6.png`
- `T-CURSOR\ket-qua.json` (khoá `curve`), `T-CURSOR\c_W40052_*.png`, `c_W40053_*.png`

## 4. Kết luận

- ❌ Đồ thị 9.1 không ẩn/hiện kênh lúc chạy, không nhận `VisibleVar`.
- ❌ Đồ thị 9.1 không có đường nền. "Time-lapse" là nén điểm mẫu; `RefereceCurve` là vạch giới hạn.
- 🟨 Hướng cho AP5: thay hẳn 9.1 bằng X-Y 8.2 hai đường (nền + thực), macro HMI gom mẫu vào mảng. Hướng này mất con trỏ và lịch sử native, và chưa thử: số điểm tối đa, tốc độ vẽ lại; firmware phải gửi mảng hồ sơ.

## 5. Ảnh hưởng tới kế hoạch

- K42: 🔷 → ❌. Chú giải v28 chỉ hiển thị, không bấm.
- K39: 🔷 → ❌ trên 9.1.
- R-CUS-B9 đã xếp ở AP5 (D6). Khi mở AP5 phải thiết kế lại và thử riêng trước khi nhận lời với khách → **ĐNTĐ-05**.
- PHU-LUC-B: `CtrlCurve` là từ điều khiển của đồ thị 8.x, không bật/tắt kênh của 9.1 (PH-29).
- PH-28: khối điều khiển phản hồi chậm trên bộ mô phỏng (cờ đồ thị 0,4…2,6 s).

## 6. Chưa thử

Hai màn, hoặc màn phụ, chứa đồ thị có bộ kênh khác nhau (bật/tắt kênh bằng cách đổi màn).
