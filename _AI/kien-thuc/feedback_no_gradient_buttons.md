---
name: feedback_no_gradient_buttons
description: CẤM TUYỆT ĐỐI nút gradient xanh→đỏ (kiểu cầu vồng) trên app OTL Roast Lab — CTA dùng màu đặc accent
metadata: 
  node_type: memory
  type: feedback
  modified: 2026-07-22T08:29:55.742Z
---

Chủ máy CẤM TUYỆT ĐỐI nút bấm phối gradient xanh→đỏ trên app OTL Roast Lab (2026-07-22, nguyên văn: "ghét kiểu màu này, cấm tuyệt đối kiểu như thế này trên app").

**Why:** anh thấy phối xanh-đỏ chói và phản cảm; brand OTL dùng màu đỏ đặc là đủ nhận diện.

**How to apply:** mọi nút CTA (`.bigbtn.primary`, `.tbtn.go`, `.padkey.act`, `.btn.primary`) dùng `background:var(--accent)` MÀU ĐẶC. Rule cũ `linear-gradient(135deg,var(--accent-2),var(--accent))` đã bị thay trong [[project_hmi_touch_app]] (OTL Roast Lab.html ~dòng 46) kèm comment CẤM — đừng khôi phục, đừng thêm gradient nhiều màu mới cho nút. Gradient đơn sắc (đậm→nhạt cùng 1 màu) chưa bị cấm nhưng nên hỏi trước.
