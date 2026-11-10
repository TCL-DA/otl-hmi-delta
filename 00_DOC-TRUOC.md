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
| `6_HMI-110WS_30kg_cacao-010626` | 30 kg cacao seri 010626 | DOP-110WS | v28.113 (đang chạy, nạp 06/11) |
| `7_HMI-110CS_6kg_M10-Ca-Ke` | M10 — 6 kg Cà Kể | DOP-110CS | v28.114.2 (không USB, trống 71 rpm — đang chạy, nạp 10/11) |
| `8_HMI-110WS_MayDien-VX4` | Máy rang điện VX4 | DOP-110WS | v28.99 LO99 (đang chạy, nạp 15/10) |

`1_HMI_noVR_AI` là **xưởng làm** HMI v28 (bản thử, bản trung gian, script) — không lấy file nạp máy khách ở đó.

## Mật khẩu

Không ghi trong repo này (repo git, có đẩy lên GitHub). Xem bảng **Mật khẩu** trong
`F:\Project\112_Quanly\43_Update_CMS_26\00_NAP-MAY_BAN-MOI-NHAT\00_DOC-TRUOC_BANG-MAY.md`
và mục MẬT KHẨU trong `HUONG-DAN-NAP.txt` từng máy.

## Mở file bằng gì

- HMI v28 (`6.8.1.19`): **DIAScreen 1.9**.
- HMI đời CMS 110CS (`4.00.10.17` — M06, M07, Ba Lan): **DOPSoft 4.00.10**.
