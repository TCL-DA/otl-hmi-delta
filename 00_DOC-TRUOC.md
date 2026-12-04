# 113_HMI — HMI máy rang O Tesla

## Cần NẠP máy → đừng lục ở đây

Mở **`F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\`** — mỗi máy một thư mục có sẵn
firmware + HMI + hướng dẫn, kèm bảng tra `00_DOC-TRUOC_BANG-MAY.md`.

## Thư mục theo máy (mỗi máy đúng 1 file `NAP-CAI-NAY_…dpa`, bản cũ trong `_ban-cu\`)

| Thư mục | Máy | Panel | HMI hiện tại |
|---|---|---|---|
| `2_HMI-110CS_30kg_M06-anh-Hieu` | M06 — 30 kg anh Hiếu | DOP-110CS | v3.14.0 (21/10, chưa thử, chưa giao) |
| `3_HMI-110CS_6kg_M07-anh-Vu` | M07 — 6 kg Philippines (anh Vũ) | DOP-110CS | HMI cũ OTL-06-ALS-0426 |
| `5_HMI-110CS_30kg_BaLan` | Ba Lan LvS — 30 kg | DOP-110CS | v3.10.4 (đã gửi khách 29/10) |
| `6_HMI-110WS_30kg_cacao-010626` | 30 kg cacao seri 010626 | DOP-110WS | v28.113.3 (đồ thị giãn ở phút 20 lên 25 phút + 3 trục số + preheat "Còn lại" — 29/11, chưa nạp; máy đang chạy v28.113) |
| `7_HMI-110CS_6kg_M10-Ca-Ke` | M10 — 6 kg Cà Kể | DOP-110CS | v28.114.9 (= v28.114.4 + đồ thị giãn ở phút 20 lên 25 phút + 3 trục số + preheat "Còn lại" — 29/11, chưa nạp; panel chắc chắn có v28.114.2) |
| `8_HMI-110WS_MayDien-VX4` | Máy rang điện VX4 | DOP-110WS | v28.99.3 (đồ thị giãn ở phút 20 lên 25 phút + 3 trục số + preheat "Còn lại" — 29/11, chưa nạp; đang chạy v28.99) |
| `9_HMI-110CS_15kg_M11-Philippines` | M11 — 15 kg OTL-15 AUTO (dự án 47) | DOP-110CS | v28.114.8 (không USB, nút đèn CH8, ô trống max rpm, đồ thị giãn ở phút 20 lên 25 phút + 3 trục số, "Gas stays ON", preheat "Còn lại" — 29/11, chưa nạp; panel có thể đang chạy v28.114.5 nạp 28/11) |
| `10_HMI-110CS_15kg_M12-Malaysia` | M12 — 15 kg OTL-15 AUTO, y chang M11, board V400 | DOP-110CS | v28.114.8 (trùng từng byte M11; chủ máy báo đã nạp 03/12) |
| `11_HMI-110CS_6kg_VIXI` | VIXI — 6 kg, KHÔNG vacuum, giống M10 Cà Kể | DOP-110CS | v28.114.11 (= M10 v28.114.10 + ẩn nút "Bắt đầu dò" PID gió khi không áp hút — 04/12, chưa nạp; firmware = M10 v3.15.4) |

`1_HMI_noVR_AI` là **xưởng làm** HMI v28 (bản thử, bản trung gian, script) — không lấy file nạp máy khách ở đó.

## Mật khẩu

Không ghi trong repo này (repo git, có đẩy lên GitHub). Xem bảng **Mật khẩu** trong
`F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\00_DOC-TRUOC_BANG-MAY.md`
và mục MẬT KHẨU trong `HUONG-DAN-NAP.txt` từng máy.

## Mở file bằng gì

- HMI v28 (`6.8.1.19`): **DIAScreen 1.9**.
- HMI đời CMS 110CS (`4.00.10.17` — M06, M07, Ba Lan): **DOPSoft 4.00.10**.
