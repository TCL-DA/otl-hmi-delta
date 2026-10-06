# Chấm điểm UI/UX — HMI OTL-30A v28 bản AP4F (06/10/2026)

**Bản chấm:** `OTL-30A-AI-1006-v28-AP4F.dpa` (commit `45434ef`) — DOP-110, 1024 × 600, 117 ppi (1 mm ≈ 4,6 px).
**Thước đo:** skill **UI/UX Pro Max** (10 nhóm luật, checklist Pre-Delivery) + chuẩn máy **VDI 3850** (ô chạm 15 mm = 70 px,
khe 3 mm = 14 px) + WCAG 2.2 (tương phản). Khi skill (chuẩn web / app điện thoại) lệch chuẩn máy thì **chuẩn máy thắng**:
skill gợi ý "AI-Native UI, Inter, dark mode" cho truy vấn "industrial HMI" — bỏ, giữ nền sáng (xưởng sáng), Arial (font có sẵn trên panel).
**Không có công cụ "claude-design" để chấm** — DesignSync chỉ đồng bộ bộ thiết kế claude.ai/design; chấm theo quy tắc chủ máy 03/10
("thiết kế luôn dùng UI/UX promax").

**Cách đo (lặp lại được):**
- `thu-nghiem\AP4\cham_diem_uiux.py` — HMIApp chụp **23 màn × EN / VI** (`cham-diem\EN\`, `cham-diem\VI\`, ảnh ghép `tong_*.png`);
  đo từ file: vùng chạm, khe, cỡ chữ; đo trên ảnh: tương phản 952 chữ / ngôn ngữ (`cham-diem\do.json`).
- `thu-nghiem\AP4\cham_diem_soi.py` — soi riêng đèn "Locked by controller" (B6) và thẻ Áp hút (`$M47 = 1`).
- MCP dpa: `dpa_lint_score` / `dpa_lint_all` / `dpa_lint_che_khuat` / `dpa_lint_text_fit` / `dpa_lint_security`.
- Soi bằng mắt toàn bộ 46 ảnh + phóng to màn vận hành.

## 1. Điểm tổng: **83 / 100**

| # | Nhóm (skill ưu tiên) | Trọng số | Điểm /10 | Căn cứ chính |
|---|---|---|---|---|
| 1 | Đọc được & tương phản (CRITICAL) | 15 | **9** | 920 / 952 chữ ≥ 4.5:1; 32 chỗ < 3:1 là đo nhầm (30 dấu "·" quá nhỏ, 2 "--" đang ẩn); thật: chữ xám "--:-- và --" màn 19 = 2,7:1. Màu không đứng một mình: chấm ○/● + chữ, BT xanh / ET đỏ có nhãn, khoá = biển cấm + dòng lý do |
| 2 | Chạm & tương tác (CRITICAL) | 15 | **8** | 259 nút: **0 nút < 44 px**, 0 khe < 14 px; **64 nút < 70 px** (VDI): 30 ô lưới 3×3 116 × 56 (đã duyệt ĐNTĐ-39), 4 ô 302 × 56, **30 ô tên hồ sơ 248 × 44** (màn 6/12/13). Thanh cuộn bảng Delta (màn 10, 22, 23) chỉ ~10 px. Khoá có lý do bằng chữ (ĐNTĐ-29/30/34) |
| 3 | Hiệu năng | 5 | **7** | Panel thật sập "Sig 11" 1 lần (L44), chưa tái hiện; 4 macro nặng (`dpa_lint_macro_heavy`); soak 45 phút chưa có kết luận cho AP4F |
| 4 | Phong cách & nhất quán | 10 | **8** | 23 màn chung một hệ thẻ / dock / dải tiêu đề / bộ icon nét. Lệch: bảng Delta dựng sẵn (màn 10, 22, 23) khác ngôn ngữ hình; nút "Acknowledge" là nút tô **xanh** duy nhất; nút chế độ và START chữ lệch đáy / đỉnh |
| 5 | Bố cục | 10 | **8,5** | Lưới 3 cột đều, lề 8 / 14 px, không phần tử ra ngoài màn (offscreen 0); màn 30 chỉ 2 thẻ (trống ⅔) |
| 6 | Chữ & màu | 10 | **8,5** | Cỡ chữ 16 / 18 / 24 / 32 / 48 — nhỏ nhất **16 px** (0 chữ < 14 px); số BT / ET 48 px đậm. Đỏ để dành cho ET + lỗi (R-COL-05) — **trừ** tiêu đề "Critical alarm" đỏ luôn hiện (mục 2.1) |
| 7 | Chuyển động | — | không chấm | Delta không có chuyển động; nhấp nháy kiểu Delta (đảo màu) đã cấm (PH-57) — đúng |
| 8 | Nhập liệu & phản hồi | 10 | **8** | Mọi ô nhập có "Allowed range" + đơn vị + lý do khoá; xoá / ghi đè có hộp xác nhận + Huỷ. Trừ: ô ngoài dải hiện **"#"** khó hiểu; ô cảnh báo màn 23 không có trạng thái rỗng |
| 9 | Điều hướng | 10 | **8** | Dock 10 nút (3 điều hướng + 7 chức năng máy, có vạch ngăn) cố định mọi màn, nút "Operate" góc trái mọi màn con, chuỗi Back / Next màn cài đặt. Trừ: **dock "Settings" không tô đậm** khi đang ở màn cài đặt (Profiles, Alarms thì có) |
| 10 | Đồ thị | 5 | **7** | Chú giải BT / ET / RoR / Gas có màu + chữ; trục Y không ghi đơn vị (°C), trục X không có nhãn thời gian |
| 11 | Song ngữ EN / VI | 5 | **9** | Soi 23 màn VI: không tràn chữ. Sót: tiêu đề cột bảng Nhật ký rang màn 10 còn **"TIME", "DATE"** tiếng Anh |
| 12 | An toàn & bảo mật panel | 5 | **6** | Khoá liên động đi qua ô gương (L46, đạt trên HMIApp, **chưa thử máy thật**); `dpa_lint_security`: mật khẩu PLC, VNC, điều khiển từ xa **đều là mặc định Delta 12345678** |
|   | **Tổng (có trọng số)** | 100 | **8,3 → 83** | |

**Về con số 68 / 100 của `dpa_lint_score`:** điểm trừ chủ yếu do ngưỡng không hợp bản này — vùng chạm mặc định đòi 136 × 76
(cả 257 nút "trượt", −10), 396 "thiếu tiếng Việt" là ô số / ký hiệu không cần dịch (soi ảnh VI: chỉ sót mục 2.6), 90 "chồng lấn" và
39 "che khuất" phần lớn là cách dựng nhãn đè nút của v28 hoặc phần tử thay nhau hiện. Thật sự còn: bảo mật (−10) và mục 2.x dưới đây.

## 2. Việc nên sửa (xếp theo mức)

| Mức | Mục | Chỗ | Đề nghị |
|---|---|---|---|
| CAO | 2.1 Ô "Critical alarm" luôn hiện | màn 23, phần tử 45–49 (không VisibleVar) | Ẩn tiêu đề đỏ + nút khi `$990 = 0`, thay dòng "Không có cảnh báo chờ xác nhận" màu thường. Hiện tại thợ thấy chữ đỏ + nút xanh khi máy không có gì → mất tác dụng của màu đỏ |
| CAO | 2.2 Mật khẩu mặc định | cấu hình project | Đổi mật khẩu PLC, VNC, remote control trước khi panel nối mạng khách (mật khẩu ghi ngoài repo) |
| TB | 2.3 Ô tên hồ sơ 248 × 44 px | màn 6, 12, 13 (30 ô) | Đạt mức skill (44 px) nhưng dưới VDI 15 mm; nếu hay chạm nhầm thì gộp ô số + ô tên thành một vùng chạm 70 px |
| TB | 2.4 Dock "Settings" không tô đậm | màn 1, 5, 9, 24, 25, 30 | Tô đậm như Profiles / Alarms để thợ biết đang ở nhóm Cài đặt |
| TB | 2.5 "#" khi giá trị ngoài dải | ô nhập màn 5, 9, 14, 24, 25 | Delta tự hiện "#" khi số ngoài Min/Max — thêm câu trong manual / dòng nhỏ "# = giá trị ngoài dải, kiểm board"; hoặc nới dải hiển thị |
| TB | 2.6 Tiêu đề bảng còn tiếng Anh | màn 10 (bảng 9.2): "TIME", "DATE" | Dịch "Giờ", "Ngày" như PH-105 đã làm cho bảng cảnh báo |
| THẤP | 2.7 Chữ nút chế độ / START lệch nhau | màn 2 (nút "Manual" chữ ở đáy, "Start batch" ở đỉnh) | Chỗ trống dành cho icon khoá / dòng lý do — ở trạng thái thường nên căn giữa |
| THẤP | 2.8 Đồ thị thiếu đơn vị trục | màn 2, 21 | Ghi "°C" đầu trục Y, nhãn phút trục X |
| THẤP | 2.9 Thanh cuộn bảng ~10 px | màn 10, 22, 23 | Nút trang lên / xuống 70 px cạnh bảng (Delta không cho làm to thanh cuộn) |
| THẤP | 2.10 Chữ xám "--:-- và --" 2,7:1 | màn 19 cột chú giải | Đậm màu chữ phụ lên ≥ 4,5:1 |
| THẤP | 2.11 Nút "Acknowledge" xanh tô đặc | màn 23 | Dùng kiểu nút chính tối như hộp xác nhận (đồng bộ màu) |

## 3. Điểm mạnh (giữ nguyên)

- Một hệ thiết kế cho cả 23 màn: thẻ trắng viền mảnh trên nền xám, dải tiêu đề + nhãn chế độ RANG THƯỜNG / RANG TỰ ĐỘNG + ô cảnh báo cố định góc phải.
- Màn vận hành đọc được từ xa: BT / ET 48 px đậm hai màu, gas / gió / trống có số đặt + số thực, nút ± 70 px.
- Mọi khoá đều nói lý do bằng chữ ("Service access required", "Locked by controller", "Delete needs level 2 access").
- Hộp xác nhận xoá / ghi đè / đổi chế độ cùng một mẫu, nút Huỷ luôn bên trái.
- Song ngữ hoàn chỉnh, chữ tiếng Việt không tràn ở màn nào.

## 4. Giới hạn của lần chấm

- Ảnh từ **HMIApp**, không phải panel thật (L46: panel thật đọc coil khác HMIApp). Màu / độ nét trên màn DOP-110 thật cần soi lại ở xưởng.
- Đồ thị và bảng trống vì không có mẻ thật — chưa chấm được độ dày dữ liệu, mật độ trục khi đang rang.
- Không đo được thời gian phản hồi chạm và phản hồi nhấn (pressed state) — cần quay clip trên panel thật.

## 5. Sau đợt G (L47, 07/10/2026)

Đã sửa mục 2.1, 2.4, 2.5, 2.6, 2.7, 2.8, 2.11 trong bản AP4G (báo cáo `AP4_thiet-ke-bo-sung_dot-BE.md` §15). Mục 2.10 là đo nhầm (chữ màu `ink`). Mục 2.3 giữ 44 px (chủ máy). Còn: 2.2 mật khẩu và 2.9 nút trang cho bảng — cần thao tác trong DIAScreen ở xưởng (`AP4G_phieu-thu-xuong.md` mục 0.3, 0.5).
