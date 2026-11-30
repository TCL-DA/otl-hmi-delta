# M11 — MÁY DỰ ÁN 47 — 15 kg OTL-15 AUTO (seri 061126), Philippines — cập nhật 30/11/2026

Firmware **v3.15.4** env `may15kg` — commit `a8a940e`, tag `v3.15.4` (repo 100, nhánh feat/roast-lab-datasource, đã đẩy
GitHub) · HMI **v28.114.8** (110CS không USB + nút đèn CH8 + ô trống max rpm + preheat "Còn lại mm:ss" + đồ thị giãn
24 → 25 phút lúc rang 20:00 + 3 trục số °C / RoR / giờ rang, trục giờ LUÔN hiện + `$M51` = 0 → 15 phút + áp hút 50..200 Pa).

## Trạng thái nạp
- Firmware v3.15.4: **ĐÃ NẠP 29/11 15:52**, ST-Link, Verified OK, đọc lại flash trùng từng byte. Bản v3.15.3 đọc ra trước khi
  nạp lưu ở kho `43_Update_CMS_26\291126_M11-15kg-Philippines_v3.15.4\BAN-CU-tren-board_v3.15.3_doc-ra-291126_256KB.bin`.
- HMI v28.114.8: chủ máy tự nạp 29/11 (bản trục giờ). Bản áp hút 50..200 Pa (`2CC42062…`) mở sẵn DIAScreen 30/11 — chủ máy bấm
  Download. Nạp USB: `AP4\mo_dia_usb.py <file>` rồi bấm Download tay (panel firmware 1.0144: lệnh ngoài chỉ biên dịch).
- Artisan qua WiFi: module wifi vào mạng xưởng, Artisan Modbus TCP cổng 8899, slave 1, 57600 8N1 phía máy rang (29/11).
- Module relay ngoài Waveshare 8 kênh: đã đúng ID 7 / 38400 (`_tool_cau_hinh_relay_waveshare.py COM7` để dò lại).

| File | SHA-256 |
|---|---|
| `1_FIRMWARE_CMS_15_2026_Update_v3.15.4_M11-Philippines_V400_Vacuum_Loader_IO-den8.bin` | `5AE6DF058598A66566D9A2D6785B41C0A4093E24077E0F576A60E40A85D498BA` |
| `NAP-CAI-NAY_M11-Philippines_15kg_HMI-110CS_v28.114.8-khongUSB-den8-rpm-conlai-truc_291126.dpa` | `2CC4206283B4B4FA3498E39AE27C2E538218B043000AB77935EE4B28015C806B` |
| `BAN-CU-tren-board_doc-ra-281126_256KB.bin` (bản 23 KB có trên board trước khi nạp) | `C8FCE4A745C2F2C4BEFCD8ACCAA2A2999F43CCD2F6923955D9444C3E7F1FB513` |

Mã nguồn: `ma-nguon_firmware_v3.15.3_*.zip` + `MA-NGUON_v3.15.3.md` (dựng lại từ zip TRÙNG TỪNG BYTE).
Dựng lại firmware: `pio run -e may15kg`. HMI: `_script_dung_hmi_m11.py` (cần `_script_va_do_thi_20p.py` cùng chỗ).
Nạp lại bản cũ lên board: openocd `program {BAN-CU-…bin} 0x08000000 verify reset`.
