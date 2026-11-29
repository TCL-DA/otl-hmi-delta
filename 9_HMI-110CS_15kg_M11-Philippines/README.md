# M11 — MÁY DỰ ÁN 47 — 15 kg OTL-15 AUTO (seri 061126), Philippines — 28/11/2026

Firmware **v3.15.3** env `may15kg` — commit `e9d63c3`, tag `v3.15.3` (repo 100, nhánh feat/roast-lab-datasource, đã đẩy
GitHub) · HMI **v28.114.7** (110CS không USB + nút đèn CH8 + ô trống max rpm + đồ thị giãn ở phút rang 20 + preheat "Còn lại mm:ss").
Bản HMI đã nạp lên panel 28/11 là **v28.114.5** (chưa có ô còn lại preheat) — v28.114.7 CHƯA NẠP.

## Trạng thái nạp (28/11/2026)
- Firmware: **ĐÃ NẠP 16:38**, ST-Link, Verified OK.
- HMI: nạp qua USB (DIAScreen hiện cửa sổ — chủ máy đồng ý). Panel nâng firmware 1.0128-7 → 1.0144-5, truyền
  16:47–17:00, rớt USB 17:00:24 — **chưa xác nhận đã lên panel** (nhìn panel: màn PIN / "Drum light" trong Auxiliary).
- Module relay ngoài Waveshare 8 kênh: đã đúng ID 7 / 38400 (`_tool_cau_hinh_relay_waveshare.py COM7` để dò lại).

| File | SHA-256 |
|---|---|
| `CMS_15_2026_Update_v3.15.3_M11-Philippines_V400_Vacuum_Loader_IO-den8.bin` | `C3D06D9BDCF730547F1F94BAC6DBF47CB02EAED9D2EC3229D86EF0F76A5C2E08` |
| `HMI_M11-Philippines_15kg_DOP-110CS_v28.114.7-khongUSB-den8-rpm-conlai_291126.dpa` | `ADEB80AA4C4430FEDDA1ABEDADD8ED1F56841846BC256C0656F9E6842B116A4C` |
| `BAN-CU-tren-board_doc-ra-281126_256KB.bin` (bản 23 KB có trên board trước khi nạp) | `C8FCE4A745C2F2C4BEFCD8ACCAA2A2999F43CCD2F6923955D9444C3E7F1FB513` |

Mã nguồn: `ma-nguon_firmware_v3.15.3_*.zip` + `MA-NGUON_v3.15.3.md` (dựng lại từ zip TRÙNG TỪNG BYTE).
Dựng lại firmware: `pio run -e may15kg`. HMI: `_script_dung_hmi_m11.py` (cần `_script_va_do_thi_20p.py` cùng chỗ).
Nạp lại bản cũ lên board: openocd `program {BAN-CU-…bin} 0x08000000 verify reset`.
