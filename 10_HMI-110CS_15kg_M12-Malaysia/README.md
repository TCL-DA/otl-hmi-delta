# M12 — 15 kg OTL-15 AUTO, Malaysia, board V300 — 03/12/2026

Giống M11 (`9_HMI-110CS_15kg_M11-Philippines`) nhưng **board V300** → firmware dựng riêng, ⛔ **không nạp bin V400 của M11**.
Firmware **v3.15.4** env `may15kg_v300` (repo firmware: `docs/config/config-15kg-auto-M12.md`) · HMI **v28.114.8**, trùng
từng byte M11 (áp hút 50..200 Pa).

## Trạng thái nạp
- Firmware V300: **ĐÃ NẠP 03/12/2026**, ST-Link, Verified OK (trước đó lỡ nạp bản V400, đã thay).
- HMI v28.114.8: chủ máy báo đã nạp 03/12 (USB, DIAScreen). Chưa đối chiếu trên màn.
- Board đứng ở bước tự kiểm: **HMI chưa trả lời (mã 281)**, chưa rõ nguyên nhân. Chưa chạy thử máy.
- Ngoài board, phần cứng coi như M11, chưa hỏi lại từng mục. `$M62` = 0x8EBC (36540).
- Bản cũ trên board (256 KB) chỉ lưu ở kho nội bộ, không đưa lên repo.

| File | SHA-256 |
|---|---|
| `1_FIRMWARE_CMS_15_2026_Update_v3.15.4_M12-Malaysia_V300_Vacuum_Loader_IO-den8.bin` | `B0A65F378D147BD403A4AD2D9C603927068FC6003E97192EB509FB621E288208` |
| `NAP-CAI-NAY_M12-Malaysia_15kg_HMI-110CS_v28.114.8-khongUSB-den8-rpm-conlai-truc_291126.dpa` | `2CC4206283B4B4FA3498E39AE27C2E538218B043000AB77935EE4B28015C806B` |
| `BAN-CU-tren-board_doc-ra-031226_256KB.bin` (chỉ ở kho nội bộ) | `8B3AE8D99A45B96E4019AA403318A06C9218CD54FD630E21B90A4D0C27E86527` |
