# M12 — 15 kg OTL-15 AUTO, Malaysia — 03/12/2026

Chủ máy: code và HMI **y chang M11** (`9_HMI-110CS_15kg_M11-Philippines`). Hai file trùng từng byte với M11, chỉ đổi tên.
Firmware **v3.15.4** env `may15kg` — commit `a8a940e`, tag `v3.15.4` · HMI **v28.114.8** (bản áp hút 50..200 Pa).

## Trạng thái nạp
- Firmware v3.15.4: **ĐÃ NẠP 03/12/2026**, ST-Link, Verified OK.
- HMI v28.114.8: chủ máy báo đã nạp 03/12 (USB, DIAScreen). Chưa đối chiếu trên màn.
- Sau khi nạp firmware, board đứng ở bước tự kiểm: **HMI chưa trả lời (mã 281)** — chưa qua bước dò BT / ET / biến tần /
  relay ngoài / thẻ SD.
- Phần cứng coi như M11, chưa hỏi lại từng mục. `$M62` = 0x8EBC (36540).
- Bản cũ trên board (firmware rang đời cũ, 256 KB) chỉ lưu ở kho nội bộ `031226_M12-15kg-Malaysia_v3.15.4`, không đưa lên repo.

| File | SHA-256 |
|---|---|
| `1_FIRMWARE_CMS_15_2026_Update_v3.15.4_M12-Malaysia_V400_Vacuum_Loader_IO-den8.bin` | `5AE6DF058598A66566D9A2D6785B41C0A4093E24077E0F576A60E40A85D498BA` |
| `NAP-CAI-NAY_M12-Malaysia_15kg_HMI-110CS_v28.114.8-khongUSB-den8-rpm-conlai-truc_291126.dpa` | `2CC4206283B4B4FA3498E39AE27C2E538218B043000AB77935EE4B28015C806B` |
| `BAN-CU-tren-board_doc-ra-031226_256KB.bin` (chỉ ở kho nội bộ) | `8B3AE8D99A45B96E4019AA403318A06C9218CD54FD630E21B90A4D0C27E86527` |

Mã nguồn + dựng lại: xem README của M11.
