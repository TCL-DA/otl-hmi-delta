# VIXI — máy rang 6 kg (không vacuum) — HMI DOP-110CS

**Nạp:** `NAP-CAI-NAY_VIXI-6kg_DOP-110CS_v28.114.11-khongUSB-trong71rpm-dothi-truc-DungGiuGas-anDoGio_041226.dpa`
(SHA-256 `AD7516C55E677F9F…`)

- = HMI M10 Cà Kể v28.114.10 (`..\7_HMI-110CS_6kg_M10-Ca-Ke\`) + 1 chỗ: nút "Bắt đầu dò" PID gió (màn 9 SYSTEM,
  phần tử 34, W40032) ẩn khi `$461.1` = 0 (máy không có áp hút), cùng kiểu nút "Điều áp hút" màn 25 phần tử 44.
- Máy không có áp hút: tắt bit 2 ở *Cài đặt › Hệ thống › Máy* (`$M62`). Lua tự ẩn ô Pa thẻ Gió, nút "Điều áp hút",
  nút "Bắt đầu dò" và đặt `$M47` = 0.
- Đi cặp firmware **v3.15.4** env `may6kg`, board **V300**.
- Trống max 71 rpm (hệ số 6 kg của M10) — số rpm lệch máy thật thì sửa hệ số 0,0142.
- Mở bằng **DIAScreen 1.9**, nạp qua **cáp USB**.
- `dpa_validate` OK; `dpa_diff` với .10: không đổi màn/địa chỉ/macro/cảnh báo. CHƯA chạy mô phỏng / panel thật.
- Trạng thái 04/12/2026: **CHƯA NẠP**. Bản trước QC (= M10 .10): `_ban-cu\`.

Gói nạp đủ (firmware + HMI + hướng dẫn + mật khẩu):
`F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\VIXI_6kg_khong-vacuum_DOP-110CS_board-V300\`.
