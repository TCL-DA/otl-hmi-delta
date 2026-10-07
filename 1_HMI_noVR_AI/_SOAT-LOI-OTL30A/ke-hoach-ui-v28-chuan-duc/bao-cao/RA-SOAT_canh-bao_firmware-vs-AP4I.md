# Rà bảng cảnh báo HMI AP4I với mã firmware (08/10/2026 đêm — việc 3)

**Kết luận: không phải sửa HMI.** Mọi mã firmware được phép hiện đều có dòng chữ trên AP4I.

## Cách làm

- Mã firmware: 290 `#define STT_*` trong `include/MachineStatus.h` (commit `6e33f60`).
- Mã được phép hiện: **biên dịch nguyên hàm C** `sttIsOperatorVisible()` (zig c++) rồi chạy cho mã 0…500 → 174 mã
  (không dịch tay sang Python — tránh sai lệch). Bản nguồn dùng đo: `fw-02/loc_ma_hien_tren_hmi.cpp`.
- HMI: `dpa_alarm_export_full` bản `OTL-30A-AI-1007-v28-AP4I.dpa` → 290 dòng điều kiện `W40041 == mã` + 15 dòng chốt `$990`.

## Kết quả

| Kiểm | Số | Ghi chú |
|---|---|---|
| A. Mã được hiện mà HMI không có chữ | **0** | Vụ "thiếu 15 dòng" của FW-01 đã lấp ở L45 |
| C. Dòng HMI cho mã firmware không có | 0 | |
| D. Dòng HMI cho mã firmware lọc không hiện | 116 | Thừa, vô hại (giữ để firmware mở lọc sau này không phải sửa HMI) |
| E. Dòng HMI đang tắt cho mã được hiện | 0 | |
| F. Số đầu dòng khác mã điều kiện | 0 | |
| G. Chữ HMI khác chú thích firmware | 17 | Soi từng dòng: chỉ là firmware chú thích tiếng Anh / không dấu, HMI tiếng Việt — **cùng nghĩa** |

Lỗi nghiêm trọng 401–421: 401–414 và 417 tô đỏ (màu 192) và có dòng **chốt chờ xác nhận** (`$990`);
415, 416, 418–421 không đỏ, không chốt — đúng thiết kế L45 (cảnh báo / thông tin).

## Đề nghị (chờ chủ máy, chưa làm)

1. **Mã 421** "Bù hết mức mà BT vẫn không lên — kiểm gas/béc, cân nhắc xả tay": đòi thợ hành động ngay → đề nghị **tô đỏ + chốt** như 414.
2. Hai lỗi **Lua ghi thẻ nhớ** tìm ra khi soát web (web đã tự bù, sửa gốc ở đợt HMI sau):
   - Lua ghi giây Drop = 0: đọc `$616` (giây mốc) ngay lúc `$614` (mã mốc) đổi, mà macro đọc W40048 / W40049 bằng hai lần Modbus riêng.
     Sửa: Lua đọc giây mốc trễ 1 nhịp sau khi mã đổi.
   - Đồng hồ giây của Lua chậm ~6 % (đếm 4 vòng × 250 ms): mẻ 07/10 17:11 BT chạm 197 °C lúc 557 s theo Lua, firmware báo FCs 594 s.
     Sửa: lấy giây từ đồng hồ HMI `$620…$625`.
3. Bảng mã cho báo cáo "Thống kê cảnh báo" trên web (`noVNC/canh_bao_ma.py`, 57 mã lỗi/cảnh báo: mô tả EN + cách xử lý VI/EN)
   có thể dùng làm cột "Xử lý" cho dòng cảnh báo HMI nếu muốn.
