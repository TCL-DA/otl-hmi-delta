# Chấm điểm UI/UX — HMI OTL-30A v28 bản AP4I (08/10/2026)

**Bản chấm:** `OTL-30A-AI-1007-v28-AP4I.dpa` (`6bb70cd0c6faccb8`). Cùng thước đo và cùng script với lần chấm AP4F (`AP4F_cham-diem-UIUX.md`):
skill UI/UX Pro Max + VDI 3850 (ô chạm 70 px, khe 14 px) + WCAG 2.2.
**Đo:** `python thu-nghiem\AP4\cham_diem_uiux.py AP4I` → `thu-nghiem\AP4\cham-diem-AP4I\` (23 màn × EN/VI, ảnh ghép `tong_*.png`, `do.json`). Soi bằng mắt cả 46 ảnh.

## 1. Số đo máy

| Mục | AP4F (06/10) | **AP4I (08/10)** |
|---|---|---|
| Nút / dưới 44 px / dưới 70 px | 259 / 0 / 64 | 259 / **0** / 64 (không đổi — ô tên hồ sơ 44 px giữ theo chủ máy, lưới 3×3 ĐNTĐ-39) |
| Khe < 14 px | 0 | **0** |
| Cỡ chữ nhỏ nhất | 16 px | EN **14 px** (6 chỗ: nhãn dock "Settings" màn 2, 6, 12, 13, 22, 23) · VI 16 px |
| Tương phản < 3:1 | 32 (đo nhầm "·", "--") | EN 32 · VI 33 — **cùng danh sách**, không có chỗ mới |

## 2. Điểm: **84 / 100** (AP4F 83)

| # | Nhóm | Trọng số | AP4F | **AP4I** | Thay đổi |
|---|---|---|---|---|---|
| 1 | Đọc được & tương phản | 15 | 9 | **9** | — |
| 2 | Chạm & tương tác | 15 | 8 | **8** | — |
| 3 | Hiệu năng | 5 | 7 | **7** | soak 45 phút chưa có; Lua sửa `pcall` chưa nạp panel |
| 4 | Phong cách & nhất quán | 10 | 8 | **8,5** | nút Acknowledge đồng bộ, chữ nút chế độ / START căn giữa; trừ: nhãn dock "Settings" EN 14 px lệch các nhãn 16 px |
| 5 | Bố cục | 10 | 8,5 | **8,5** | — |
| 6 | Chữ & màu | 10 | 8,5 | **9** | tiêu đề đỏ "Critical alarm" chỉ hiện khi có (màn 23: "No critical alarm awaiting acknowledgement") |
| 8 | Nhập liệu & phản hồi | 10 | 8 | **8,5** | dòng "# = outside allowed range" trên mọi màn cài đặt |
| 9 | Điều hướng | 10 | 8 | **9** | dock "Settings" tô đậm khi ở nhóm cài đặt |
| 10 | Đồ thị | 5 | 7 | **8** | trục °C 0–400, khung 25 phút, RoR max + giây trên đồ thị; trừ: mốc vẽ thành gai từ 0 (xem `AP4J_thu-nghiem_moc-do-thi_nhat-ky-me.md`) |
| 11 | Song ngữ | 5 | 9 | **9** | "TIME/DATE" đã dịch; trừ: ngày dạng **tháng/ngày** (mục 3.2) |
| 12 | An toàn & bảo mật panel | 5 | 6 | **6** | mật khẩu mặc định vẫn còn — xem `DE-XUAT_quan-ly-tai-khoan_chuan-EU.md` |
|   | **Tổng** | 100 | 83 | **84** | |

## 3. Việc nên sửa

| Mức | Mục | Chỗ | Đề nghị |
|---|---|---|---|
| CAO | 3.1 Mật khẩu mặc định + Modbus TCP mở | cấu hình project | GĐ1 của đề xuất tài khoản (đổi mật khẩu, tắt dịch vụ thừa, mạng máy riêng) |
| TB | 3.2 Ngày dạng tháng/ngày | bảng Nhật ký rang (màn 10: "10/08"), Nhật ký thao tác (màn 22: "10/08/2026") — trong khi đồng hồ màn 15 ghi "08/10/2026" | đổi `DateFmt` hai bảng sang ngày/tháng (người Việt và châu Âu đọc 10/08 là 10 tháng 8) |
| THẤP | 3.3 Nhãn dock "Settings" 14 px (EN) | 6 màn | đưa về 16 px như nhãn dock khác (rộng ô đủ chỗ) |
| THẤP | 3.4 Mốc trên đồ thị là gai | màn 2, 21 | chọn cách B (bậc thang) hoặc giữ — chờ chủ máy |
| THẤP | 3.5 Thanh cuộn bảng ~10 px | màn 10, 22, 23 | như 2.9 của AP4F — nút trang 70 px, làm ở DIAScreen |

## 4. Giới hạn
Ảnh từ HMIApp với số liệu nền cố định (T3.NEN), không phải panel thật; nhiều ô cài đặt hiện "#" vì số nền ngoài dải — đúng thiết kế, không tính lỗi.
