# Biên bản thử nghiệm T-MODE — khoá đổi chế độ, ẩn/hiện, khoá ô gas, macro C.5

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.11 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | (a) Nút chế độ W40023 khoá bằng coil riêng tính từ W40001 · (b) ẩn/hiện theo B5 · (c) khoá ô gas theo W40015 · (d) Đảo / Làm nguội khi tự động · (e) macro C.5 mới |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | (a) có biển cấm, W40023 không đổi, đúng cả khi B2 đảo chiều · (b)(c) đúng · (d) ghi lại hành vi · (e) đúng đặc tả C.5 |
| **Kết luận** | **✅ a, b, c2, d, e. ❌ c1: khoá liên động bằng bit của word bị trình biên dịch từ chối — đã có đường thay c2 (coil gương).** |
| Mức bằng chứng | E3 (HMIApp trên PC). Phần (d) có board ảo chạy firmware sau FW-01. Phần c1 là E2 (lỗi biên dịch) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-MODE.dpa` `6064ee8c3e15e57d`, `OTL30A-T-MODEB.dpa` `18319baf7181340b` (không biên dịch được), `OTL30A-T-MODE2.dpa` `92350ab1e3bae790` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` · board ảo `tools/fw_sim/out/otl_fw_sim_fw01.exe` |
| Lệnh | `chay_T.py MODE MODE2`, `chay_mode_d.py` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.9); đã đối chiếu 3 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

D18 đặt ba luật macro: macro nền không tự ghi W40001; nút dừng mẻ luôn bấm được khi mẻ đang chạy; khoá đổi chế độ bằng coil riêng tính từ W40001, không dùng B2 / B3. D4 gộp hai màn vận hành và giữ Đảo / Làm nguội ở cả hai chế độ. Phép thử này kiểm cả hai quyết định trước khi vào AP3.

## 2. Số đo

### (a) Khoá đổi chế độ bằng coil riêng B12 — ✅

Macro nền tính B12 = 1 khi W40001 = 1. Nút chế độ (màn 2, phần tử 91) khoá liên động theo B12.

| Tình huống | W40001 | B12 | B2 | W40023 sau khi chạm nút chế độ |
|---|---|---|---|---|
| Nghỉ | 0 | 0 | 0 | 0 → 1 (đổi được) |
| Đang có mẻ | 1 | 1 | 0 | giữ 0 |
| Đang có mẻ, đặt B2 = 1 | 1 | 1 | 1 | giữ 0 |
| Đang có mẻ, đặt B2 = 0 | 1 | 1 | 0 | giữ 0 |
| Về nghỉ | 0 | 0 | 0 | B12 về 0 |

Biển cấm hiện trên nút chế độ khi B12 = 1 (ảnh `zoom_khoa.png`, `to_a-c-e.png` ô a3 — đã soi).

### (b) Ẩn/hiện theo bit B5 — ✅ cả hai chiều

| W40023 | B5 | `VisibleCondition` | Phần tử hiện |
|---|---|---|---|
| 0 | 0 | 1 | có |
| 0 | 0 | 0 | không |
| 1 | 1 | 1 | không |
| 1 | 1 | 0 | có |

Luật: `VisibleCondition=1` hiện khi bit = 0; `VisibleCondition=0` hiện khi bit = 1. Lần chạy đầu (bản MODE) không kết luận được phần (b) vì script không đo được điểm khác nền ở trạng thái W40023 = 1; bản MODE2 dựng thêm để có đủ hai chiều.

### (c1) Khoá liên động bằng bit của word — ❌

`InterLockVar={Link2}1@W40015.1` (bản MODEB) → lỗi biên dịch "Element property - input value of Interlock Address is incorrect". Địa chỉ khoá liên động phải là coil.

### (c2) Khoá ô gas bằng coil gương B13 — ✅

Macro nền tính B13 = 1 khi W40015 = 2 (nguồn gas tự động). Ô gas `$M36` và hai nút ± khoá liên động theo B13.

| Nguồn gas | B13 | `$M36` trước | Sau khi chạm |
|---|---|---|---|
| Tự động (W40015 = 2) | 1 | 40 | giữ 40 sau 3 lần chạm ± |
| Thợ | 0 | 40 | chạm + lên 45; chạm − về 40 |

### (d) Đảo / Làm nguội khi tự động — ✅ (board ảo, firmware sau FW-01)

Bật W40004 và W40005, đọc lại mỗi giây:

| Trạng thái | Thời gian đọc | W40004, W40005 |
|---|---|---|
| 1. Rảnh, rang thường | 8 s | giữ 1, 1 |
| 2. Rảnh, tự động, đã nạp hồ sơ | 8 s | giữ 1, 1 |
| 3. Mẻ tự động đang chạy | 12 s | giữ 1, 1 |

Firmware không ghi đè. Log board ảo ghi relay làm nguội và relay ngoài kênh 2 bật/tắt đúng theo lệnh. Cũng đo được: sau START ở tự động, W40015 = 2 ngay, trước khi nạp (W40082 còn 0).

### (e) Macro C.5 — ✅

| Ca | Trạng thái trước | Chạm | Kết quả |
|---|---|---|---|
| e1 | Tự động, chưa nạp hồ sơ (W40119 = 0) | START | W40001 giữ 0 — không chạy; biển cấm trên START |
| e2 | Tự động, đã nạp hồ sơ (W40119 = 1) | START | W40001 = 1, B12 = 1 |
| e3 | Đang chạy, cửa xả mở (W40008 = 1) | DỪNG | W40001 = 0 — dừng được |
| e4 | Đang chạy, W40119 về 0 | chờ 2 s | W40001 giữ 1 — macro nền không huỷ mẻ. Chạm DỪNG sau đó: W40001 = 0 |
| e5 | Rang thường | START rồi DỪNG | W40001 0 → 1 → 0 |

Văn bản hai macro đã thử: `MACRO_NEN_C5`, `MACRO_START_C5` trong `build_T.py`.

## 3. Bằng chứng

- `T-MODE\ket-qua.json`, `ket-qua_mode2.json`, `ket-qua_d_board-ao.json`
- `T-MODE\to_a-c-e.png` (đã soi), `zoom_khoa.png` (đã soi), `zoom_o-gas_tu-dong.png`, `mode2_che-do-0.png`, `mode2_che-do-1.png`, `d1_me-tu-dong-dang-chay.png`, `d2_sau-khi-thu-dao-lam-nguoi.png`
- Bản MODEB: `bien-dich_073052.json`, mục MODEB — hộp thoại "Find 1 error(s)! 119 warning(s); please refer to the output table for correction.", không có bản dịch sau 135 s. Thư mục `T-MODEB_bien-dich-do\` rỗng. Chữ của dòng lỗi được đọc từ bảng Output bằng `dia_loi_bien_dich.py` trong phiên chạy thử và chép vào nhật ký AP0.2; không có file riêng lưu dòng chữ này (ghi PH-34).

## 4. Kết luận

✅ a, b, c2, d, e. ❌ c1 — địa chỉ khoá liên động phải là coil; c2 thay được.

## 5. Ảnh hưởng tới kế hoạch

- D18 và D4 làm được như đã quyết. **Không cần ĐNTĐ.**
- Hai coil mới của v28: **B12** (khoá đổi chế độ, R-MOD-04) và **B13** (gương nguồn gas tự động, khoá ô gas — R-MOD-06 phần gas). Khoá ô ± trống và gió theo nguồn vẫn chờ FW-02 mục 3.
- Kiểm lại khi viết biên bản: `dpa_addr_usage` trên v26 báo B12 và B13 chưa có chỗ dùng nào; firmware chỉ định nghĩa coil 1–7 (`Define.h:918-924`) và đọc cả khối B1–B20 (`Modbus_Master.h:453-511`) nhưng không dùng B12, B13.

## 6. Giới hạn

- Phần (a), (c2), (e) thử bằng cách ghi thanh ghi từ script, không có firmware. Phần (d) có board ảo.
- Chưa thử trên máy thật. Firmware 02/10 đang trên máy có chiều khoá B2 ngược; phép thử (a) đã đặt B2 cả hai chiều và kết quả không đổi.
