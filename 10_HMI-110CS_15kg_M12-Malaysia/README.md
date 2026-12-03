# M12 — 15 kg OTL-15 AUTO, Malaysia, board V400 — 03/12/2026

Code và HMI giống M11 (`9_HMI-110CS_15kg_M11-Philippines`), hai file trùng từng byte, chỉ đổi tên.
Firmware **v3.15.4** env `may15kg` (repo firmware: `docs/config/config-15kg-auto-M12.md`) · HMI **v28.114.8** (áp hút 50..200 Pa).

## Trạng thái
- Firmware: **ĐÃ NẠP board V400 03/12/2026**, ST-Link, Verified OK.
- HMI: chủ máy nạp 03/12 (USB, DIAScreen). Board và HMI đã nói chuyện được; BT, ET, hai biến tần, thẻ SD không lỗi.
- `$M62` trên HMI đang là **0x848C**: áp hút, loader, tách đá, cỡ 15 kg. Đang TẮT so với M11 (0x8EBC): cân, relay ngoài, đốt khói, khuấy relay riêng — chờ chủ máy xác nhận.
- Chưa chạy thử máy / chưa đốt.
- Board V300 dùng lúc đầu đã tháo ra, chứa firmware env `may15kg_v300`. ⛔ Không nạp chéo V300 ↔ V400.
- Bản cũ trên hai board chỉ lưu ở kho nội bộ, không đưa lên repo.

| File | SHA-256 |
|---|---|
| `1_FIRMWARE_CMS_15_2026_Update_v3.15.4_M12-Malaysia_V400_Vacuum_Loader_IO-den8.bin` | `5AE6DF058598A66566D9A2D6785B41C0A4093E24077E0F576A60E40A85D498BA` |
| `NAP-CAI-NAY_M12-Malaysia_15kg_HMI-110CS_v28.114.8-khongUSB-den8-rpm-conlai-truc_291126.dpa` | `2CC4206283B4B4FA3498E39AE27C2E538218B043000AB77935EE4B28015C806B` |
