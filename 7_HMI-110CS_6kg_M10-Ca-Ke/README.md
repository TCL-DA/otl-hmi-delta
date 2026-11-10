# M10 — máy rang 6 kg Cà Kể — HMI DOP-110CS

**Đang chạy trên máy (nạp 10/11/2026 14:55):** `NAP-CAI-NAY_M10-Ca-Ke_6kg_HMI-110CS_v28.114.2-khongUSB-trong71rpm_101126.dpa`
(SHA-256 `2F813693B7F726D3…`)

- HMI v28 bản dựng 114, sửa lần 2 cho M10. Mở bằng **DIAScreen 1.9**, nạp qua **cáp USB** (110CS không có cổng mạng).
- `.1` — máy **không cắm USB vào panel**: Lua tắt ghi mẻ ra USB (EM0); bản v28.114 thường báo "EM0_100002 Write Error".
  Mỗi lần bật máy, ô `$M53..$M61` (màn *Rang tự động, an toàn*) ngoài dải → tự về mặc định.
- `.2` — **số vòng trống max 71 rpm** (máy 6 kg): 2 ô rpm màn chính nhân Hz biến tần trống × 0,0142 (bản v28 để 0,0098 = 49 rpm máy 30 kg).
- Không bật mật khẩu nạp (`NeedPWD = 0`) → nạp lại không bị hỏi.
- Đi cặp firmware **v3.15.1** env `may6kg`, board **V300** (đọc được hồ sơ đời cũ `.TXT` trên thẻ SD).
- Cấu hình máy: *Cài đặt › Hệ thống › Máy* `$M62 = 0x861F` (34335).

⛔ Nạp USB tự động: lệnh `WM_COMMAND` Download (50068) chỉ biên dịch rồi KHÔNG truyền với panel firmware 1.0144 →
bấm nút ribbon **"Download All Data"** qua UI Automation (Invoke) thì truyền được (~3,5 phút, panel tự khởi động lại).

Gói nạp đủ (firmware + HMI + hướng dẫn + mật khẩu): `F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\M10_6kg_Ca-Ke_DOP-110CS_board-V300\`.
Bản cũ: `_ban-cu\`. Nguồn dựng: `1_HMI_noVR_AI\…\thu-nghiem\AP4\nap\NAP-PANEL_6kg_110CS_ZOOM114-NN7-KHONG-USB-TRONG71_261110.dpa`.
