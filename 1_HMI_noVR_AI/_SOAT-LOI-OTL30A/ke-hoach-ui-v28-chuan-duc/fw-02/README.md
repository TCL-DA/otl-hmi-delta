# FW-02 mục 2 — nhịp tim board → HMI (làm đêm 08/10/2026, CHƯA nạp, CHƯA commit)

Chủ máy giao trong 20 việc đêm 07→08/10 (việc 14): "FW-02 nhịp tim board↔HMI. Code + build + chạy board ảo, KHÔNG nạp".
Chỉ làm **mục 2** của FW-02 (KE-HOACH §7.2). Mục 1, 3, 4, 5, 6 chưa làm.

## Thay đổi (bản vá `FW-02_muc2_nhip-tim.patch`, gốc firmware `6e33f60`, 18 dòng)

- `Define.h`: `HEARTBEAT_W 59` (W40059 — firmware và HMI AP4I đều chưa dùng), `HEARTBEAT_MS 1000`.
- `Program.h`: `heartbeatTask()` — mỗi giây tăng bộ đếm và ghi W40059 **vô điều kiện** (rảnh hay đang rang).
  Đang mất HMI (`modbusFailCount[MB_DEV_HMI] > 0`) thì bỏ lượt ghi để không cộng thêm thời gian chờ vào vòng lặp.
- `main.cpp`: gọi `heartbeatTask()` trong `loop()` sau `roastMarkTask()` (không trong ngắt).

## Kiểm

- Build `pio run -e genericSTM32F103RC`: đạt, RAM 73,1 % (+8 B), Flash 40,7 %.
- Board ảo (`tools/fw_sim`, `OTL_FW_SRC` = cây đã vá → `otl_fw_sim_fw02.exe`) + HMIApp chạy AP4I, `test_nhip_tim.py` **3/3**:
  W40059 tăng ~1/giây lúc máy rảnh `[5, 6, 6, 7, 8, 9, 10]`; ca phá tắt board → đứng yên `[11 ×5]`;
  ca phá board bản cũ → luôn 0.
- Chưa kiểm: nhánh bỏ lượt khi mất HMI (cần giả lập HMI mất kết nối giữa chừng).

## Việc còn lại để dùng được

1. HMI: macro đồng hồ chép W40059 → ô `$`, so với giây trước; đứng yên > 3 s thì bật lớp "MẤT KẾT NỐI BOARD"
   (thay macro tạm HB2 chỉ chạy khi đồng hồ rang chạy — P20, kịch bản C.6 số 11). Lưu ý: macro đồng hồ panel thật chạy ~1,95 lần/giây.
2. Web 6081: đọc ô đó, báo "board không phản hồi" trên thanh trạng thái.
3. Chủ máy cho lệnh: áp bản vá vào firmware chính, commit, nạp board.

Áp bản vá: `git apply FW-02_muc2_nhip-tim.patch` tại thư mục firmware (cây sạch ở `6e33f60` hoặc mới hơn).
