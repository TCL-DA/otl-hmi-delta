---
name: feedback-thiet-ke-dung-ui-ux-pro-max
description: "Mọi việc THIẾT KẾ giao diện (HMI Delta, app Roast Lab, web, popup…) LUÔN chạy qua skill ui-ux-pro-max — lệnh chủ máy 03/10/2026"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-11T06:28:07.989Z
---

Chủ máy 03/10/2026, giữa đợt phân tích giao diện 30kg của Sáng: *"khi thiết kế luôn dùng UI/UX promax để làm"*.

**Why:** chủ máy muốn quyết định thiết kế có căn cứ từ bộ quy tắc/kho dữ liệu của skill (99 luật UX, bảng màu, cỡ chữ, checklist trước bàn giao), không theo cảm tính từng lượt.

**How to apply:**
- Bắt đầu mọi việc thiết kế bằng `Skill ui-ux-pro-max`; chạy `scripts/search.py "<loại sản phẩm>" --design-system` rồi `--domain ux|color|typography|chart` cho từng thành phần.
- Dùng checklist Pre-Delivery §1–§3 của skill (tương phản, vùng chạm, nhất quán icon/nét) làm cổng nghiệm thu.
- Gợi ý của skill là chuẩn web/app chung: khi đụng chuẩn máy công nghiệp ([[feedback-ke-hoach-chi-tiet-chuan-duc]]) thì chuẩn máy thắng, ghi rõ chỗ lệch và lý do (vd skill gợi ý nền tối OLED cho "industrial HMI" — HMI xưởng sáng giữ nền sáng, xem `dopsoft-dpa/references/chi-tiet-ky-thuat.md`).
- Với HMI Delta vẫn giữ cách dựng [[feedback-hmi-dep-phai-ve-bang-pil]] và [[feedback-hmi-bo-cuc-the-va-nhan-en]].
- **09/10/2026 chủ máy phải nhắc lại 3 lần trong một buổi** ("dùng UX/UI skill kiểm tra lỗi", "dùng skill UI/UX pro max … suy nghĩ nâng cấp", "nhớ là dùng ui ux pro max skill") — tức là bị coi như chưa dùng. Cách làm cho đủ: gọi skill + chạy `search.py` cho TỪNG thành phần TRƯỚC khi vẽ, tự soi ảnh kết quả theo checklist, và trong báo cáo **ghi rõ luật nào của skill đã áp vào chỗ nào** (vd `progress-indicators` → dải 5 giai đoạn, `empty-states` → câu hướng dẫn, `input-affordance` → "Tap to enter PIN").
- **11/10/2026 skill có thêm domain `book`** (chủ máy: "dùng book-to-skill … add chung vào skill UI/UX promax"): 64 luật từ Norman *Design of Everyday Things*, Hollifield *High Performance HMI* (bài ISA 27 tr), bản tóm tắt Bookey *Refactoring UI*. Việc HMI/web/app nào cũng chạy thêm `search.py "<…>" --domain book` và soát theo `references/books/cheatsheet.md` (báo động theo mức ưu tiên, chạy/tắt = độ sáng + chữ, không animation trừ báo động, trend nhúng, L1–L4). Khi mâu thuẫn: chuẩn chủ máy > Hollifield > Norman > tóm tắt Refactoring UI (luật "bóng/gradient tạo chiều sâu" đã bác).
- Tự xem lại sản phẩm trước khi đưa: 09/10 giao màn thợ toàn tấm trắng "Recipe data hidden" → chủ máy: *"có tự xem lại sản phẩm của mình ko v"*. Xem [[feedback-che-thong-so-bang-muc-va-giai-doan]].
