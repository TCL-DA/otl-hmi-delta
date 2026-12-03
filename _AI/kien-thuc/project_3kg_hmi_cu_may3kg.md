---
name: project-3kg-hmi-cu-may3kg
description: 19/10/2026 ĐÃ NẠP máy 3 kg HMI đời cũ (không màn $M62) bằng env may3kg — MACHINE_OPT_FIXED ghim cấu hình; Artisan ô 21 = mixer mới
metadata:
  node_type: memory
  type: project
  modified: 2026-10-19T05:04:43.759Z
---

19/10/2026 chủ máy cần nạp gấp máy rang **3 kg**: HMI ĐỜI CŨ (không màn Cấu hình máy $M62), không VR, vacuum qua ACI biến tần gió ID 5,
trống biến tần ID 4, relay ngoài ID 7, loader KHÔNG cân, đốt khói, tách đá, bếp THƯỜNG mồi 50 %.
Làm env `may3kg` (platformio.ini) + cờ mới `MACHINE_OPT_FIXED` (Config.h, MachineOpt.h): khác 0 thì ghim mcOpt, bỏ qua $M62,
và chép số ghim vào iMemHMI[62] để app thấy. Giá trị 0x8E2C. Hồ sơ: `docs/config/config-3kg-auto-io-1910.md`.
ĐÃ NẠP 19/10 ~12:03 — `Verified OK`. CHƯA đọc được log khởi động (rút ST-Link ngay sau nạp, COM17 FTDI im). CHƯA commit.

Cùng ngày chủ máy thêm **Artisan ô 21 = MIXER** (`MIXER_artisan_W`, Modbus_Slave.h) tách khỏi ô 13 cooling — chủ máy đã cài 21
trên Artisan. Ô 21 trước là `vacuumC_show_artisan` khai mà không dùng (áp hút ra ô 9). Áp cho MỌI env, không riêng 3 kg.

**Why:** firmware chung chặn rang khi $M62 = 0 (mã 422) — HMI cũ không có ô này. Bảng cỡ máy chỉ 6/12/15/30 kg (bit cỡ không
dùng trong logic, app không đọc) nên để mã cỡ 0.
**How to apply:** máy khác chạy HMI cũ thì thêm env với `-DMACHINE_OPT_FIXED=<bitmask có bit 15>`; static_assert chặn số vô lý.
Liên quan [[project-mot-ban-nhieu-may]] [[project-3kg-auto-hung]] [[feedback-hoi-du-phan-cung-bien-the]].
