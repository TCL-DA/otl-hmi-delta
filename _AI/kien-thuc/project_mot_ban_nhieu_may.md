---
name: project-mot-ban-nhieu-may
description: Mục tiêu 13/10/2026 — 1 firmware + 1 nguồn HMI cho mọi biến thể (VR, vacuum, loader, cân, 110CS/110WS), chọn trên màn ẩn Master
metadata:
  type: project
---

Chủ máy 13/10/2026: dùng code + giao diện này cho nhiều phiên bản máy — VR/không VR (VR = biến trở vật lý), có/không vacuum,
có/không loader, có/không cân, panel DOP-110CS / DOP-110WS. Đã chốt: **chọn cấu hình lúc chạy trên màn ẩn (đăng nhập Master)**,
không dựng firmware riêng từng máy.

Đã chốt 13/10: VR 2 bản (VR2 = gas+gió, VR3 = gas+gió+trống, giữ +/− dự phòng); loader không cân nạp theo thời gian
(loader, cân độc lập); relay ngoài ID 7 là tuỳ chọn thứ 5; xưởng có panel 110CS; thứ tự R0→R1→R2. 48 cấu hình × 2 panel.
Chốt thêm 13/10: máy chưa cấu hình = CHẶN rang; loader không cân dừng theo số giây cài; gió LUÔN 0–10 V, trống LUÔN RS485,
vacuum đọc áp qua ACI biến tần gió RS485 (ID 5); BT/ET luôn RS485; chỉ board V400; MỌI cỡ 6/12/15/30 kg — chọn cỡ (bit 6–8)
nạp bộ mặc định của cỡ, thợ tinh chỉnh $M. Gói: R0 (30 kg) → R0.1 (thêm cỡ) → R1 (110CS) → R2 (tự dò).

Chốt thêm: bit 9 đốt khói, 10 tách đá, 11 khuấy/quạt khay nguội relay riêng; chỉ gas (thường/premix, ô 29 vào màn cấu hình);
app + web tự ẩn theo MC_OPT qua PC_Link (cùng R0); máy ĐẦU TIÊN dùng bản chung = máy 30 kg đang làm (không kịp thì giao LO84).

Kế hoạch Rev 4 (chờ duyệt bắt đầu R0): `docs/plan/plan-mot-ban-nhieu-may.md` — word `MC_OPT` bitmask trong khối $M (bit15 = đã cấu hình,
0 = giữ hành vi cũ), gói R0 (110WS) → R1 (110CS sinh bằng script, 2 chỗ model) → R2 (tự dò RS485).
**Why:** bán nhiều cấu hình mà không nhân bản code/HMI. **How to apply:** chưa sửa code khi chủ máy chưa duyệt; bit: 0 VR gas+gió, 1 VR trống, 2 vacuum, 3 loader, 4 cân, 5 relay ngoài, 15 đã cấu hình.
Liên quan: [[project-code-30kg-khong-vr-110ws-cacao-ca-phe]], [[feedback-ke-hoach-chi-tiet-chuan-duc]], [[feedback-ke-hoach-goi-ban-duoc-tung-phan]]

**Tiến độ 13/10/2026:** R0 bước firmware xong trên mô phỏng (MachineOpt.h + MachineOptService.h, $M62, test
`tools/fw_sim/test_mc_opt.py` 16/16). Chưa nạp, chưa commit. ⛔ Firmware này + HMI chưa có $M62 ⇒ máy bị chặn rang.
Bẫy bài thử: pipe `otl_hmi_link` đánh số ô = 40001 + địa chỉ board (W40002 là ô 40002, không phải 1); bếp premix ảo có lửa sau 40 s.

**Tiến độ 13/10/2026 (chiều):** R0 HMI (Z55 `ui_cau_hinh.py`, màn 36, LO85) + app (`setMcOpt`, `mc_opt` trong snapshot) xong trên
mô phỏng — trọn hệ 19/19, điểm ảnh 10/10, 9 bài 159/159, app 8/8. Firmware thêm $M63. Chưa nạp bàn thử, chưa build EXE,
chưa commit. ⛔ Nạp firmware + HMI LO85 THÀNH CẶP. Hồ sơ $M emu 30 kg nay có $M62 = 36604.

**14/10/2026 — R0 đã COMMIT** (repo 100: fw `af2639f`, app `22c9c5e`; repo 113_HMI `fb2ed79` = Z54 + Z55, bản ZOOM89/LO89 đang trên bàn thử).
Bàn thử thật: 5 cấu hình đại diện 20/20 (`rang-that/thu_5_cau_hinh.py`). Bàn thử CÓ biến tần gió ID 5 + relay ngoài ID 7, KHÔNG núm vặn
(VR đọc 0 %), KHÔNG cân Bluetooth (chủ máy xác nhận 14/10). ⛔ Tín hiệu lửa CH1 bàn thử = CÔNG TẮC TAY chủ máy: board chỉ CHỐT $M62 khi
KHÔNG có lửa (mcOptIdle có gasSignal) và đóng gas sau 75 s không lửa (414) → đổi cấu hình: công tắc TẮT; rang: công tắc BẬT.
Cột "lửa" trong log rang_that là lửa LÒ ẢO (lo.json), KHÔNG phải chân CH1 board — chân CH1 đọc ở `$820.0`.
Rang bàn thật chủ máy chọn 2 mẻ thường + 2 mẻ AUTO: `rang-that/rang_5_cau_hinh.py` (C1 tắt hết + C6 đủ bộ bàn thử).
