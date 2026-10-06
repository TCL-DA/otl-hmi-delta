# Bảng kiểm UI/UX Pro Max — mockup HMI OTL-30A v28

| | |
|---|---|
| Gói · bước | AP1 · bước 6 (nhật ký AP1.6) |
| Ngày | 04/10/2026 |
| Đối tượng | 6 mockup `thiet-ke\mockup\01…06` (gộp `75802a7304ceb7fb`), token `tokens.json` `4651f18bb8e920b7`, bộ icon (gộp `f34abcff650323d1`) |
| Căn cứ | Skill UI/UX Pro Max: Quick Reference §1–§3 (CRITICAL, CRITICAL, HIGH) và mục "Pre-Delivery Checklist" · KE-HOACH Rev 4 · quy tắc chủ máy: chuẩn máy thắng hướng dẫn điện thoại của skill |
| Cách kiểm | Script: `kiem_mockup.py` (K1–K12), `tokens.py`, `icons\do_icon.py`. Mắt: soi 6 ảnh sau lần vẽ cuối |
| Mức bằng chứng | E2 — đo trên dữ liệu thiết kế. Mockup là ảnh PIL, chưa phải ảnh HMIApp |
| **Kết luận** | **Không còn mục CRITICAL hay HIGH chưa đạt.** 10 hướng dẫn của skill được thay bằng chuẩn máy, có căn cứ (mục 5). Các mục cần runtime ghi ⏭ kèm gói sẽ đo |

Ký hiệu: ✅ đạt · ↔ thay bằng chuẩn máy (ghi căn cứ) · — không áp dụng cho panel HMI (ghi lý do) · ⏭ đo ở gói sau.

## 1. Accessibility — CRITICAL (§1)

| Mục skill | Ở v28 | KQ |
|---|---|---|
| `color-contrast` 4,5:1 (chữ lớn 3:1) | 23 cặp token đạt; thấp nhất: `muted`/thẻ 4,93 (chữ), `line-ctrl`/nền 3,42 (viền). K1 trên 6 mockup: 0 lỗi | ✅ |
| `focus-states`, `keyboard-nav`, `skip-links`, `keyboard-shortcuts` | Panel cảm ứng, không có bàn phím hay con trỏ chuột | — |
| `alt-text`, `aria-labels`, `voiceover-sr`, `heading-hierarchy` | Không có trình đọc màn hình. Thay bằng: mọi icon điều hướng và lệnh máy có nhãn chữ (R-ICO-02) | — / ✅ |
| `form-labels` | Mọi ô nhập có nhãn, đơn vị trong ngoặc và dải cho phép (màn 5, màn 6) | ✅ |
| `color-not-only` | Trạng thái mã hoá bằng hình + chữ (STYLEGUIDE §7). K10 cho thấy bắt buộc: "chạy" và "lỗi" chỉ lệch 28 (RGB) với người mù màu lục | ✅ |
| `dynamic-type`, `reduced-motion` | Panel không có cài đặt hệ thống. Không có chuyển động trang trí; nhấp nháy theo R-COL-07 | — / ⏭ AP3 |
| `escape-routes` | Màn phụ có nút "Vận hành"; hộp xác nhận có "Huỷ" bên trái | ✅ |

## 2. Touch & Interaction — CRITICAL (§2)

| Mục skill | Ở v28 | KQ |
|---|---|---|
| `touch-target-size` 44 | ↔ **70 × 70 px** (15,1 mm). K3 đạt; ngoại lệ ABW-03 (ô tên hồ sơ 44 px) | ↔ ✅ |
| `touch-spacing` 8 | ↔ **14 px** (3,0 mm). K4 đạt; ngoại lệ ABW-02 (đồ thị ↔ giếng ngưỡng 8 px) | ↔ ✅ |
| `hover-vs-tap`, `gesture-alternative` | Không có hover; mọi lệnh là nút nhìn thấy | ✅ |
| `gesture-conflicts`, `standard-gestures`, `system-gestures`, `swipe-clarity`, `drag-threshold` | Chỉ chạm, không vuốt hay kéo. Đồ thị nhận đúng một cử chỉ (chạm để đặt con trỏ) | — / ✅ |
| `no-precision-required` | Ô ≥ 70 px; nút bị khoá để trống phần giữa cho biển cấm (K8) | ✅ |
| `safe-area-awareness` | Không có tai thỏ hay thanh cử chỉ; lề màn 8 px | — |
| `press-feedback`, `tap-feedback-speed`, `loading-buttons` | Mặt nút đổi khi nhấn ≤ 100 ms (R-NAV-05) | ⏭ AP3 (HMIApp), G5 (panel) |
| `error-feedback` | Ô nhập ngoài dải: hộp báo của Delta (T-KPD). Vị trí bàn phím số không che BT/ET (R-NAV-07) | ⏭ AP2 |
| `haptic-feedback` | Panel không rung | — |

## 3. Performance — HIGH (§3)

| Mục skill | Ở v28 | KQ |
|---|---|---|
| `image-optimization` | ↔ PNG vẽ sẵn đúng cỡ: kho ảnh `.dpa` không nhận vector (T-SVG); cấm kéo giãn | ↔ ✅ |
| `image-dimension`, `content-jumping`, `layout-shift-avoid` | Toạ độ cố định một nguồn (`v28_layout.py`); không có nội dung tải muộn | ✅ |
| `font-loading`, `font-preload` | ↔ Font TTF đóng gói sẵn vào `.dpa` (T-FONT) | ↔ ✅ |
| `main-thread-budget`, `input-latency` | T-PERF ở AP0 chỉ là số tham khảo | ⏭ AP3, G5 |
| `lazy-loading`, `bundle-splitting`, `third-party-scripts`, `virtualize-lists`, `offline-support`, `network-fallback`, `debounce-throttle`, `progressive-loading` | Không phải ứng dụng web | — |

## 4. Pre-Delivery Checklist (cuối skill)

| Nhóm | Mục | Ở v28 | KQ |
|---|---|---|---|
| Visual Quality | Không dùng emoji làm icon | Bộ icon nét Lucide + 13 icon tự vẽ | ✅ |
| | Một họ icon, một kiểu | Lưới 24, nét 2 px đầu tròn. Thước chuẩn `do_icon.py`: 2,0 px ở cỡ 24 / 28 / 40 | ✅ |
| | Tài sản thương hiệu đúng | Logo chỉ ở màn 1 (D1), không có trong 6 mockup | ⏭ AP4 |
| | Mặt nút khi nhấn không đổi kích thước | | ⏭ AP2 |
| | Dùng token ngữ nghĩa | Mọi màu lấy từ `tokens.json`; ngoài token chỉ có lưới đồ thị nhạt và màu mô phỏng biển cấm của Delta | ✅ |
| Interaction | Ô chạm đủ lớn | ↔ 70 / 14 px (mục 2) | ↔ ✅ |
| | Thời gian chuyển động 150–300 ms | Không có chuyển động | — |
| | Trạng thái không bấm được rõ ràng | Khoá liên động: biển cấm của Delta + lý do khoá; khoá vì quyền: icon khoá + "Cần quyền dịch vụ"; ô gas bị khoá đổi từ giếng nhập thành ô hiển thị | ✅ |
| | Thứ tự trình đọc màn hình | Không có trình đọc màn hình | — |
| | Vùng cử chỉ không chồng nhau | Mục 2 | ✅ |
| Light/Dark | Chữ chính ≥ 4,5:1, chữ phụ ≥ 3:1 | `ink` 16,56 · `ink-2` 8,53 · `muted` 4,93 | ✅ |
| | Viền và trạng thái thấy rõ | Viền nút `line-ctrl` ≥ 3:1 trên thẻ, giếng và nền | ✅ |
| | Nền mờ sau hộp thoại 40–60 % | ↔ Không có nền mờ (T-SCRIM). Hộp có viền 2 px màu mực và thanh tiêu đề tối, đặt tránh vùng BT/ET (R-NAV-07) | ↔ ✅ |
| | Thử cả hai chế độ sáng/tối | ↔ Chỉ chế độ sáng (D8). Skill gợi ý "Dark Mode OLED", không dùng | ↔ |
| Layout | Vùng an toàn, nội dung bị thanh cố định che | Không cuộn; trang hồ sơ có Trước / Sau | — / ✅ |
| | Thử trên điện thoại / máy tính bảng | Một màn 1024 × 600 cố định | — |
| | Nhịp khoảng cách 4/8 | Lề 8, khe thẻ 8, khe chạm 14, chữ cách khung ≥ 8 (K12) | ✅ |
| | Độ dài dòng đọc được | Câu dài nhất là dòng cảnh báo, khoảng 60 ký tự | ✅ |
| Accessibility | Nhãn cho icon | R-ICO-02 | ✅ |
| | Ô nhập có nhãn, gợi ý, báo lỗi | Nhãn + dải cho phép; báo lỗi là hộp của Delta | ✅ / ⏭ AP2 |
| | Không chỉ dùng màu | STYLEGUIDE §7 | ✅ |
| | Chữ to dần, giảm chuyển động | Không có trên panel | — |

## 5. Hướng dẫn skill được thay bằng chuẩn máy

| Hướng dẫn skill | Áp dụng ở v28 | Căn cứ |
|---|---|---|
| Ô chạm 44 pt / 48 dp | 70 × 70 px | VDI/VDE 3850-3 §6.2; R-NAV-04; D19 |
| Khe chạm 8 | 14 px | như trên |
| `destructive-emphasis`: nút xoá màu đỏ | Nút xoá mặt trung tính. Chống xoá nhầm bằng hộp xác nhận, quyền cấp 2 và vị trí tách riêng | EN 60204-1 §10.2.1, §10.3.2; R-COL-01; D1 |
| `confirmation-dialogs` cho mọi thao tác có hậu quả | Giữ đúng cơ chế xác nhận hiện có; không thêm bước cho Nạp / Xả / Mở khay / Dừng | R-SAF-02; chủ máy chốt ở G0b (câu 5) |
| Nền mờ sau hộp thoại 40–60 % | Không có nền mờ | T-SCRIM; ĐNTĐ-03 |
| Icon vector (SVG) | PNG vẽ sẵn đúng cỡ | T-SVG; ĐNTĐ-02 |
| Thiết kế cặp sáng / tối; design system gợi ý "Dark Mode OLED" | Chỉ chế độ sáng: nền `#DADDE1` + thẻ trắng | D8 |
| Phân biệt đường đồ thị bằng kiểu nét | Màu + bề dày nét + chú giải (không có nét đứt) | T-DASH; ĐNTĐ-01; R-COL-06 |
| `bottom-nav-limit` 5 mục | 3 mục điều hướng; 7 lệnh máy để riêng sau vạch chia | R-NAV-02, R-NAV-03 |
| Chú giải đồ thị bấm được để ẩn/hiện đường | Chú giải chỉ hiển thị | T-CURVE; ĐNTĐ-05 |

## 6. Mục ⏭ — ai đo, khi nào

| Mục | Gói | Cách đo |
|---|---|---|
| Mặt nút đổi khi nhấn ≤ 100 ms (R-NAV-05) | AP3, G5 | HMIApp; panel thật |
| Vị trí bàn phím số không che BT/ET (R-NAV-07) | AP2 | `KeyPadLeft/Top/Right/Bottom` + `TitleHeight` (T-KPD, PH-31) |
| Báo lỗi khi nhập ngoài dải | AP2 | HMIApp |
| Logo, màn 1 | AP4 | — |
| Nhấp nháy (R-COL-07) | AP3 | HMIApp nhiều khung |
| Độ trễ, hiệu năng | AP3, G5 | T-PERF làm lại trên bản v28 |
